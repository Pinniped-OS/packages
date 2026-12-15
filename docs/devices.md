# Device inventory

Add one row per device as support is documented, identifying the actual
source of each component. **Kernel source** is one of `Fedora`, `linux-<soc>`
or `Copr (<repo>)`; [kernels.md](kernels.md) says when a device can move to
`Fedora`.

| Codename | Hardware tag | Kernel source | Firmware source | Bootloader source |
| --- | --- | --- | --- | --- |
| `oneplus-enchilada` (OnePlus 6) | `45-sdm845` | Copr (`pocketblue/sdm845`); `Fedora` is being tested (#35) | From the phone at first boot (droid-juicer, factory#79) | Pocketblue's U-Boot in `boot_a`/`boot_b`, chaining GRUB |
| `pine64-pinephone` (PinePhone 1.2) | none yet | `Fedora`, which has no Wi-Fi up to 7.3.8; `linux-sun50i-a64` carries the fix, not yet tried on the phone (#4) | Fedora's `linux-firmware` | Fedora's `u-boot-sunxi-with-spl.bin` on microSD (factory#250) |
