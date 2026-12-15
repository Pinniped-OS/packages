# What Fedora's kernel lacks for the OnePlus 6

Written 2026-12-13 for #11. This is a source comparison. Nothing here was run
on a device. The on-device result is in #35 and is summarised in
[kernels.md](kernels.md#where-the-oneplus-6-is).

## Answer

Fedora's aarch64 config has one real gap for the OnePlus 6: **`RMNET` is
unreachable**, because `NET_VENDOR_QUALCOMM` is off. The modem data path (IPA)
sends MAP-framed packets, and rmnet is the driver that unwraps them, so mobile
data needs it. Everything else the upstream device tree turns on is enabled in
Fedora: display, GPU, touch, DSPs, QRTR, Wi-Fi, Bluetooth, UFS, charger,
gauge, NFC and speaker audio. Nearly all of those are modules. This matches
the 7.3.6 boot in #35.

The rest of what the phone lacks is not config:

1. **Drivers that are not in Linux 7.3 at all.** No Fedora config can enable
   them. Only a carried patch closes these.
2. **Fixes inside drivers that are enabled.** The option is already on in
   Fedora. The behaviour is wrong or missing without a patch.
3. **Device tree choices.** The upstream tree leaves some hardware off.
4. **Optional options** that Fedora leaves off, mostly debug aids.

The `linux-sdm845` package carries no patches today (`linux-sdm845/kernel-soc.defines`
has the `pinniped_tag` line and no `Patch` tags). So "the fork" here means
the sdm845-mainline tree that Nura and Pocketblue ship, and the sub-issues of
#3 that track it. I did not read that tree.

## Sources

| What | Where |
| --- | --- |
| Fedora config | `kernel-aarch64-fedora.config` at `dd506226d7aa65f6ed5251f17c6e93e7d4c4a126`, the pin in `linux-sdm845/kernel-soc.defines` (`ark_config_url`, sha256 `d9a19b8a...8bca`). Its `kernel.spec` is 7.3.0, release 65. |
| Newer Fedora 45 config | `f45` branch of the same repo, `kernel.spec` 7.3.8. The Qualcomm, `DRM_MSM`, `RMI4`, `PSTORE`, `BQ27`, audio, UFS, `ATH10K`, `SLIM`, `NFC`, `DWC3` and gadget lines are identical to the pin. |
| Linux 7.3 tree | `linux-7.3.tar.xz` from kernel.org, sha256 `87363c24...c953`, the tree `linux-sdm845` builds. I used its `Kconfig` files and `arch/arm64/boot/dts/qcom/sdm845-oneplus-*.dts*`. |
| Repo rules | `linux-sdm845/sdm845.toml`, `.github/kconfig/bootc.toml`, `.github/scripts/kconfig-check.py` |

Line numbers below are lines of the Fedora config at the pin.

## How I compared

I read the upstream OnePlus 6 device tree (`sdm845-oneplus-common.dtsi` and
`sdm845-oneplus-enchilada.dts`), listed the hardware it turns on, and mapped
each block to its Kconfig symbol by hand. Then I looked each symbol up in
Fedora's config. Symbols that Fedora's file doesn't list but that exist in
Kconfig fall in two kinds. Hidden ones have no prompt and another option
selects them (`QCOM_Q6V5_COMMON`, `QCOM_RPROC_COMMON`, `RPMSG_QCOM_GLINK`,
`SND_SOC_QDSP6_AFE` and its siblings, `SND_SOC_WCD_CLASSH`,
`SND_SOC_WCD_MBHC`). They are on whenever their parent is. Symbols with a
prompt that Fedora doesn't list are off. I checked every absent symbol in my
list for a prompt, and only `RMNET` has one.

Fedora's config also passes the repo's own rules, run as CI runs them
(kernel 7.3.0, aarch64):

```
python3 -I .github/scripts/kconfig-check.py kernel-aarch64-fedora.config \
  --rules linux-sdm845/sdm845.toml --rules .github/kconfig/bootc.toml \
  --rules .github/kconfig/pmaports.toml --set category:soc --arch aarch64 --kernel-version 7.3.0
```

Run once with `category:soc` and once with `category:bootc`, both print
"selected kernel config rules passed". The checker treats `y` as "y or m", so
these rules don't force built-in.

## Gaps

### 1. Off in Fedora, in Linux 7.3

| Option | Fedora | Needed | Why | Module or built-in |
| --- | --- | --- | --- | --- |
| `NET_VENDOR_QUALCOMM` | not set (line 5703) | `y` | Menu gate. `RMNET` is sourced inside `if NET_VENDOR_QUALCOMM` (`drivers/net/ethernet/qualcomm/Kconfig` lines 17 and 78), so with the gate off `RMNET` can't be set. | Built-in (bool) |
| `RMNET` | not listed, so off | `m` | IPA's netdev adds MAP headers (`drivers/net/ipa/ipa_endpoint.c` lines 663 to 714, `ipa_modem.c` line 237). `Documentation/networking/device_drivers/cellular/qualcomm/rmnet.rst` names the IP accelerator as a transport that rmnet attaches to. Without it there is no way to split the MAP stream into data links. `QCOM_IPA=m` is on (line 6854) but doesn't depend on it. | Module |

The f45 branch (7.3.8) also has `NET_VENDOR_QUALCOMM` off. Enabling the gate
turns on other Qualcomm Ethernet prompts (for example QCA7000), which default
to off. The repo's `sdm845.toml` checks `QCOM_IPA` but not `RMNET`, so CI
would not notice. The effect on mobile data is from the driver's help text
and docs, not a test. Whether it explains the ModemManager failure in
#35 and #38 is open.

### 2. Not in Linux 7.3 (only a carried patch closes these)

| Option | Fedora | Needed | Why | Module or built-in |
| --- | --- | --- | --- | --- |
| Qualcomm SPMI haptics driver (symbol name from the fork) | none | on | Vibration. The binding `qcom,spmi-haptics.yaml` is in 7.3 but `drivers/input/misc/Kconfig` has no driver for it, and the OnePlus 6 tree has no vibrator node. Fedora's `INPUT_PM8XXX_VIBRATOR=m` (line 3798) is a different driver. Tracked in #41. | Module |
| q6voice (call audio) | none | on | Voice calls. `SND_SOC_QDSP6` selects only core, AFE, ADM, ASM, APM and PRM (`sound/soc/qcom/Kconfig` lines 137 to 152), and `sound/soc/qcom/qdsp6/Makefile` has no voice object. Tracked in #36. | Module |
| Camera sensor and lens drivers | none | on | The tree's `&cci_i2c0` and `&cci_i2c1` list IMX371, IMX519, IMX376K, LC898217XC and SA3103 only as comments. 7.3 has no Kconfig for them. Fedora already has the pipeline: `VIDEO_QCOM_CAMSS=m` (line 10616), `I2C_QCOM_CCI=m`. Tracked in #45. | Module |
| Goodix fingerprint support | none | on | Tracked in #47. Fedora has `QCOM_QSEECOM=y`, the TrustZone app transport it would sit on. I only checked the config side. | Module |

### 3. Enabled in Fedora, fix is a patch

The option is on in Fedora, so nothing to flip. The sub-issue titles say what
the fork changes in each driver.

| Option (Fedora value) | Sub-issue |
| --- | --- |
| `RPMSG_QCOM_GLINK_SMEM=m`, `QRTR_SMD=m` (wake on receive) | #37 |
| `QCOM_QMI_HELPERS=m` (QMI encoder) | #38 |
| `DRM_MSM=m` (display and GPU stability) | #39, #50 |
| `ATH10K_SNOC=m` (in-order rx AMSDU) | #40 |
| `SND_SOC_WCD934X=m` (micbias balance, headset mic) | #42 |
| `CHARGER_QCOM_SMB2=m` (PMI8998 tuning) | #44 |
| `RMI4_CORE=m`, `RMI4_I2C=m` (third-party screen quirks) | #46 |
| `SND_SOC_QDSP6=m`, `SND_SOC_SDM845=m` (ADSP bring-up, silent capture) | #49 |

### 4. Device tree, not config

| Item | What 7.3 does | Why |
| --- | --- | --- |
| USB host (OTG) | `&usb_1_dwc3` sets `dr_mode = "peripheral"` with a comment that mode switching isn't there yet. | #43. Fedora already has dual role: `USB_DWC3_DUAL_ROLE=y` (line 9999), `USB_DWC3=m`, `USB_GADGET=m`. `USB_DWC3_GADGET` and `USB_DWC3_HOST` read "not set" because dual role selects both. |
| Hall sensor | `gpio-hall-sensor` node exists (`sdm845-oneplus-common.dtsi` line 85). | #48 says it gives no interrupts. A node fix, with `KEYBOARD_GPIO=m` (line 4289) already present. |

### 5. Optional options

The phone runs without these. The first three match memory the device tree
reserves.

| Option | Fedora | Needed | Why | Module or built-in |
| --- | --- | --- | --- | --- |
| `PSTORE_CONSOLE` | not set (line 6750) | `y` | The tree reserves a RAM log (`ramoops`, `console-size = <0x40000>`, `sdm845-oneplus-common.dtsi` lines 156 to 163). With it off, the log of a failed boot is lost on reset. Useful for bring-up. | Built-in (bool) |
| `PSTORE_RAM` | `m` (line 6754) | `y` preferred | As a module, ramoops starts only after the module loads, so early panics aren't saved. | Built-in preferred |
| `PSTORE_PMSG`, `PSTORE_FTRACE` | not set (6753, 6752) | `y` | The same node reserves 2 MiB for pmsg and 256 KiB for ftrace. | Built-in (bool) |
| `USB_CONFIGFS_RNDIS` | not set (line 9980) | `y` | Only for USB networking to Windows hosts. ECM, NCM, EEM, ACM and serial are all on (9961 to 9981). | Bool, under a module |

## What Fedora already has

All values from the pinned config. `m` means module and `y` built-in, as
Fedora ships them. Nothing in the OnePlus 6 tree needs more than that except
what the root file system needs, which is the UFS rows. #35 booted with
them as modules, so the initramfs carries them.

| Area | Option | Fedora (line) |
| --- | --- | --- |
| Boot | `ARCH_QCOM` | y (398) |
| Boot | `EFI_ZBOOT` | y (2640) |
| Boot | `SERIAL_QCOM_GENI` | y (8199) |
| Boot | `QCOM_GENI_SE` | y (6846) |
| Boot | `I2C_QCOM_GENI` | y (3491) |
| Boot | `PINCTRL_SDM845` | y (6539) |
| Boot | `SPMI_MSM_PMIC_ARB` | y (9229) |
| Boot | `REGULATOR_QCOM_RPMH` | y (7137) |
| Boot | `QCOM_RPMHPD` | y (6883) |
| Boot | `INTERCONNECT_QCOM_SDM845` | y (3885) |
| Boot | `ARM_SMMU_QCOM` | y (631) |
| Boot | `SDM_GCC_845` | y (7778) |
| Storage (UFS) | `SCSI_UFSHCD_PLATFORM` | m (7757) |
| Storage (UFS) | `SCSI_UFS_QCOM` | m (7760) |
| Storage (UFS) | `PHY_QCOM_QMP_UFS` | m (6388) |
| Display | `DRM_MSM` | m (2189) |
| Display | `DRM_MSM_DPU` | y (2177) |
| Display | `DRM_MSM_DSI` | y (2185) |
| Display | `DRM_MSM_DSI_10NM_PHY` | y (2179) |
| Display | `DRM_PANEL_SAMSUNG_SOFEF00` (OnePlus 6 panel) | m (2310) |
| Display | `DRM_PANEL_SAMSUNG_S6E3FC2X01` (6T panel) | m (2300) |
| Display | `DRM_SIMPLEDRM` (boot framebuffer) | y (2378) |
| Display | `SDM_DISPCC_845`, `SDM_GPUCC_845` | m (7776, 7780) |
| Display | `VIDEO_QCOM_VENUS` | m (10618) |
| Input | `RMI4_CORE`, `RMI4_I2C` | m (7253, 7264) |
| Input | `RMI4_F12` | y (7256) |
| Input | `KEYBOARD_GPIO` (buttons, alert slider) | m (4289) |
| Input | `INPUT_PM8941_PWRKEY` | m (3797) |
| DSPs | `QCOM_Q6V5_PAS` (ADSP, CDSP, SLPI) | m (6875) |
| DSPs | `QCOM_Q6V5_MSS` (modem) | m (6874) |
| DSPs | `QCOM_SYSMON`, `QCOM_PIL_INFO`, `QCOM_MDT_LOADER` | m (6908, 6869, 6861) |
| DSPs | `RPMSG_QCOM_GLINK_SMEM`, `RPMSG_QCOM_SMD`, `RPMSG_CTRL` | m (7313, 7314, 7310) |
| DSPs | `QRTR`, `QRTR_SMD` | m (6945, 6947) |
| DSPs | `QCOM_QMI_HELPERS`, `QCOM_PD_MAPPER`, `QCOM_RMTFS_MEM` | m (6878, 6868, 6882) |
| DSPs | `QCOM_APR`, `QCOM_FASTRPC` | m (6827, 6845) |
| DSPs | `QCOM_IPA` | m (6854) |
| Wireless | `ATH10K_SNOC` (WCN3990 Wi-Fi) | m (674) |
| Wireless | `BT_QCA`, `BT_HCIUART_QCA` | m (1086), y (1070) |
| Wireless | `POWER_SEQUENCING_QCOM_WCN` | m (6671) |
| Wireless | `NFC_NXP_NCI_I2C` | m (5748) |
| Power | `CHARGER_QCOM_SMB2` (PMI8998 charger) | m (1264) |
| Power | `BATTERY_BQ27XXX`, `BATTERY_BQ27XXX_I2C` | m (815, 814) |
| Power | `QCOM_SPMI_RRADC`, `QCOM_SPMI_ADC5`, `QCOM_SPMI_TEMP_ALARM` | m (6902, 6897, 6903) |
| Power | `LEDS_QCOM_FLASH` | m (4474) |
| Audio | `SND_SOC_SDM845`, `SND_SOC_QDSP6` | m (8876, 8813) |
| Audio | `SND_SOC_WCD934X`, `MFD_WCD934X` | m (9009, 4942) |
| Audio | `SLIM_QCOM_NGD_CTRL`, `SOUNDWIRE_QCOM` | m (8277, 9118) |
| Audio | `SND_SOC_MAX98927` (OnePlus 6 amplifier) | m (8765) |
| USB | `USB_DWC3_QCOM`, `PHY_QCOM_QUSB2` | m (10012, 6391) |
| USB | `USB_GADGET`, `USB_CONFIGFS` | m (10041, 9976) |

The OnePlus 6T uses a TFA9894 amplifier, which the 7.3 tree lists only as a
comment (`sdm845-oneplus-fajita.dts`), and 7.3's `SND_SOC_TFA989X` covers the
TFA1 family such as the TFA9895. That is one reason `linux-sdm845` stays for the 6T (see
[kernels.md](kernels.md#what-to-keep)).

Options Fedora leaves off that the phone doesn't need: `QRTR_TUN`,
`RMI4_F54` (a debug interface), `CRYPTO_DEV_QCE`, `EXTCON_QCOM_SPMI_MISC`.


## What to do with this

- `linux-sdm845` now enables `NET_VENDOR_QUALCOMM=y` and `RMNET=m` in
  `linux-sdm845/sdm845.config`, and `sdm845.toml` checks both, so CI fails if
  the merged config loses either. Fedora's own kernel still lacks them; the
  OnePlus 6 can retire `linux-sdm845` only once Fedora enables them (ask
  upstream) or the device is confirmed not to need them.
- Keep the rules in `linux-sdm845/sdm845.toml` for the options already there.
  They cover display, touch, remoteprocs, IPA and Wi-Fi. The UFS, charger,
  gauge, audio, QRTR, GLINK and power-sequencing options above aren't
  checked, so a future Fedora change could drop one unnoticed. Adding them
  is a separate change.
- If a bring-up test needs the kernel log after a hang, ask Fedora for the
  `PSTORE_*` options in section 5 or carry them in the SoC config.
- Retiring `linux-sdm845` for the OnePlus 6 needs the items in sections 1
  to 3 to be merged upstream or marked not needed, per
  [kernels.md](kernels.md#when-a-device-can-retire-its-kernel).

## Not verified

- No device, no build. Everything is config text and Kconfig text.
- The mapping from device tree nodes to Kconfig symbols is by hand, not
  generated, so a block I missed would be missing here. The 7.3.6 boot in
  #35 is the check that nothing basic is absent.
- Whether the drivers load and work with Fedora's options is the question
  #35 answers on hardware, not this page.
- The sub-issue wording in section 3 comes from their titles. I did not read
  the patches in the sdm845-mainline tree, so I can't say which of them
  touch Kconfig.
- That 7.3 has no haptics, voice or camera sensor driver is from the 7.3
  Kconfig files. A driver merged in a later release isn't covered.
