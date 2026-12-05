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

## Checks

On every pull request, CI runs in a `fedora:45` container for each package
that changed:

- `rpmlint` on the spec
- `spectool` to download its sources
- `rpmbuild -bs` to make the source RPM

Where the binary RPMs get built and published (COPR, or this repo's own CI) is
still open in #1. These checks work either way.

CI also tests the kernel config checker against passing and failing fixtures.
There are no kernel specs here yet, so this does **not** check any kernel RPMs
until those specs call it.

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

When #20 adds a kernel spec, package the checker and both TOML files as RPM
sources (including the pmaports license), add `BuildRequires: python3 >= 3.11`,
and invoke the checker from `%build` after generating `.config`, using
`%{SOURCE...}` paths and the actual version, architecture and applicable
sets. Do not ignore its exit status. This makes a failed rule fail the binary
RPM build in COPR or another builder as well as local builds; the existing
source-RPM check alone does not execute `%build`.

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
