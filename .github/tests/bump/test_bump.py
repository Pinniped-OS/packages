"""Self-tests for bump-soc-kernels.py, against local stand-ins for kernel.org and Fedora."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BUMP = ROOT / ".github/scripts/bump-soc-kernels.py"
DEFINES = """%global soc test
%global kernel_version 7.2.0
%global tree_url https://cdn.example/v7.x
%global tree_tag 7.2
%global tree_source %{tree_url}/linux-%{tree_tag}.tar.xz
%global tree_sha256 old
%global ark_config_url https://fedora.example/old/kernel-aarch64-fedora.config
%global ark_sha256 old
"""
GIT_ENV = dict(os.environ, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@example.org",
               GIT_COMMITTER_NAME="T", GIT_COMMITTER_EMAIL="t@example.org",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")


class BumpTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.root = self.tmp / "repo"
        (self.root / ".github/kernel").mkdir(parents=True)
        (self.root / ".github/kernel/kernel-soc.spec.in").write_text("Name: linux-%{soc}\n")
        (self.root / "linux-test").mkdir()
        (self.root / "linux-test/kernel-soc.defines").write_text(DEFINES)
        cdn = self.tmp / "cdn/v7.x"
        cdn.mkdir(parents=True)
        (cdn / "sha256sums.asc").write_text(
            "-----BEGIN PGP SIGNED MESSAGE-----\n\n"
            f"{'a' * 64}  linux-7.2.tar.xz\n{'b' * 64}  linux-7.3.tar.xz\n")
        (self.tmp / "releases.json").write_text(json.dumps({"latest_stable": {"version": "7.3.7"}}))
        self.fedora = self.tmp / "fedora"
        self.fedora.mkdir()
        self.git("init", "-q", "-b", "rawhide")
        self.commits = {}
        for release, version in enumerate(("7.3.0", "7.3.0", "7.4.0")):
            (self.fedora / "kernel.spec").write_text(
                f"%define specrpmversion {version}\n%define pkgrelease {release}\n")
            (self.fedora / "kernel-aarch64-fedora.config").write_text(f"# {version}\n")
            self.git("add", ".")
            self.git("commit", "-q", "-m", version)
            self.commits.setdefault(version, []).append(self.git("rev-parse", "HEAD").strip())

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.fedora), *args], env=GIT_ENV, check=True,
                              capture_output=True, text=True).stdout

    def bump(self, *extra):
        summary = self.tmp / "summary.md"
        result = subprocess.run(
            [sys.executable, str(BUMP), "--root", str(self.root), "--summary", str(summary),
             "--releases-url", (self.tmp / "releases.json").as_uri(),
             "--cdn", (self.tmp / "cdn").as_uri(),
             "--fedora-git", self.fedora.as_uri(),
             "--fedora-raw", "file://" + str(self.tmp / "raw/{commit}/kernel-aarch64-fedora.config"),
             *extra], env=GIT_ENV, capture_output=True, text=True)
        return result, summary

    def raw(self, commit, text):
        path = self.tmp / "raw" / commit / "kernel-aarch64-fedora.config"
        path.parent.mkdir(parents=True)
        path.write_text(text)
        return hashlib.sha256(text.encode()).hexdigest()

    def test_bumps_tarball_and_fedora_config(self):
        newest = self.commits["7.3.0"][-1]
        ark = self.raw(newest, "# 7.3.0\n")
        result, summary = self.bump()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "7.3")
        defines = (self.root / "linux-test/kernel-soc.defines").read_text()
        self.assertIn("%global kernel_version 7.3.0\n", defines)
        self.assertIn("%global tree_tag 7.3\n", defines)
        self.assertIn(f"%global tree_sha256 {'b' * 64}\n", defines)
        self.assertIn(f"%global tree_url {(self.tmp / 'cdn').as_uri()}/v7.x\n", defines)
        self.assertIn(f"/raw/{newest}/kernel-aarch64-fedora.config\n", defines)
        self.assertIn(f"%global ark_sha256 {ark}\n", defines)
        self.assertIn("%global tree_source %{tree_url}/linux-%{tree_tag}.tar.xz\n", defines)
        spec = (self.root / "linux-test/linux-test.spec").read_text()
        self.assertEqual(spec, defines + "Name: linux-%{soc}\n")
        self.assertIn("| `linux-test` | 7.2 | 7.3 |", summary.read_text())

    def test_current_package_is_left_alone(self):
        result, summary = self.bump("--version", "7.2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(summary.read_text(), "")
        self.assertEqual((self.root / "linux-test/kernel-soc.defines").read_text(), DEFINES)

    def test_fedora_behind_keeps_config(self):
        (self.tmp / "cdn/v7.x/sha256sums.asc").write_text(f"{'c' * 64}  linux-7.5.tar.xz\n")
        result, summary = self.bump("--version", "7.5")
        self.assertEqual(result.returncode, 0, result.stderr)
        defines = (self.root / "linux-test/kernel-soc.defines").read_text()
        self.assertIn("%global tree_tag 7.5\n", defines)
        self.assertIn("%global ark_sha256 old\n", defines)
        self.assertIn("Fedora config not bumped", summary.read_text())

    def test_carried_patches_are_flagged(self):
        self.raw(self.commits["7.3.0"][-1], "# 7.3.0\n")
        (self.root / "linux-test/0001-a.patch").write_text("x\n")
        result, summary = self.bump()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("carries patches", summary.read_text())

    def test_missing_tarball_fails(self):
        result, _ = self.bump("--version", "7.9")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("linux-7.9.tar.xz is not in", result.stderr)


if __name__ == "__main__":
    unittest.main()
