#!/usr/bin/env python3
"""Check a SoC kernel package's carried patches.

Every linux-<soc>/*.patch must be listed, in order, as a Patch tag in the
package's kernel-soc.defines, and its commit message must carry a Link:
trailer to its source and a Pinniped-Issue: trailer naming the issue that
tracks it. Exits 1 on a violation and 2 on invalid input.
"""

import argparse
import re
import sys
from pathlib import Path

PATCH_TAG = re.compile(r"^Patch(\d+):\s+(\S+)\s*$")
LINK = re.compile(r"^Link:\s+https?://\S+$")
ISSUE = re.compile(r"^Pinniped-Issue:\s+Pinniped-OS/[A-Za-z0-9_.-]+#\d+$")


def message(path):
    """Return the commit message lines of a git format-patch file."""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if line.startswith("Subject:"))
    except StopIteration:
        raise ValueError(f"{path}: not a git format-patch file (no Subject:)") from None
    body = []
    for line in lines[start + 1:]:
        if line == "---" or line.startswith("diff --git "):
            break
        body.append(line)
    return body


def listed(defines):
    tags = []
    for line in defines.read_text(encoding="utf-8").splitlines():
        match = PATCH_TAG.match(line)
        if match:
            tags.append((int(match.group(1)), match.group(2)))
    return [name for _, name in sorted(tags)]


def check(package):
    errors = []
    defines = package / "kernel-soc.defines"
    if not defines.is_file():
        raise ValueError(f"{package}: missing kernel-soc.defines")
    files = sorted(p.name for p in package.glob("*.patch"))
    tags = listed(defines)
    if tags != files:
        errors.append(f"{defines}: Patch tags {tags} don't match the patch files {files}; "
                      "rerun .github/scripts/export-soc-patches.sh")
    for name in files:
        path = package / name
        body = message(path)
        if not any(LINK.match(line) for line in body):
            errors.append(f"{path}: no 'Link: <url>' trailer")
        if not any(ISSUE.match(line) for line in body):
            errors.append(f"{path}: no 'Pinniped-Issue: Pinniped-OS/<repo>#<n>' trailer")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("packages", nargs="+", type=Path, help="linux-<soc> package directories")
    args = parser.parse_args(argv)
    errors = []
    try:
        for package in args.packages:
            errors += check(package)
    except (OSError, ValueError) as error:
        print(f"check-patches: {error}", file=sys.stderr)
        return 2
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        print(f"{len(errors)} carried patch problem(s)", file=sys.stderr)
        return 1
    print("carried patches checked: " + " ".join(str(p) for p in args.packages))
    return 0


if __name__ == "__main__":
    sys.exit(main())
