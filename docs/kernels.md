# Device kernels and how to retire them

A `linux-<soc>` package exists only because Fedora's own kernel can't drive a
device yet. The goal for every device is Fedora's kernel. This page says when a
device can switch to it, how to switch, and when the `linux-<soc>` package can
go.

Each device's current kernel is in the **Kernel source** column of
[devices.md](devices.md), as one of:

- `Fedora`: Fedora's own `kernel` package.
- `linux-<soc>`: this repository's kernel for the SoC.
- `Copr (<repo>)`: someone else's kernel RPMs, for example Pocketblue's
  `pocketblue/sdm845`.

## When a device can retire its kernel

Both of these must hold:

1. **The device works on Fedora's kernel.** Build the device's image with
   Fedora's kernel and pass its acceptance list on real hardware. For SDM845
   phones that's factory's `SDM845_KERNEL=fedora` build (factory#196); other
   platforms need the same kind of switch. Record the result on the device's
   tracking issue, with a row per feature for the old kernel and Fedora's.
2. **Nothing it needs is still carried.** Every patch in `linux-<soc>` that
   this device needs is either merged upstream and in the Fedora kernel you
   tested, or closed as not needed for this device, with the reason written
   on its issue. Device-tree patches count too.

Check firmware separately, because it isn't the kernel's. Upstream device trees
use linux-firmware's names (`qcom/sdm845/OnePlus/enchilada/`) where older
community trees used their own (`qcom/sdm845/oneplus6/`). If the device's
firmware comes from the phone (droid-juicer), it has to be reachable under the
upstream names (factory#214). Otherwise Fedora's kernel boots without its DSPs,
modem, GPU or Wi-Fi, which looks like a kernel failure but isn't.

## Steps

1. Make Fedora's kernel the default for the device in factory: the platform
   overlay stops replacing the kernel, and its build checks stop requiring the
   old kernel's vendor.
2. Ship the device tree with the kernel, not the bootloader. On SDM845, U-Boot
   hands the kernel the copy on the ESP unless the boot entry names one, so a
   deployment with Fedora's kernel must carry
   `/usr/lib/modules/<kver>/devicetree` (ostree writes it into the BLS entry
   as `devicetree`) or get a mainline U-Boot (factory#78).
3. Change the device's row in [devices.md](devices.md) to `Fedora`.
4. Drop the device's options from `linux-<soc>/<soc>.toml` and any patches only
   it needed.
5. Remove the `linux-<soc>` package once no device in [devices.md](devices.md)
   lists it.

## What to keep

A `linux-<soc>` package stays while any device on that SoC still lists it.
Retiring one phone doesn't retire the SoC: the OnePlus 6 can move to Fedora's
kernel while the OnePlus 6T (its TFA98xx amplifier) or the Poco F1 still need
`linux-sdm845`.

## Where the OnePlus 6 is

The OnePlus 6 is the first candidate (#11, #35). On 2026-12-05, Fedora's
7.3.6 kernel with the upstream device tree booted it to the greeter. Wi-Fi,
Bluetooth, the GPU, the DSPs, sensors and charging worked. Calls (#36), the
modem in ModemManager (#38), microphone capture (#49) and haptics (#41) didn't.
Those, and the other sub-issues of #11, are what stands between it and
`Fedora` in the table.

What Fedora's config lacks for the phone, option by option, is in
[oneplus6-kernel-gaps.md](oneplus6-kernel-gaps.md).
