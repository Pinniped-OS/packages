import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
CHECKER = ROOT / ".github/scripts/kconfig-check.py"
RULES = ROOT / ".github/kconfig"
FIXTURES = Path(__file__).resolve().parent


class KconfigCheckTests(unittest.TestCase):
    def run_check(self, config, *args):
        return subprocess.run(
            [sys.executable, str(CHECKER), str(config), *args],
            text=True, capture_output=True, check=False,
        )

    def test_bootc_fixtures(self):
        args = ("--rules", str(RULES / "bootc.toml"), "--set", "bootc",
                "--arch", "aarch64", "--kernel-version", "6.12")
        passing = self.run_check(FIXTURES / "pass.config", *args)
        self.assertEqual(passing.returncode, 0, passing.stderr)
        failing = self.run_check(FIXTURES / "fail.config", *args)
        self.assertEqual(failing.returncode, 1, failing.stderr)
        for option in ("BINFMT_ELF", "EROFS_FS", "SECURITY_SELINUX", "LSM"):
            self.assertIn(f"bootc (>=0.0.0, all): CONFIG_{option}:", failing.stderr)

    def test_upstream_version_arch_and_multiple_rule_files(self):
        args = ("--rules", str(RULES / "pmaports.toml"),
                "--rules", str(RULES / "bootc.toml"),
                "--set", "bootc", "--set", "rust", "--arch", "aarch64")
        before = self.run_check(FIXTURES / "pass.config", *args, "--kernel-version", "6.9-rc1")
        self.assertEqual(before.returncode, 0, before.stderr)
        after = self.run_check(FIXTURES / "pass.config", *args, "--kernel-version", "6.9")
        self.assertEqual(after.returncode, 1, after.stderr)
        self.assertIn("rust (>=6.9.0, aarch64): CONFIG_RUST:", after.stderr)
        other_arch = self.run_check(
            FIXTURES / "pass.config", "--rules", str(RULES / "pmaports.toml"),
            "--set", "rust", "--arch", "riscv64", "--kernel-version", "6.9")
        self.assertEqual(other_arch.returncode, 0, other_arch.stderr)

    def test_upstream_sets_and_aliases_are_selectable(self):
        expected = {
            "community": "default (>=0.0.0, all): CONFIG_CGROUPS",
            "uefi": "CONFIG_EFI_STUB",
            "lockdown": "CONFIG_LOCK_DOWN_KERNEL_FORCE_INTEGRITY",
            "immutable": "CONFIG_DM_VERITY",
            "virt": "CONFIG_HW_RANDOM_VIRTIO",
            "rust": "CONFIG_RUST",
            "selinux": "CONFIG_DEFAULT_SECURITY_SELINUX",
            "nftables": "CONFIG_NF_TABLES",
        }
        for name, option in expected.items():
            with self.subTest(name=name):
                result = self.run_check(
                    FIXTURES / "pass.config", "--rules", str(RULES / "pmaports.toml"),
                    "--set", name, "--arch", "x86_64", "--kernel-version", "6.12")
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(option, result.stderr)

    def test_sdm845_device_rules(self):
        rules = ROOT / "linux-sdm845/sdm845.toml"
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "config"
            options = ("ARCH_QCOM", "EFI_ZBOOT", "DRM_MSM",
                       "DRM_PANEL_SAMSUNG_SOFEF00", "DRM_PANEL_SAMSUNG_S6E3FC2X01",
                       "RMI4_CORE", "RMI4_I2C", "QCOM_Q6V5_MSS", "QCOM_Q6V5_PAS",
                       "QCOM_IPA", "ATH10K_SNOC", "NET_VENDOR_QUALCOMM", "RMNET")
            config.write_text("".join(f"CONFIG_{option}=y\n" for option in options))
            args = ("--rules", str(rules), "--set", "soc",
                    "--arch", "aarch64", "--kernel-version", "7.3")
            result = self.run_check(config, *args)
            self.assertEqual(result.returncode, 0, result.stderr)
            config.write_text(config.read_text().replace(
                "CONFIG_DRM_PANEL_SAMSUNG_SOFEF00=y",
                "# CONFIG_DRM_PANEL_SAMSUNG_SOFEF00 is not set"))
            result = self.run_check(config, *args)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("CONFIG_DRM_PANEL_SAMSUNG_SOFEF00:", result.stderr)

    def test_sdm845_rmnet_needs_its_menu_gate(self):
        # Fedora's aarch64 config has "# CONFIG_NET_VENDOR_QUALCOMM is not set",
        # which hides RMNET. The rules must fail on that, and pass as modules.
        rules = ROOT / "linux-sdm845/sdm845.toml"
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "config"
            options = ("ARCH_QCOM", "EFI_ZBOOT", "DRM_MSM",
                       "DRM_PANEL_SAMSUNG_SOFEF00", "DRM_PANEL_SAMSUNG_S6E3FC2X01",
                       "RMI4_CORE", "RMI4_I2C", "QCOM_Q6V5_MSS", "QCOM_Q6V5_PAS",
                       "QCOM_IPA", "ATH10K_SNOC")
            base = "".join(f"CONFIG_{option}=y\n" for option in options)
            args = ("--rules", str(rules), "--set", "soc",
                    "--arch", "aarch64", "--kernel-version", "7.3")
            config.write_text(base + "CONFIG_NET_VENDOR_QUALCOMM=y\nCONFIG_RMNET=m\n")
            result = self.run_check(config, *args)
            self.assertEqual(result.returncode, 0, result.stderr)
            config.write_text(base + "# CONFIG_NET_VENDOR_QUALCOMM is not set\n")
            result = self.run_check(config, *args)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("CONFIG_NET_VENDOR_QUALCOMM:", result.stderr)
            self.assertIn("CONFIG_RMNET:", result.stderr)
            config.write_text(base + "CONFIG_NET_VENDOR_QUALCOMM=y\n")
            result = self.run_check(config, *args)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertNotIn("CONFIG_NET_VENDOR_QUALCOMM:", result.stderr)
            self.assertIn("CONFIG_RMNET:", result.stderr)

    def test_sdm845_fragment_enables_rmnet(self):
        # The checker runs on the merged config in CI; this catches a dropped
        # fragment line before the kernel config job does.
        lines = (ROOT / "linux-sdm845/sdm845.config").read_text().splitlines()
        self.assertIn("CONFIG_NET_VENDOR_QUALCOMM=y", lines)
        self.assertIn("CONFIG_RMNET=m", lines)

    def test_rule_semantics_and_input_errors(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            rules = path / "rules.toml"
            config = path / "config"
            rules.write_text(
                '[aliases]\ngroup = ["category:example"]\n'
                '["category:example".">=6.1 <6.2"."x86_64"]\n'
                'ENABLED = "y"\nDISABLED = "n"\nBUILTIN = "builtin"\n'
                'TEXT = "abc"\nLIST = ["one", "two"]\n'
                'SCSI_DC395x = "y"\nMT76x02_LIB = "n"\n'
            )
            config.write_text('CONFIG_ENABLED=m\nCONFIG_BUILTIN=y\n'
                              'CONFIG_TEXT="abc"\nCONFIG_LIST="two,one"\n'
                              'CONFIG_SCSI_DC395x=m\n# CONFIG_MT76x02_LIB is not set\n')
            args = ("--rules", str(rules), "--set", "group",
                    "--arch", "x86_64", "--kernel-version", "6.1")
            result = self.run_check(config, *args)
            self.assertEqual(result.returncode, 0, result.stderr)
            config.write_text('CONFIG_ENABLED=n\nCONFIG_DISABLED=y\nCONFIG_BUILTIN=m\n'
                              'CONFIG_TEXT="def"\nCONFIG_LIST="someone,two"\n')
            result = self.run_check(config, *args)
            self.assertEqual(result.returncode, 1, result.stderr)
            for name in ("ENABLED", "DISABLED", "BUILTIN", "TEXT", "LIST"):
                self.assertIn(f"CONFIG_{name}:", result.stderr)
            config.write_text("CONFIG_ENABLED=y\nCONFIG_ENABLED=m\n")
            result = self.run_check(config, *args)
            self.assertEqual(result.returncode, 2)
            self.assertIn("duplicate CONFIG_ENABLED", result.stderr)
            config.write_text("CONFIG_ENABLED=y\n")
            result = self.run_check(config, "--rules", str(rules), "--set", "typo",
                                    "--arch", "x86_64", "--kernel-version", "6.1")
            self.assertEqual(result.returncode, 2)
            self.assertIn("unknown rule set", result.stderr)
            result = self.run_check(config, "--rules", str(rules), "--set", "group",
                                    "--arch", "typo", "--kernel-version", "6.1")
            self.assertEqual(result.returncode, 2)
            result = self.run_check(config, "--rules", str(rules), "--set", "group",
                                    "--arch", "x86_64", "--kernel-version", "6.1-bad")
            self.assertEqual(result.returncode, 2)
            self.assertIn("invalid kernel version", result.stderr)


if __name__ == "__main__":
    unittest.main()
