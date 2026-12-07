# Pinniped OS packages

RPM spec files for what Pinniped OS images need and Fedora doesn't ship: device
kernels and firmware, the gamescope session for Leopard, and anything else the
[factory](https://github.com/Pinniped-OS/factory) can't get from Fedora.

Ask first whether a package belongs upstream in Fedora. If it does, it goes
there, not here.

## Device enablement

For each kernel, firmware or bootloader, use the first suitable source:

1. Fedora itself (for example, RK3588, Pi 4 and most of Pi 5 support).
2. RPMs from an existing Fedora COPR or repository with support for the device:
   Pocketblue's `pocketblue/common` or `pocketblue/sdm845`, the Fedora
   Mobility SIG's `@mobility/...`, or Fedora Asahi Remix's repositories.
   Consume their RPMs rather than rebuilding them.
3. A spec in this repository, ported from Nura's postmarketOS device packages.

Record each device's sources in [the device inventory](docs/devices.md).
[docs/kernels.md](docs/kernels.md) says when a device can drop its
`linux-<soc>` kernel for Fedora's, and how.

## Layout

One folder per package, named for the package, holding its spec file and any
patches or sources that aren't downloaded:

```
<name>/
  <name>.spec
  *.patch
```

Device enablement packages follow Nura's naming so ports trace back to their
sources:

- `linux-<soc>/`: a kernel for an SoC family when Fedora's kernel won't do.
- `firmware-<device>/`: firmware missing from `linux-firmware`.
- `u-boot-<device>/`: U-Boot builds missing from `uboot-images-armv8`.
- `device-<codename>/`: a metapackage requiring the needed packages and
  providing device configuration such as kernel arguments, DTB choice and
  udev rules.

For a new metapackage, start with the following template in
`device-<codename>/device-<codename>.spec`. Replace the placeholders, include
only the dependencies the device needs, and add any configuration files and
their installation before packaging it. This is a template, not a package.

```spec
Name:           device-<codename>
Version:        <version>
Release:        1%{?dist}
Summary:        Device enablement for <codename>
License:        MIT
BuildArch:      noarch

Requires:       <kernel-package>
Requires:       <firmware-package>
Requires:       <bootloader-package>

%description
Device enablement dependencies and configuration for <codename>.

%install

%files
```

## Brand packages

Built from a tagged release of
[Pinniped-OS/branding](https://github.com/Pinniped-OS/branding): its source
tarball and its zip of rendered files, both checked against SHA-256 sums in the
spec. To move to a new release, change `Version:` and the sums.

| Package | Installs |
| --- | --- |
| [`pinniped-logos`](pinniped-logos/) | The `pinniped-os` icon in hicolor (8 PNG sizes, SVG and `pinniped-os-symbolic`), the logos and lockups as `/usr/share/pixmaps/pinniped-os-*.svg`, and in `/usr/share/pinniped-logos/` the favicon and the terminal art (`fastfetch.txt` with fastfetch colour placeholders, plain `pinniped.txt`) |
| [`pinniped-backgrounds`](pinniped-backgrounds/) | The kelp forest wallpapers (Sea Green and the Ringed, Hooded and Leopard tints; day and night; landscape and portrait) as PNG and SVG in `/usr/share/backgrounds/pinniped/`, a GNOME background list with day and night as light and dark, and Plasma wallpaper packages that pick the portrait files on phones. Both use the PNGs |
| [`plymouth-theme-pinniped`](plymouth-theme-pinniped/) | The boot splash in `/usr/share/plymouth/themes/pinniped/` |

They only install files. Which wallpaper, icon, fastfetch logo and Plymouth
theme an image uses is set in the factory, not by these packages.

By default `pinniped-logos` installs beside `fedora-logos` and owns none of its
files. Whether images replace `fedora-logos` is still open (#59). Building with
`rpmbuild --with system_logos` makes the replacement:

- It provides `system-logos` and `redhat-logos`, as `generic-logos` does, so
  packages that require `system-logos` (gdm, plymouth-graphics-libs) accept it.
- It conflicts with `fedora-logos` and `generic-logos`, and adds the
  `start-here` icons they own.
- It has no `Obsoletes`, so it never replaces `fedora-logos` by itself. An
  image opts in with `dnf swap fedora-logos pinniped-logos`.

The replacement still lacks the PNGs that other packages read from
`fedora-logos`, such as `/usr/share/pixmaps/fedora-gdm-logo.png` (the GDM
logo) and `system-logo-white.png`. The branding release needs to provide those
before images use it.

## Checks

On every pull request, CI runs in a `fedora:45` container for each package
that changed:

- `rpmlint` on the spec
- `spectool` to download its sources
- `rpmbuild -bs` to make the source RPM

CI also builds the binary RPMs of each changed package, installs them and
lints them; see [docs/ci.md](docs/ci.md). Kernels are built only on request.
Where the RPMs get published (COPR, or a repository of our own) is still open
in #1.

CI also tests the kernel config checker against passing and failing fixtures,
and generates and checks the final configuration of each changed `linux-*`
package without compiling it. Changes to shared kernel inputs also recheck
all kernel packages.

Kernel specs are generated from each package's `kernel-soc.defines` and the
shared `.github/kernel/kernel-soc.spec.in`. After editing either, regenerate:

```bash
cat linux-sdm845/kernel-soc.defines .github/kernel/kernel-soc.spec.in > linux-sdm845/linux-sdm845.spec
```

The SDM845 tree currently uses the unpatched Linux 7.3 release and a pinned
Fedora ARK aarch64 config. Future carried patches belong in `linux-sdm845/`
with `Link:` and `Pinniped-Issue:` trailers. `%prep` verifies both downloads;
`%build` and CI use the same merge and checker script. Binary builds install
the ZBOOT image as `vmlinuz` and SDM845 DTBs below
`/usr/lib/modules/<kernel-release>/`. Per-SoC TOML rules also check that the
drivers needed by the supported devices remain enabled in the final config.

### Following Linux releases

Every Monday, the `Bump SoC kernels` workflow checks kernel.org for a newer
Linus release. If there is one, it opens a pull request that moves each
`linux-<soc>` package to it (`.github/scripts/bump-soc-kernels.py`):

- The new tarball is pinned by the sha256 in kernel.org's `sha256sums.asc`.
- The Fedora ARK config is pinned to the newest rawhide dist-git commit that
  builds that release. If Fedora hasn't reached the release yet, the old
  config stays and the pull request says so.

Packages that carry patches need their `pinniped/<soc>` branch rebased,
tagged and exported before the pull request merges; the pull request says
which ones. Run the workflow by hand with a version to move to a specific
release.

The workflow opens its pull request with the `KERNEL_BUMP_TOKEN` secret.
Without it, Actions can't open pull requests here, and a pull request opened
with `GITHUB_TOKEN` wouldn't start CI.

## Checking kernel configurations

The checker needs Python 3.11 or newer (for `tomllib`). Run it on the **final**
`.config` after `olddefconfig` and before compiling each kernel/architecture.
It exits 1 and reports the rule set and every violated `CONFIG_` option; invalid
inputs exit 2. For example:

```bash
python3 .github/scripts/kconfig-check.py path/to/.config \
  --rules .github/kconfig/pmaports.toml --rules .github/kconfig/bootc.toml \
  --set community --set uefi --set bootc \
  --arch aarch64 --kernel-version 6.12.3
```

Select additional upstream sets (`lockdown`, `immutable`, `virt`, `rust`,
`selinux`, `nftables`) as appropriate for the kernel; `community` is the
upstream alias and includes its own categories. Some upstream policies, including
hardening and Rust, may differ from Fedora's; select and reconcile them
deliberately rather than silently dropping failures. `uefi` is for UEFI
devices, not a requirement for every platform. The bootc set checks that
SELinux is in `CONFIG_LSM` without imposing an LSM order. Pass the upstream
kernel version (for example `6.12.3` or `6.12-rc1`, without RPM release
suffixes) and the pmaports architecture name; map RPM architecture names where
they differ (for example `armv7hl` to `armv7`).

Rule values `"y"` and `"m"` accept either built-in or module, `"n"` also
accepts an absent option, and `"builtin"` requires `=y`. A list requires
each comma-separated value, while other strings must match exactly. For
bootc, modules required for boot must also be included in the initramfs;
checking `.config` cannot verify that or the device-specific boot/storage
drivers, initramfs compression, filesystem backing store, bootloader, or
runtime SELinux policy, enforcing mode and kernel command-line overrides.

The shared kernel spec packages the checker, both TOML files and the pmaports
license as RPM sources. It invokes the checker from `%build` after generating
`.config`; a failed rule fails both a binary RPM build and the config CI job.

Run the checker's self-tests locally with:

```bash
python3 -B -m unittest discover -s .github/tests/kconfig -p 'test_*.py' -v
```

## Check a package locally

```bash
podman run --rm -it -v "$PWD:/src:z" -w /src registry.fedoraproject.org/fedora:45 \
  bash .github/scripts/check-spec.sh <name>
```

## License

The spec files and scripts here are [MIT](LICENSE). The imported
[pmaports kernel rules](.github/kconfig/pmaports.toml) are GPL-3.0; see their
[license](.github/kconfig/LICENSE.pmaports). Each package keeps its own
upstream license, stated in its spec's `License:` tag. Check the upstream
recipe's license and its compatibility with MIT before porting it; for
example, Pocketblue's main repository is AGPL-3.0.
