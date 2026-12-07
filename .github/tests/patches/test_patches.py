"""Self-tests for export-soc-patches.sh and check-patches.py."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EXPORT = ROOT / ".github/scripts/export-soc-patches.sh"
CHECK = ROOT / ".github/scripts/check-patches.py"
DEFINES = """%global soc test
%global kernel_version 7.3.0
%global tree_tag 7.3
"""
TRAILERS = ("Link: https://lore.kernel.org/r/example@example.org\n"
            "Pinniped-Issue: Pinniped-OS/packages#52\n")


class Tree:
    """A throwaway kernel-like repository with a tagged carry stack."""

    def __init__(self, path):
        self.path = path
        path.mkdir(parents=True)
        self.git("init", "-q", "-b", "master")
        self.commit("Makefile", "VERSION = 7\n", "Linux 7.3")
        self.git("tag", "-a", "v7.3", "-m", "Linux 7.3")

    def git(self, *args):
        env = dict(os.environ, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@example.org",
                   GIT_COMMITTER_NAME="T", GIT_COMMITTER_EMAIL="t@example.org",
                   GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        return subprocess.run(["git", "-C", str(self.path), *args], env=env, check=True,
                              capture_output=True, text=True).stdout

    def commit(self, name, text, message):
        target = self.path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
        self.git("add", name)
        self.git("commit", "-q", "-m", message)


class ExportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.tree = Tree(self.tmp / "linux")
        self.pkg = self.tmp / "linux-test"
        self.pkg.mkdir()
        (self.pkg / "kernel-soc.defines").write_text(DEFINES)
        (self.pkg / "stale.patch").write_text("old\n")

    def export(self, tag):
        url = f"file://{self.tree.path}"
        env = dict(os.environ, PINNIPED_LINUX_URL=url, UPSTREAM_LINUX_URL=url,
                   GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        return subprocess.run(["bash", str(EXPORT), str(self.pkg), tag], env=env,
                              capture_output=True, text=True)

    def test_exports_carries_and_skips_base_commits(self):
        self.tree.commit(".github/workflows/ci.yml", "on: push\n", "ci: add base CI")
        self.tree.commit("drivers/a.c", "a\n", "drivers: add a\n\n" + TRAILERS)
        self.tree.commit("drivers/b.c", "b\n", "drivers: add b\n\n" + TRAILERS)
        self.tree.git("tag", "pinniped-test-v7.3-r1")
        result = self.export("pinniped-test-v7.3-r1")
        self.assertEqual(result.returncode, 0, result.stderr)
        patches = sorted(p.name for p in self.pkg.glob("*.patch"))
        self.assertEqual(patches, ["0001-drivers-add-a.patch", "0002-drivers-add-b.patch"])
        defines = (self.pkg / "kernel-soc.defines").read_text()
        self.assertIn("%global pinniped_tag pinniped-test-v7.3-r1\n", defines)
        self.assertIn("Patch0001:      0001-drivers-add-a.patch\n", defines)
        self.assertIn("Patch0002:      0002-drivers-add-b.patch\n", defines)
        spec = (self.pkg / "linux-test.spec").read_text()
        self.assertTrue(spec.startswith(defines))
        # A second export replaces the block instead of appending another.
        self.assertEqual(self.export("pinniped-test-v7.3-r1").returncode, 0)
        self.assertEqual((self.pkg / "kernel-soc.defines").read_text().count("BEGIN carried"), 1)

    def test_zero_patches(self):
        self.tree.git("tag", "pinniped-test-v7.3-r0")
        result = self.export("pinniped-test-v7.3-r0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(self.pkg.glob("*.patch")), [])
        self.assertNotIn("Patch0", (self.pkg / "kernel-soc.defines").read_text())

    def test_missing_trailer_fails(self):
        self.tree.commit("drivers/a.c", "a\n", "drivers: add a\n\nLink: https://example.org/a\n")
        self.tree.git("tag", "pinniped-test-v7.3-r1")
        result = self.export("pinniped-test-v7.3-r1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("no 'Pinniped-Issue:", result.stderr)

    def test_version_mismatch_fails(self):
        self.tree.git("tag", "pinniped-test-v7.4-r0")
        result = self.export("pinniped-test-v7.4-r0")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("bump the tarball first", result.stderr)

    def test_wrong_soc_tag_fails(self):
        self.tree.git("tag", "pinniped-other-v7.3-r0")
        result = self.export("pinniped-other-v7.3-r0")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("doesn't look like", result.stderr)


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.pkg = self.tmp / "linux-test"
        self.pkg.mkdir()

    def write(self, defines, patches):
        (self.pkg / "kernel-soc.defines").write_text(DEFINES + defines)
        for name, body in patches.items():
            (self.pkg / name).write_text(
                f"From 0 Mon Sep 17 00:00:00 2001\nSubject: {name}\n\n{body}---\n"
                " a | 1 +\ndiff --git a/a b/a\n+Pinniped-Issue: Pinniped-OS/packages#1\n")

    def check(self):
        return subprocess.run([sys.executable, str(CHECK), str(self.pkg)],
                              capture_output=True, text=True)

    def test_passes(self):
        self.write("Patch0001:      0001-a.patch\n", {"0001-a.patch": "a\n\n" + TRAILERS})
        result = self.check()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_unlisted_patch_fails(self):
        self.write("", {"0001-a.patch": "a\n\n" + TRAILERS})
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("don't match", result.stderr)

    def test_trailer_after_cut_line_does_not_count(self):
        self.write("Patch0001:      0001-a.patch\n",
                   {"0001-a.patch": "a\n\nLink: https://example.org/a\n"})
        result = self.check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("no 'Pinniped-Issue:", result.stderr)
        self.assertNotIn("no 'Link:", result.stderr)

    def test_missing_defines_is_invalid(self):
        result = self.check()
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
