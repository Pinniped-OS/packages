"""Self-tests for build-plan.py's build order of in-repo dependencies.

The fixture specs in this folder stand in for a repository's packages:
- a chain: chain-tools <- chain-lib <- chain-app, linked by an explicit
  Provides and a pkgconfig() provide read from %files;
- a diamond: diamond-base <- diamond-left, diamond-right <- diamond-top,
  linked by a cmake() provide, a file provide, a -devel subpackage name and
  a runtime Requires;
- a cycle: cycle-a <-> cycle-b;
- lone and linux-fixture, with no in-repo dependencies.

Needs rpmspec (rpm-build). Fetches nothing.
"""

import importlib.util
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN = HERE.parents[1] / "scripts/build-plan.py"

spec = importlib.util.spec_from_file_location("build_plan", PLAN)
build_plan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_plan)


def run_plan(*packages, kernels=False):
    env = dict(os.environ, KERNELS="true" if kernels else "false")
    env.pop("GITHUB_OUTPUT", None)
    return subprocess.run([sys.executable, "-B", str(PLAN), *packages], cwd=HERE,
                          env=env, capture_output=True, text=True)


def plan(*packages, kernels=False):
    result = run_plan(*packages, kernels=kernels)
    if result.returncode != 0:
        raise AssertionError(f"build-plan.py failed:\n{result.stderr}")
    return json.loads(result.stdout.splitlines()[-1])


def groups(entries, arch="x86_64"):
    """The build order of each job on arch."""
    return [e["packages"].split() for e in entries if e["arch"] == arch]


class DepNames(unittest.TestCase):
    def test_strips_versions_and_isa(self):
        self.assertEqual(build_plan.dep_names("pkgconfig(foo) >= 1.0"), ["pkgconfig(foo)"])
        self.assertEqual(build_plan.dep_names("libfoo-devel(x86-64) = 1.0-1"), ["libfoo-devel"])
        self.assertEqual(build_plan.dep_names("/usr/bin/foo"), ["/usr/bin/foo"])

    def test_rich_dependency(self):
        self.assertEqual(build_plan.dep_names("(foo >= 1 or (bar if baz))"),
                         ["foo", "bar", "baz"])

    def test_brace_expansion(self):
        self.assertEqual(build_plan.expand_braces("/usr/lib64/libx.so.2{,.*}"),
                         ["/usr/lib64/libx.so.2", "/usr/lib64/libx.so.2.*"])


class Chain(unittest.TestCase):
    def test_changing_the_bottom_rebuilds_the_chain_in_order(self):
        entries = plan("chain-tools")
        self.assertEqual(groups(entries), [["chain-tools", "chain-lib", "chain-app"]])

    def test_noarch_member_builds_on_every_arch_of_its_group(self):
        entries = plan("chain-tools")
        self.assertEqual([e["arch"] for e in entries], ["x86_64", "aarch64"])
        self.assertEqual(groups(entries, "aarch64"), [["chain-tools", "chain-lib", "chain-app"]])
        self.assertEqual(entries[0]["name"], "chain-tools and 2 more")
        self.assertEqual(entries[0]["artifact"], "chain-tools-and-2-more")

    def test_changing_the_top_builds_its_dependencies_first(self):
        self.assertEqual(groups(plan("chain-app")), [["chain-tools", "chain-lib", "chain-app"]])

    def test_changing_the_middle_pulls_in_both_ends(self):
        self.assertEqual(groups(plan("chain-lib")), [["chain-tools", "chain-lib", "chain-app"]])


class Diamond(unittest.TestCase):
    ORDER = ["diamond-base", "diamond-left", "diamond-right", "diamond-top"]

    def test_changing_the_base_rebuilds_everything_once(self):
        self.assertEqual(groups(plan("diamond-base")), [self.ORDER])

    def test_changing_one_side(self):
        # diamond-top needs diamond-left; diamond-top's Requires bring in
        # diamond-right, and both sides need diamond-base.
        self.assertEqual(groups(plan("diamond-left")), [self.ORDER])

    def test_file_dependency_under_a_listed_directory(self):
        # diamond-right needs a file inside a directory diamond-base lists.
        self.assertEqual(groups(plan("diamond-right")), [self.ORDER])

    def test_timeout_grows_with_the_group(self):
        self.assertEqual(plan("diamond-base")[0]["timeout"], 240)


class Cycle(unittest.TestCase):
    def test_cycle_fails_clearly(self):
        result = run_plan("cycle-a")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("::error::in-repo dependency cycle", result.stderr)
        self.assertIn("cycle-a", result.stderr)
        self.assertIn("cycle-b", result.stderr)

    def test_cycle_elsewhere_does_not_matter(self):
        self.assertEqual(groups(plan("lone")), [["lone"]])


class Independent(unittest.TestCase):
    def test_lone_package_entry_is_unchanged(self):
        self.assertEqual(plan("lone"), [{
            "packages": "lone", "name": "lone", "artifact": "lone",
            "arch": "x86_64", "runner": "ubuntu-24.04", "timeout": 60}])

    def test_unrelated_packages_stay_in_separate_jobs(self):
        self.assertEqual(groups(plan("lone", "diamond-right")),
                         [Diamond.ORDER, ["lone"]])

    def test_kernels_need_the_label(self):
        self.assertEqual(plan("linux-fixture"), [])
        entries = plan("linux-fixture", kernels=True)
        self.assertEqual(groups(entries), [["linux-fixture"]])
        self.assertEqual(entries[0]["timeout"], 360)

    def test_missing_spec_fails(self):
        result = run_plan("no-such-package")
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing no-such-package/no-such-package.spec", result.stderr)


if __name__ == "__main__":
    unittest.main()
