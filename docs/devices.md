# Device inventory

Add one row per device as support is documented, identifying the actual
source of each component. **Kernel source** is one of `Fedora`, `linux-<soc>`
or `Copr (<repo>)`; [kernels.md](kernels.md) says when a device can move to
`Fedora`.

| Codename | Hardware tag | Kernel source | Firmware source | Bootloader source |
| --- | --- | --- | --- | --- |
| `oneplus-enchilada` (OnePlus 6) | `45-sdm845` | Copr (`pocketblue/sdm845`); `Fedora` is being tested (#35) | From the phone at first boot (droid-juicer, factory#79) | Pocketblue's U-Boot in `boot_a`/`boot_b`, chaining GRUB |
