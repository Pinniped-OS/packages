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

## Check a package locally

```bash
podman run --rm -it -v "$PWD:/src:z" -w /src registry.fedoraproject.org/fedora:45 \
  bash .github/scripts/check-spec.sh <name>
```

## License

The spec files and scripts here are [MIT](LICENSE). Each package keeps its own
upstream license, stated in its spec's `License:` tag. Check the upstream
recipe's license and its compatibility with MIT before porting it; for
example, Pocketblue's main repository is AGPL-3.0.
