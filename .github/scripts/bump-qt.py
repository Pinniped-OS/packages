#!/usr/bin/env python3
"""Move the packages pinned to Fedora's Qt to the Qt Fedora ships now (#77).

qtwayland-webos carries four private headers from the exact qtbase tag
Fedora builds, and it and the packages on top of it require the exact Qt
they were built against. When Fedora updates Qt, the Caspian image stops
installing them until they are rebuilt.

Reads "name version" lines for qt6-qtbase, qt6-qtwayland and
qt6-qtdeclarative, as `dnf repoquery` prints them for the Fedora release
the packages build on. When all three agree and differ from qtegl_version
in qtwayland-webos.spec, it moves qtegl_version and the four header sums to
that tag, and bumps Release with a changelog entry in every spec that pins
Qt. It writes a Markdown summary for the pull request body and prints the
new version, or nothing when there is nothing to do.
"""

import argparse
import hashlib
import re
import sys
import time
import urllib.request
from pathlib import Path

QT_PACKAGES = ("qt6-qtbase", "qt6-qtwayland", "qt6-qtdeclarative")
HEADERS = "https://raw.githubusercontent.com/qt/qtbase/v{version}/src/plugins/platforms/wayland/plugins/hardwareintegration/wayland-egl"
QTEGL = re.compile(r"^(%global qtegl_version[ \t]+)(\S+)$", re.M)
SOURCE = re.compile(r"^Source(\d+):[ \t]+%\{qtegl_url\}/(\S+)$", re.M)
# A Requires that ties the package to the Qt version it was built against.
PIN = re.compile(r"^(?:%\{\?_qt6:)?Requires:.*= %\{_?qt\w*_version\}", re.M)
RELEASE = re.compile(r"^(Release:[ \t]+)(\d+)(%\{\?dist\})$", re.M)
ENTRY = re.compile(r"^(%changelog\n\* .* - )(\S+)-(\d+)$", re.M)
PACKAGER = "Pinniped OS <noreply@pinniped-os.invalid>"


def fetch(url):
    with urllib.request.urlopen(url, timeout=120) as response:
        return response.read()


def fedora_versions(text):
    versions = {}
    for line in text.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[0] in QT_PACKAGES:
            versions[parts[0]] = parts[1]
    missing = [name for name in QT_PACKAGES if name not in versions]
    if missing:
        raise ValueError(f"no version for {', '.join(missing)}")
    return versions


def move_headers(spec, version, headers_url):
    """Point qtwayland-webos.spec at the headers of qtbase tag v<version>."""
    text = spec.read_text()
    sources = SOURCE.findall(text)
    if not sources:
        raise ValueError(f"{spec}: no Source from %{{qtegl_url}}")
    for number, name in sources:
        digest = hashlib.sha256(fetch(f"{headers_url.format(version=version)}/{name}")).hexdigest()
        line = re.compile(rf"^[0-9a-f]{{64}}(  %\{{SOURCE{number}\}})$", re.M)
        text, count = line.subn(rf"{digest}\1", text)
        if count != 1:
            raise ValueError(f"{spec}: no sha256 line for SOURCE{number}")
    text, count = QTEGL.subn(rf"\g<1>{version}", text)
    if count != 1:
        raise ValueError(f"{spec}: no qtegl_version")
    spec.write_text(text)


def bump_release(spec, version, date):
    text = spec.read_text()
    release = RELEASE.search(text)
    entry = ENTRY.search(text)
    if not release or not entry:
        raise ValueError(f"{spec}: no plain Release or %changelog entry to bump")
    new = int(release.group(2)) + 1
    text = RELEASE.sub(rf"\g<1>{new}\g<3>", text, count=1)
    stanza = f"* {date} {PACKAGER} - {entry.group(2)}-{new}\n- Rebuild for Fedora's Qt {version}\n\n"
    text = text.replace("%changelog\n", "%changelog\n" + stanza, 1)
    spec.write_text(text)
    return new


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--fedora-versions", type=Path, required=True,
                        help="file of 'name version' lines from dnf repoquery")
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--headers-url", default=HEADERS)
    parser.add_argument("--date", default=time.strftime("%a %b %d %Y", time.gmtime()))
    args = parser.parse_args()

    versions = fedora_versions(args.fedora_versions.read_text())
    qtwayland = args.root / "qtwayland-webos/qtwayland-webos.spec"
    current = QTEGL.search(qtwayland.read_text())
    if not current:
        raise ValueError(f"{qtwayland}: no qtegl_version")
    current = current.group(2)

    if len(set(versions.values())) != 1:
        # Fedora is part way through a Qt update. A build now would fail on
        # the mixed versions, so wait for the next run.
        listed = ", ".join(f"{name} {versions[name]}" for name in QT_PACKAGES)
        args.summary.write_text(f"Fedora's Qt packages disagree ({listed}); waiting.\n")
        return 0
    version = versions[QT_PACKAGES[0]]
    if version == current:
        args.summary.write_text(f"The Qt pins are current (Qt {version}).\n")
        return 0

    move_headers(qtwayland, version, args.headers_url)
    bumped = []
    for spec in sorted(args.root.glob("*/*.spec")):
        if PIN.search(spec.read_text()):
            bumped.append((spec.parent.name, bump_release(spec, version, args.date)))

    lines = [
        f"Fedora now ships Qt {version}; the packages below were built against Qt {current}",
        "and require exactly that, so the Caspian image can't install them until they",
        "are rebuilt (#77).",
        "",
        f"- `qtwayland-webos`: `qtegl_version` and the four EGL client header sums moved to qtbase `v{version}`",
        "- Release bumped: " + ", ".join(f"`{name}` ({release})" for name, release in bumped),
        "",
        "This pull request's `Build RPMs` run is the test: a failure there is a private",
        "Qt API that changed, and needs a patch before this can merge.",
    ]
    args.summary.write_text("\n".join(lines) + "\n")
    print(version)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        sys.exit(1)
