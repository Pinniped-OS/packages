#!/usr/bin/env python3
"""Move each linux-<soc> package to the newest Linux release.

Reads the newest stable series from kernel.org's releases.json; its x.y is
the newest release Linus has tagged. For every linux-*/kernel-soc.defines on
an older release, it pins the new tarball by the sha256 in kernel.org's
sha256sums.asc, pins the Fedora ARK aarch64 config to the newest dist-git
commit whose kernel.spec builds that release, and regenerates the spec. When
Fedora has no such commit yet, the config stays pinned and the summary says
so. It writes a Markdown summary for the pull request body and prints the new
version, or nothing if every package is current.
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

RELEASES = "https://www.kernel.org/releases.json"
CDN = "https://cdn.kernel.org/pub/linux/kernel"
FEDORA_GIT = "https://src.fedoraproject.org/rpms/kernel.git"
FEDORA_RAW = "https://src.fedoraproject.org/rpms/kernel/raw/{commit}/f/kernel-aarch64-fedora.config"
GLOBAL = re.compile(r"^%global (\w+)[ \t]+(.*)$", re.M)
RELEASE = re.compile(r"^(\d+)\.(\d+)$")


def fetch(url):
    with urllib.request.urlopen(url, timeout=120) as response:
        return response.read()


def key(version):
    match = RELEASE.match(version)
    if not match:
        raise ValueError(f"not a Linus release version: {version!r}")
    return tuple(int(part) for part in match.groups())


def newest_release(releases_url):
    data = json.loads(fetch(releases_url))
    stable = data["latest_stable"]["version"]
    return ".".join(stable.split(".")[:2])


def tarball_sha256(cdn, version):
    series = f"v{version.split('.')[0]}.x"
    sums = fetch(f"{cdn}/{series}/sha256sums.asc").decode()
    for line in sums.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1] == f"linux-{version}.tar.xz":
            return f"{cdn}/{series}", parts[0]
    raise ValueError(f"linux-{version}.tar.xz is not in {cdn}/{series}/sha256sums.asc")


def fedora_commit(fedora_git, version, depth):
    """The newest rawhide commit whose kernel.spec builds <version>.0."""
    wanted = re.compile(rf"^%define specrpmversion {re.escape(version)}\.0$", re.M)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["git", "clone", "-q", "--no-checkout", "--single-branch",
                        "--branch", "rawhide", "--depth", str(depth), fedora_git, tmp],
                       check=True)
        log = subprocess.run(["git", "-C", tmp, "log", "--format=%H", "--", "kernel.spec"],
                             check=True, capture_output=True, text=True).stdout.split()
        for commit in log:
            spec = subprocess.run(["git", "-C", tmp, "show", f"{commit}:kernel.spec"],
                                  capture_output=True, text=True).stdout
            if wanted.search(spec):
                return commit
    return None


def set_global(text, name, value):
    pattern = re.compile(rf"^%global {name}[ \t]+.*$", re.M)
    if not pattern.search(text):
        raise ValueError(f"no %global {name}")
    return pattern.sub(lambda _: f"%global {name} {value}", text, count=1)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--version", help="target release, default: the newest from releases.json")
    parser.add_argument("--releases-url", default=RELEASES)
    parser.add_argument("--cdn", default=CDN)
    parser.add_argument("--fedora-git", default=FEDORA_GIT)
    parser.add_argument("--fedora-raw", default=FEDORA_RAW)
    parser.add_argument("--fedora-depth", type=int, default=600)
    args = parser.parse_args(argv)

    root = args.root
    template = (root / ".github/kernel/kernel-soc.spec.in").read_text()
    target = args.version or newest_release(args.releases_url)
    key(target)
    packages = []
    for defines in sorted(root.glob("linux-*/kernel-soc.defines")):
        current = dict(GLOBAL.findall(defines.read_text()))
        if key(current["tree_tag"]) < key(target):
            packages.append((defines, current))
    if not packages:
        args.summary.write_text("")
        return 0

    tree_url, tree_sha = tarball_sha256(args.cdn, target)
    commit = fedora_commit(args.fedora_git, target, args.fedora_depth)
    if commit:
        ark_url = args.fedora_raw.format(commit=commit)
        ark_sha = hashlib.sha256(fetch(ark_url)).hexdigest()

    lines = [f"Moves the SoC kernels to Linux {target}.", "",
             f"- Tarball: `{tree_url}/linux-{target}.tar.xz`, sha256 `{tree_sha}` "
             "(from kernel.org's `sha256sums.asc`)."]
    if commit:
        lines.append(f"- Fedora ARK aarch64 config: dist-git commit `{commit}`, sha256 `{ark_sha}`.")
    else:
        lines.append(f"- **Fedora config not bumped:** no rawhide commit builds {target}.0 yet, "
                     "so the old config stays pinned. `olddefconfig` fills new symbols with "
                     "defaults; bump it once Fedora catches up.")
    lines += ["", "| Package | From | To |", "| --- | --- | --- |"]
    for defines, current in packages:
        text = defines.read_text()
        text = set_global(text, "kernel_version", f"{target}.0")
        text = set_global(text, "tree_url", tree_url)
        text = set_global(text, "tree_tag", target)
        text = set_global(text, "tree_sha256", tree_sha)
        if commit:
            text = set_global(text, "ark_config_url", ark_url)
            text = set_global(text, "ark_sha256", ark_sha)
        defines.write_text(text)
        package = defines.parent
        (package / f"{package.name}.spec").write_text(text + template)
        lines.append(f"| `{package.name}` | {current['tree_tag']} | {target} |")
        if any(package.glob("*.patch")):
            lines += ["", f"**`{package.name}` carries patches.** Rebase `pinniped/"
                      f"{package.name.removeprefix('linux-')}` onto v{target}, tag it, and run "
                      "`.github/scripts/export-soc-patches.sh` on this branch before merging."]
    args.summary.write_text("\n".join(lines) + "\n")
    print(target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
