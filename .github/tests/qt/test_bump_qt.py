"""Self-tests for bump-qt.py, against a local stand-in for the qtbase headers."""

import hashlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BUMP = ROOT / ".github/scripts/bump-qt.py"
QTWAYLAND = """%global qtegl_version 6.1.0
%global qtegl_url https://example.invalid/v%{qtegl_version}
Name:           qtwayland-webos
Version:        6.0.0^1gitabc
Release:        2%{?dist}
Source1:        %{qtegl_url}/one_p.h
Source2:        %{qtegl_url}/two_p.h
%{?_qt6:Requires: %{_qt6}%{?_isa} = %{_qt6_version}}

%prep
sha256sum -c <<EOF
""" + "0" * 64 + """  %{SOURCE1}
""" + "1" * 64 + """  %{SOURCE2}
EOF

%changelog
* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 6.0.0^1gitabc-2
- Earlier
"""
PINNED = """Name:           shell
Release:        4%{?dist}
Requires:       qt6-qtdeclarative%{?_isa} = %{qtdeclarative_version}

%changelog
* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0-4
- Earlier
"""
UNPINNED = """Name:           other
Release:        1%{?dist}
Requires:       qt6-qtbase%{?_isa}

%changelog
* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0-1
- Earlier
"""


class BumpQtTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.root = self.tmp / "repo"
        for name, text in (("qtwayland-webos", QTWAYLAND), ("shell", PINNED), ("other", UNPINNED)):
            (self.root / name).mkdir(parents=True)
            (self.root / name / f"{name}.spec").write_text(text)
        headers = self.tmp / "qt/v6.2.0"
        headers.mkdir(parents=True)
        (headers / "one_p.h").write_text("one\n")
        (headers / "two_p.h").write_text("two\n")
        self.summary = self.tmp / "summary.md"

    def run_bump(self, *versions):
        listing = self.tmp / "versions"
        listing.write_text("".join(
            f"{name} {version}\n" for name, version in
            zip(("qt6-qtbase", "qt6-qtdeclarative", "qt6-qtwayland"), versions)))
        return subprocess.run(
            [sys.executable, "-B", str(BUMP), "--root", str(self.root),
             "--fedora-versions", str(listing), "--summary", str(self.summary),
             "--headers-url", (self.tmp / "qt").as_uri() + "/v{version}",
             "--date", "Sat Dec 26 2026"],
            capture_output=True, text=True)

    def spec(self, name):
        return (self.root / name / f"{name}.spec").read_text()

    def test_moves_to_fedoras_qt(self):
        result = self.run_bump("6.2.0", "6.2.0", "6.2.0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "6.2.0")
        qtwayland = self.spec("qtwayland-webos")
        self.assertIn("%global qtegl_version 6.2.0\n", qtwayland)
        self.assertIn(hashlib.sha256(b"one\n").hexdigest() + "  %{SOURCE1}\n", qtwayland)
        self.assertIn(hashlib.sha256(b"two\n").hexdigest() + "  %{SOURCE2}\n", qtwayland)
        self.assertIn("Release:        3%{?dist}\n", qtwayland)
        self.assertIn(
            "%changelog\n* Sat Dec 26 2026 Pinniped OS <noreply@pinniped-os.invalid>"
            " - 6.0.0^1gitabc-3\n- Rebuild for Fedora's Qt 6.2.0\n\n* Fri Dec 11", qtwayland)
        self.assertIn("Release:        5%{?dist}\n", self.spec("shell"))
        self.assertIn(" - 1.0-5\n- Rebuild for Fedora's Qt 6.2.0\n", self.spec("shell"))
        self.assertEqual(self.spec("other"), UNPINNED)
        summary = self.summary.read_text()
        self.assertIn("`qtwayland-webos` (3)", summary)
        self.assertIn("`shell` (5)", summary)
        self.assertNotIn("other", summary)

    def test_current_changes_nothing(self):
        result = self.run_bump("6.1.0", "6.1.0", "6.1.0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(self.spec("qtwayland-webos"), QTWAYLAND)
        self.assertEqual(self.spec("shell"), PINNED)

    def test_waits_while_fedora_is_mid_update(self):
        result = self.run_bump("6.2.0", "6.1.0", "6.2.0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(self.spec("qtwayland-webos"), QTWAYLAND)
        self.assertIn("disagree", self.summary.read_text())

    def test_missing_package_is_an_error(self):
        listing = self.tmp / "versions"
        listing.write_text("qt6-qtbase 6.2.0\n")
        result = subprocess.run(
            [sys.executable, "-B", str(BUMP), "--root", str(self.root),
             "--fedora-versions", str(listing), "--summary", str(self.summary)],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("qt6-qtwayland", result.stderr)
        self.assertEqual(self.spec("qtwayland-webos"), QTWAYLAND)

    def test_missing_header_changes_nothing(self):
        result = self.run_bump("6.3.0", "6.3.0", "6.3.0")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.spec("qtwayland-webos"), QTWAYLAND)
        self.assertEqual(self.spec("shell"), PINNED)


if __name__ == "__main__":
    unittest.main()
