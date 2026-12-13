# BuffyBox, postmarketOS's suite of graphical apps for the Linux console.
# This spec builds one thing from it: buffyboard, the on-screen keyboard
# for touch devices with no keyboard (factory#304). The source package is
# named for upstream; the binary package is buffyboard. unl0kr (disk
# unlock) and f0rmz are in the source but not built here.
#
# Fedora 45 packages neither BuffyBox nor fbkeyboard (checked in Fedora's
# repositories). The Fedora Mobility SIG's sdm845 Copr has 3.2.0, which is
# older than the fbcon rotation support of 3.4.0.
#
# Sources:
#   - Source0 is the source tarball upstream uploaded for the 3.6.0 release
#     and linked from the release page. Its sum is stable, unlike GitLab's
#     archive of the tag. Upstream's README says that tarball includes the
#     LVGL submodule, but it doesn't (checked: no lvgl directory), and the
#     tag archive has an empty one.
#   - Source1 is LVGL 9.5.0, the commit the 3.6.0 tag pins as its lvgl
#     submodule (85aa60d, v9.5.0). Upstream links LVGL statically and
#     compiles its sources into the binary, so this is a bundled library.
#     It is unpacked into lvgl/ in %%prep.
# Both are checked against SHA-256 sums.
#
# Built with systemd=true, which installs buffyboard.service and a drop-in
# for getty@.service. The unit is not enabled and no preset enables it: an
# image decides where it runs (a udev rule on touch-only devices, in the
# factory design). The drop-in only sends SIGUSR1 to a running buffyboard
# after a getty starts, so it redraws; with no buffyboard running the kill
# fails and is ignored. The drop-in also sets StandardError=journal for every
# getty@ instance on the machine.
#
# The framebuffer backend is the only one buffyboard uses, so libdrm is not
# a dependency. Man pages are built for buffyboard only. Upstream installs
# its example config as /etc/buffyboard.conf, every line commented out, and
# the program reads that file after the vendor file
# /usr/share/buffyboard/buffyboard.conf, which nothing installs. An image
# that sets a layout or theme can drop a file in /etc/buffyboard.conf.d/.
#
# Not tested on a device.

%global lvgl_version 9.5.0

Name:           buffybox
Version:        3.6.0
Release:        1%{?dist}
Summary:        On-screen console keyboard (BuffyBox suite, buffyboard only)
# BuffyBox's own code and the squeekboard layouts it embeds are
# GPL-3.0-or-later (upstream's COPYING and the SPDX line of its source files).
# LVGL, statically linked, is MIT. The embedded font is Open Sans (Apache-2.0)
# and the Font Awesome 5 font file (OFL-1.1), per shared/fonts/README.md.
# The mouse cursor bitmap (shared/cursor, linked in) has no licence line.
# shared/cursor/README.md says it is adapted from Ubuntu's Yaru theme, whose
# icons are CC-BY-SA-4.0 (Yaru's debian/copyright); buffyboard/README.md says
# it was taken from LVGL's simulator (MIT), but the bytes differ from that
# file. CC-BY-SA-4.0 is listed to be safe. Ask upstream which one applies.
License:        GPL-3.0-or-later AND MIT AND Apache-2.0 AND OFL-1.1 AND CC-BY-SA-4.0
URL:            https://gitlab.nura.eco/nura/buffybox
Source0:        https://gitlab.nura.eco/-/project/172/uploads/c09c9c67bc3b6dce0f7c7a1d592086ff/%{name}-%{version}.tar.gz
Source1:        https://github.com/lvgl/lvgl/archive/refs/tags/v%{lvgl_version}/lvgl-%{lvgl_version}.tar.gz

BuildRequires:  gcc
BuildRequires:  meson
BuildRequires:  scdoc
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(inih)
BuildRequires:  pkgconfig(libinput)
BuildRequires:  pkgconfig(libudev)
BuildRequires:  pkgconfig(systemd)
BuildRequires:  pkgconfig(xkbcommon)

# The main package has no files, so the build makes only buffyboard.

%description
BuffyBox is a suite of graphical applications for the Linux console. This
source package builds buffyboard from it.

%package -n buffyboard
Summary:        Touch-enabled on-screen keyboard for the Linux console
License:        GPL-3.0-or-later AND MIT AND Apache-2.0 AND OFL-1.1 AND CC-BY-SA-4.0
Provides:       bundled(lvgl) = %{lvgl_version}
%{?systemd_requires}

%description -n buffyboard
Buffyboard is an on-screen keyboard for virtual terminals, for phones and
tablets with no keyboard. It draws on the Linux framebuffer (/dev/fb0) and
sends key presses to the kernel through a uinput device, so the console
keymap has to match its layout. It needs the uinput kernel module.

It draws only to the framebuffer, so it is meant for a console on fbcon
(with getty), not one drawn through DRM such as kmscon's.

The package installs a systemd unit, buffyboard.service, which is not
enabled. The configuration file is /etc/buffyboard.conf.

%prep
echo "45c02e4b787362094be0a5e66fdd3298e5246784aae54f9486716262645512d0  %{SOURCE0}" | sha256sum -c
echo "34a955cdf3a2d005507b704e87357af669a114523b6d3f77b5344fdc68717bc6  %{SOURCE1}" | sha256sum -c
%setup -q
# The tarball has no lvgl directory (see the header).
mkdir lvgl
tar -xzf %{SOURCE1} -C lvgl --strip-components=1

%build
# Configure still reads unl0kr's and f0rmz's meson files, which want libdrm
# for the drm backend; buffyboard doesn't use it.
%meson -Dsystemd=true -Dman=true -Dlvgl_backends=framebuffer
%meson_build buffyboard/buffyboard man/buffyboard.1 man/buffyboard.conf.5

%install
%meson_install --tags buffyboard

%check
# Upstream's tests need a framebuffer and a running display; this runs the
# built binary far enough to check that it links and reports its version.
# 3.6.0's -V prints "unl0kr 3.6.0" on stderr (a copy-paste slip in the
# shared option code), so this checks the version number only.
out="$(%{_vpath_builddir}/buffyboard/buffyboard -V 2>&1 || true)"
echo "${out}"
echo "${out}" | grep -F '%{version}'

%post -n buffyboard
%systemd_post buffyboard.service

%preun -n buffyboard
%systemd_preun buffyboard.service

%postun -n buffyboard
%systemd_postun_with_restart buffyboard.service

%files -n buffyboard
%license COPYING
%doc buffyboard/README.md CHANGELOG.md
%config(noreplace) %{_sysconfdir}/buffyboard.conf
%{_bindir}/buffyboard
%{_unitdir}/buffyboard.service
%{_unitdir}/getty@.service.d/
%{_mandir}/man1/buffyboard.1*
%{_mandir}/man5/buffyboard.conf.5*

%changelog
* Sun Dec 13 2026 Pinniped OS <noreply@pinniped-os.invalid> - 3.6.0-1
- Package buffyboard from BuffyBox 3.6.0 with systemd unit and getty drop-in
