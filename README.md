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

## Chromebook audio

[`chromebook-audio`](chromebook-audio/) packages the configuration files from
WeirdTreeThing's
[chromebook-linux-audio](https://github.com/WeirdTreeThing/chromebook-linux-audio)
and its UCM overlay
[alsa-ucm-conf-cros](https://github.com/WeirdTreeThing/alsa-ucm-conf-cros),
each pinned to a commit and checked against a SHA-256 sum. It is for x86_64
Chromebooks on MrChromebox's UEFI firmware. Nothing from the upstream
`setup-audio` script runs. The firmware and topology blobs, and UCM files
that would replace alsa-ucm's, are left out; the spec says why.

| Package | Installs | Applies to |
| --- | --- | --- |
| `chromebook-audio` | Pulls in the two UCM packages below | |
| `chromebook-audio-intel-sof` | UCM for the I2S cards of Intel SOF Chromebooks (Geminilake to Meteor Lake) in `/usr/share/alsa/ucm2`, and `sof-rpl-*` topology names pointing at alsa-sof-firmware's `sof-adl-*` files | Only sound cards with those driver names |
| `chromebook-audio-intel-avs` | UCM for Skylake, Kaby Lake and Apollo Lake Chromebooks on the AVS driver | Only `avs_*` cards on boards alsa-ucm doesn't name |
| `chromebook-audio-intel-sof-options` | `dmic_num=4` for the SOF HDA driver in `/usr/lib/modprobe.d` | Every machine on SOF |
| `chromebook-audio-intel-avs-options` | AVS card names and firmware check, and the MAX98357A amplifier turned off, in `/usr/lib/modprobe.d` | Every machine on AVS |
| `chromebook-audio-wireplumber` | WirePlumber headroom and Pro Audio rules | Every machine |

## Qualcomm phones

[`qcom-common`](qcom-common/) is Nura's `soc-qcom` (pmaports, pkgver 17) as one
RPM, so each Qualcomm overlay requires it instead of repeating a package list.
Its files are pmaports' own, unchanged; the spec header lists where they come
from and why the licence tag is GPL-3.0-only.

| Package | Installs | Requires |
| --- | --- | --- |
| `qcom-common` | A UPower fragment that powers off at a critical battery instead of sleeping, and WirePlumber's `51-qcom.conf` | `bootmac` and `tqftpserv`, plus `upower` and `wireplumber` for the directories its files go in |
| `qcom-common-modem` | `modem-gnss.service`, which sets the modem's GNSS engine and NMEA output once ModemManager is up | `q6voiced`, `msm-modem-uim-selection`, `ModemManager`, `libqmi-utils` |
| `qcom-common-qbootctl` | Nothing | `qbootctl` |
| `qcom-common-vulkan` | Nothing; installs itself beside `qcom-common` and the Vulkan loader | `mesa-vulkan-drivers`, which carries freedreno |
| `qcom-common-call-audio` | The call-audio idle suspend workaround: a script and a user service. Installs itself beside `qcom-common` and PipeWire | `dbus-tools`, `gawk`, `pipewire-utils`, `procps-ng`, `psmisc` |

No preset enables any unit. An image enables `modem-gnss.service` and, for all
users, `call-audio-idle-suspend-workaround.service`, and the units of the
packages above (`qbootctl`, `q6voiced`, `msm-modem-uim-selection`, `bootmac`).

Still missing, so not in any `Requires` (#21): `swclock-offset`, `81voltd` and
`msm-modem` are in neither Fedora 45 nor the Pocketblue and Mobility SIG Coprs.
`bootmac`, `q6voiced` and `msm-modem-uim-selection` exist only in Pocketblue's
`common` Copr, so CI's install step for this package needs that Copr enabled.
`qcom-common` leaves out `soc-qcom`'s GStreamer ranks, which the issue doesn't
ask for.

## ConnMan

[`connman`](connman/) is ConnMan 2.0 for Caspian, whose card shell talks to it
through libconnman-qt. Fedora retired its `connman` package, so this
spec is a stopgap, started from Fedora's last spec; moving it back into Fedora
needs a Fedora packager. It carries six patches from LuneOS's
[meta-webos-ports](https://github.com/webOS-ports/meta-webos-ports) and one
from Fedora's old spec, each with a header naming where it came from and its
licence.

| Package | Installs |
| --- | --- |
| `connman` | `connmand`, `connmanctl` and the units for the daemon and `connman-wait-online`, with the D-Bus policy |
| `connman-vpn` | `connman-vpnd` and its WireGuard plugin |

No preset enables any unit, and the package doesn't conflict with
NetworkManager. An image that uses ConnMan enables `connman.service` and masks
`NetworkManager.service` itself. The spec header lists what else such an image
sets: `WiFiMACRandomization = true` and the online-check URLs in
`/etc/connman/main.conf`, a D-Bus policy for the shell's user (the shipped one
only admits root and, under dbus-broker, `gdm`), and where `/etc/resolv.conf`
points.

## LuneOS card shell

The card shell for Caspian and the libraries it needs, from
[webOS-ports](https://github.com/webOS-ports), each pinned to the commit
LuneOS's meta-webos-ports (branch wrynose) builds.

| Package | Installs |
| --- | --- |
| [`luna-sysmgr-common`](luna-sysmgr-common/) | `libLunaSysMgrCommon`: webOS settings, preferences and device info |
| [`libwebos-application`](libwebos-application/) | `libwebos-application`: app lifecycle over luna-service2 |
| [`luneos-components`](luneos-components/) | The `LunaNext.*`, `LuneOS.*` and `QtQuick.Controls.LuneOS` QML modules |
| [`luna-next-cardshell`](luna-next-cardshell/) | The shell's QML, as the `WebOSCompositor` import of Luna Surface Manager |
| [`libwebosi18n`](libwebosi18n/) | `libwebosi18n`: localization for webOS components in C and C++ |
| [`luna-init`](luna-init/) | Default locale, region, timezone and preference files in `/etc/palm` and `/usr/palm` |
| [`luna-sysservice`](luna-sysservice/) | `com.webos.service.systemservice`: system preferences, locale, time and timezone |
| [`com.webos.service.battery`](com.webos.service.battery/) | `com.webos.service.battery` (batteryd): battery and charger state. It powers the machine off when the battery is flat or removed, but leaves a machine alone that has shown no battery since start |
| [`sleepd`](sleepd/) | `com.palm.sleep`, `com.webos.service.power` and `com.webos.service.alarm`: suspend, alarms and shutdown |
| [`nyx-modules`](nyx-modules/) | The Nyx modules libnyx loads for sleepd, batteryd and the display manager, in `/usr/lib64/nyx/modules`: system, battery, charger, OS and device information, display, keys, touch panel, LEDs, camera flash, haptics, light sensor and USB mass storage mode. Each finds its device at run time. `nyx-modules-tests` has three test programs |
| [`nyx-conf`](nyx-conf/) | `/etc/nyx.conf`, the device paths the Nyx modules read; every value is empty, so the modules look for their devices themselves |
| [`db8`](db8/) | db8, the webOS JSON database (`com.palm.db`, `com.palm.tempdb`, `com.webos.mediadb`), on LevelDB; `db8.service` is not enabled by default |
| [`configd`](configd/) | `configd`, the `com.webos.service.config` service the compositor reads its output geometry from, with `libconfigd` |
| [`configd-data`](configd-data/) | The layer list and empty base layer that `configd` serves |
| [`settingsservice`](settingsservice/) | `SettingsService`, the `com.webos.settingsservice` service for system settings such as the locale. Needs `db8` |
| [`settingsservice-conf`](settingsservice-conf/) | The default settings and setting descriptions `SettingsService` loads, with LuneOS's list of public keys |
| [`configurator`](configurator/) | `com.palm.configurator`, which loads the db8 kinds and permissions in `/etc/palm`; `configurator-db8.service` runs it at boot and is not enabled by default |
| [`luna-appmanager`](luna-appmanager/) | LuneOS's application manager (`com.palm.applicationManager`) and the boot manager the shell waits for |
| [`sam`](sam/) | SAM, `com.webos.service.applicationManager`: the installed applications and launch points the shell's launcher lists, and application launch; `sam.service` is not enabled by default |
| [`webappmanager-stub`](webappmanager-stub/) | A stand-in that registers `com.palm.webappmanager`, so the boot manager leaves its startup state without the web app manager. It runs no web apps; `webappmanager-stub.service` is not enabled by default |
| [`luna-authmanager`](luna-authmanager/) | `com.palm.systemmanager` and `com.webos.service.auth`: the device lock, passcode and EAS policy, with the security policy db8 kinds; `luna-authmanager.service` is not enabled by default |
| [`luna-displaymanager`](luna-displaymanager/) | `com.palm.display`, `com.palm.ambientLightSensor` and `com.palm.SuspendBlocker`: display states, backlight and suspend blocking, with `/etc/palm/luna.conf`; `luna-displaymanager.service` is not enabled by default |
| [`luna-sysmgr-conf`](luna-sysmgr-conf/) | `/etc/palm/luna-platform.conf` and the other platform settings: marks the system as a device, not a desktop, with generic display and hardware defaults. Also `/etc/palm/schemas/localization.schema`, which `libLunaSysMgrCommon` needs to load translated strings |
| [`webos-telephonyd`](webos-telephonyd/) | `webos-telephonyd`, the `com.palm.telephony`, `com.webos.service.telephony` and `com.palm.wan` services: SIM, network, signal and mobile data state for the shell, from oFono and ConnMan. `webos-telephonyd.service` is not enabled by default |

The shell needs no unit of its own. `surface-manager.service` from
`luna-surfacemanager-conf` starts the compositor, which loads the shell's
import. An image enables `ls-hubd.service`, `surface-manager.service` and
`luna-appmanager.service`. The shell and the compositor's QML need the
`qml-webos-*` modules (#79). The boot manager stays in its startup state
until `com.palm.webappmanager` is on the bus. The web app manager itself
(WAM, on LuneOS's patched Chromium) is not packaged, so an image enables
`webappmanager-stub.service` instead, and `sam.service` for the launcher.
Web apps then don't run; QML and native apps do.

The compositor asks for an output with an alpha channel, for video planes
under the graphics. A display that only takes XRGB8888 (virtio-gpu in a
VM, simpledrm, some panels) refuses those frames and stays blank. Setting
`WEBOS_COMPOSITOR_ALPHA_BUFFER=0` for `surface-manager-daemon.service`
makes the output opaque; `/etc/surface-manager.d/surface-manager.env` has
the line, commented out.

The system services above ship systemd units that no preset enables. An
image that runs the shell enables `luna-sysservice.service`,
`com.webos.service.battery.service` and `sleepd.service`, and `db8.service`
and `configurator-db8.service` for the shell's db8 kinds. For the lock
screen and the brightness menu it also enables `luna-authmanager.service`
and `luna-displaymanager.service`. batteryd, sleepd and the display manager
talk to the hardware through nyx-lib's modules, so the image installs
`nyx-modules` too; without it sleepd aborts at start. The image also installs `luna-sysmgr-conf`, which nothing
requires: its `[Hardware] Type=device` makes the display manager blank,
lock and suspend on idle. Without it the display manager runs in desktop
mode and does none of those. Per-device settings such as DPI, grid unit
and the light sensor go in `/etc/palm/luna-<hardware>.conf` from a device
package (see the [`luna-sysmgr-conf` spec](luna-sysmgr-conf/luna-sysmgr-conf.spec)).
sleepd's `10-sleepd.conf`, which sets systemd's
`SuspendState=mem`, is in its documentation; an image that runs sleepd
copies it to `/usr/lib/systemd/sleep.conf.d`. The shell's power menu calls
`com.webos.service.sleep`, a name sleepd doesn't register, so reboot and
power off from the shell don't work yet (#85).

`configd.service` and `settings-service.service` are not enabled by any
preset either; an image enables them next to `ls-hubd.service`. The base
layer that `configd-data` ships is empty, so the compositor still falls back
to a 1920x1080 output until a device package puts its `compositorGeometry`
in `/etc/configd/layers/overlay` (see the
[`configd-data` spec](configd-data/configd-data.spec)).

## Plasma Bigscreen

Fedora 45 ships `plasma-bigscreen` but not the remote control and media apps
that go with it. These are for Elephant, the TV image. Nothing is tested on a
device yet.

| Package | Installs | Source |
| --- | --- | --- |
| [`plasma-remotecontrollers`](plasma-remotecontrollers/) | `plasma-remotecontrollers`, the daemon that turns TV remotes (HDMI-CEC) and game controllers into key and pointer events, its settings module and its udev rule for `/dev/uinput` | The head of `master` (6.4.50), pinned to a commit. KDE has released nothing since the Qt 5 version 5.27.12 |
| [`aura-browser`](aura-browser/) | The Bigscreen web browser | KDE's 26.11.0 tarball |
| [`plank-player`](plank-player/) | The Bigscreen media player | KDE's 26.11.0 tarball |

Each one is checked against a SHA-256 sum in the spec. The two apps need the
`org.kde.bigscreen.ui` QML module, which `plasma-bigscreen` installs, so they
require it. KDE publishes the 26.11.0 tarballs under `unstable` on
download.kde.org; the specs do not check their `.sig` files.

`aura-browser` builds in Brave's ad-block client (MPL-2.0) and a May 2022
EasyList snapshot (GPL-3.0-or-later or CC BY-SA 3.0), which upstream's
licence file doesn't list. The spec declares both and provides `bundled(...)`
for the code. The list is not updated at run time.

`plasma-remotecontrollers` starts in every Plasma session through
`/etc/xdg/autostart`, as upstream installs it, not only in Bigscreen. It is
built with libcec, SDL3 and libevdev, without Wiimote support (Fedora has no
libxwiimote). The spec carries one patch that links Qt6::Qml, without which the
settings module doesn't compile, and moves the udev rule out of `lib64`.

These packages set no default applications. Which media formats `plank-player`
plays depends on the codec libraries an image installs: Fedora's free ffmpeg
leaves out patented codecs such as H.264.

## NugDesk

For Nanophoca, the classic Mac style image (factory#442).

| Package | Installs | Source |
| --- | --- | --- |
| [`nugdesk`](nugdesk/) | NugDesk, [Nugget Linux](https://github.com/ActionRetro/nugget-linux)'s desktop, with twelve of its apps and games, as a Wayland session on labwc: `nugdesk.desktop`, a labwc configuration and theme, and the programs in `/usr/libexec/nugdesk/` | A commit of the `nugdesk` branch; there are no releases |

Nugget Linux runs on vintage Macs and draws on the framebuffer. The two
patches here port its desktop to Wayland, and connect it to the system's
clock, network, sound, Trash, programs and power. Apps whose artwork can't be
passed on, and three that only draw right on a big-endian machine, are left
out; the spec lists them. The build runs the whole session on a headless
screen, on each architecture.

## On-screen console keyboard

[`buffybox`](buffybox/) builds `buffyboard` from postmarketOS's BuffyBox 3.6.0,
an on-screen keyboard for the Linux console on phones and tablets with no
keyboard (factory#304). Fedora 45 has neither BuffyBox nor fbkeyboard. The
`unl0kr` disk unlock screen and `f0rmz` are in the same source but not built.

| Package | Installs |
| --- | --- |
| `buffyboard` | `/usr/bin/buffyboard`, `buffyboard.service` (not enabled), a `getty@.service.d/buffyboard.conf` drop-in, `/etc/buffyboard.conf` and the man pages |

The source tarball and LVGL 9.5.0, which BuffyBox links statically (the spec
provides `bundled(lvgl)`), are each checked against a SHA-256 sum. Upstream's
release tarball does not include LVGL, so the spec downloads it separately.
`buffyboard` draws on `/dev/fb0` only, so it needs a framebuffer console such
as fbcon with getty. Whether it shows over kmscon is untested (factory#304
step 1). No preset enables the unit;
an image decides where it runs. Not tested on a device.

## Checks

On every pull request, CI runs in a `fedora:45` container for each package
that changed:

- `rpmlint` on the spec
- `spectool` to download its sources
- `rpmbuild -bs` to make the source RPM

CI also builds the binary RPMs of each changed package, installs them and
lints them; see [docs/ci.md](docs/ci.md). Kernels are built only on request.
From `main`, the `Publish RPMs` workflow publishes them as a dnf repository in
the `ghcr.io/pinniped-os/packages` image, which the factory installs from;
see [docs/ci.md](docs/ci.md#publishing).

CI also tests the kernel config checker against passing and failing fixtures,
and generates and checks the final configuration of each changed `linux-*`
package without compiling it. Changes to shared kernel inputs also recheck
all kernel packages.

Kernel specs are generated from each package's `kernel-soc.defines` and the
shared `.github/kernel/kernel-soc.spec.in`. After editing either, regenerate:

```bash
cat linux-sdm845/kernel-soc.defines .github/kernel/kernel-soc.spec.in > linux-sdm845/linux-sdm845.spec
```

Each kernel builds a Linux release tarball from kernel.org, pinned by sha256,
against a pinned Fedora ARK aarch64 config. `%prep` verifies both downloads;
`%build` and CI use the same merge and checker script. Binary builds install
the ZBOOT image as `vmlinuz` and the SoC's DTBs below
`/usr/lib/modules/<kernel-release>/`. Per-SoC TOML rules also check that the
drivers needed by the supported devices remain enabled in the final config.

### Carried patches

A SoC's carried patches live as commits on branch `pinniped/<soc>` of
[Pinniped-OS/linux](https://github.com/Pinniped-OS/linux), on top of the Linux
release the package builds. They ship here as `linux-<soc>/*.patch` and are
applied in `%prep`. To add, refresh or drop one:

1. Cherry-pick it onto `pinniped/<soc>` with two trailers: `Link:` to its
   source (lore, or the community tree's commit) and
   `Pinniped-Issue: Pinniped-OS/packages#<n>` for the issue tracking it
   upstream. Drop a patch by reverting it out of the branch (or rebasing) once
   it's merged upstream.
2. Tag the branch `pinniped-<soc>-v<version>-r<N+1>`, for example
   `pinniped-sdm845-v7.3-r1`.
3. Export it, which rewrites the patches, the `Patch` tags in
   `kernel-soc.defines` and the spec:

   ```bash
   .github/scripts/export-soc-patches.sh linux-sdm845 pinniped-sdm845-v7.3-r1
   ```

4. Add the new Kconfig symbols to `<soc>.config`, and the drivers the devices
   need to `<soc>.toml`, then open a pull request.

The export skips commits that only touch the base branch's own `.github/` and
`pinniped/` files. CI fails a `linux-*` package whose patches lack either
trailer or don't match its `Patch` tags (`.github/scripts/check-patches.py`).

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
