# NugDesk, the classic Mac style desktop of Nugget Linux, run in a Wayland
# session on PCs and ARM boards. For the Nanophoca image (factory#442).
#
# Nugget Linux is a Linux for 68k and PowerPC Macs. Its desktop is one
# program that draws on a framebuffer. There are no releases, so this builds
# a commit of the nugdesk branch, checked against a SHA-256 sum. GitHub makes
# the archive on request: if its sum changes with the commit unchanged,
# re-fetch, compare the contents and update the sum.
#
# Added here, as two patches written so that they could go upstream:
#   - 0001 makes the desktop and its apps right on a little-endian, 64-bit
#     machine, and has the desktop ask Linux (not a Mac's hardware) for the
#     clock, network, volume, Trash, programs and power.
#   - 0002 adds wayland/: the Wayland client, the stand-ins for the Mac's
#     devices, and a labwc session. wayland/NOTES.md says how it works.
#
# Left out of the build, for their artwork's licences: OS-EX (the Aqua style
# theme), FrogSurf, Legend of Moof, Great Borrow Car 6 and DOOM. Apple's
# Chicago font and cursors are never in the source: on a Mac, Nugget Linux
# reads them from the ROM. Super Action Guy, GB Emu and Time Guy 3D only draw
# right on a big-endian machine.
#
# Upstream asks that ports have a name of their own, so nothing here is
# called Nugget Linux, except to say that it is where NugDesk comes from.
#
# The fonts come from the kernel and Microwindows, as upstream's build takes
# them from those sources.

%global commit 0f9b1b412f5157dfa1afc3e47dc1fc86f25b4830
%global snapdate 20261230
%global shortcommit %(c=%{commit}; echo ${c:0:7})
%global linux_fonts https://raw.githubusercontent.com/torvalds/linux/v6.12/lib/fonts
%global microwindows 3b20527696f29ddd6726f291400895a034fbec0a

# compat.c takes the place of open() and other calls with the linker's
# --wrap. Fortified calls and LTO would go past it.
%global _fortify_level 0
%global _lto_cflags %{nil}
# The apps end with a marker the desktop looks for, which strip would remove.
# The linker strips them instead, before the marker goes on.
%global debug_package %{nil}
%global __strip /usr/bin/true

Name:           nugdesk
Version:        0.6^%{snapdate}git%{shortcommit}
Release:        3%{?dist}
Summary:        Classic Mac style desktop from Nugget Linux, for Wayland
# NugDesk, its apps and the kernel's fonts are GPL-2.0-only. X's 6x13 font is
# in the public domain. The two wlroots protocols are HPND-sell-variant. The
# About box's picture is Pinniped OS artwork.
License:        GPL-2.0-only AND LicenseRef-Fedora-Public-Domain AND HPND-sell-variant AND CC-BY-SA-4.0
URL:            https://github.com/ActionRetro/nugget-linux
Source0:        %{url}/archive/%{commit}/nugget-linux-%{commit}.tar.gz
Source1:        %{linux_fonts}/font_6x10.c
Source2:        %{linux_fonts}/font_6x11.c
Source3:        %{linux_fonts}/font_7x14.c
Source4:        %{linux_fonts}/font_8x16.c
Source5:        https://raw.githubusercontent.com/ghaerr/microwindows/%{microwindows}/src/fonts/compiled/X6x13.c
Source10:       nanophoca-about.pbm
Patch:          0001-nugdesk-build-for-little-endian-64-bit-and-Wayland.patch
Patch:          0002-wayland-run-NugDesk-in-a-Wayland-session.patch

BuildRequires:  desktop-file-utils
BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  pkgconfig(libpulse-simple)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-protocols)
BuildRequires:  pkgconfig(wayland-scanner)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  python3
BuildRequires:  systemd-rpm-macros
# For %%check, which runs the session
BuildRequires:  grim
BuildRequires:  labwc
BuildRequires:  wlr-randr
BuildRequires:  wtype

# The session
Requires:       labwc
Requires:       findutils
Requires:       gawk
# gio: opens files and starts programs
Requires:       %{_bindir}/gio
# wpctl: the volume
Requires:       wireplumber
Recommends:     NetworkManager-tui
Recommends:     brightnessctl
Recommends:     wlr-randr
Recommends:     xdg-desktop-portal-gtk
Recommends:     xdg-desktop-portal-wlr
Recommends:     xdg-user-dirs

%description
NugDesk is the desktop of Nugget Linux, Sean Malseed's (Action Retro's) Linux
for vintage Macs: a menu bar, folder windows, a Trash, a terminal, an editor,
small apps and games, in the style of a classic Mac. This package runs it on
today's computers as a Wayland session on labwc, with other programs' windows
beside its own.

%prep
cat <<SUMS | sha256sum -c
cd049188036e321a8fdcc734fd4fb50a7aecd16ab63ef1e360f13fc024581ffb  %{SOURCE0}
6b057ba1a09f0d457960452d6b529ec72d5323e908c71e13353a20794101bbbd  %{SOURCE1}
f00ff455ff2343ffbc5aaa5ac6ec55e85b61ee05444e7d2d358547c9c69ba2a6  %{SOURCE2}
e6ff0db18c8c0f0c814e04b17aabb5b25530c1b4d653bc49990e5fa2ea3d6349  %{SOURCE3}
786c901bd04e74ad7c81627146df2384622e874cea4b3bb76c2e4b35be4af2e6  %{SOURCE4}
cfd0d0130921008ebf32ac2e6d502eb99f964ba4c1f5f9bc2a1a79357f5249ed  %{SOURCE5}
SUMS
%autosetup -p1 -n nugget-linux-%{commit}
mkdir -p wayland/fonts
cp -p %{SOURCE1} %{SOURCE2} %{SOURCE3} %{SOURCE4} %{SOURCE5} wayland/fonts/

%build
%set_build_flags
export LDFLAGS="$LDFLAGS -s"
%make_build -C wayland LOGO=%{SOURCE10}

%install
export LDFLAGS="$LDFLAGS -s"
%make_install -C wayland PREFIX=%{_prefix} LOGO=%{SOURCE10}

%check
# (DesktopNames belongs in a session's file, but the validator only knows
# those of programs)
grep -v '^DesktopNames=' %{buildroot}%{_datadir}/wayland-sessions/nugdesk.desktop > session.desktop
desktop-file-validate session.desktop
# The apps still end with their marker, or the desktop wouldn't list them
for app in %{buildroot}%{_libexecdir}/nugdesk/apps/*; do
    test "$(tail -c 8 "$app")" = NUGAPP1
done
# The session, on a screen that isn't there: a terminal opened, typed in, and
# the desktop logged out of from a script, as upstream's own tests do it
bash %{_builddir}/nugget-linux-%{commit}/wayland/test/session.sh \
    %{buildroot}%{_libexecdir}/nugdesk %{buildroot}%{_datadir}/nugdesk

%post
%systemd_user_post nugdesk-session.target

%preun
%systemd_user_preun nugdesk-session.target

%files
%license LICENSE
%doc wayland/NOTES.md
%{_libexecdir}/nugdesk/
%{_datadir}/nugdesk/
%{_datadir}/themes/NugDesk/
%{_datadir}/wayland-sessions/nugdesk.desktop
%dir %{_datadir}/xdg-desktop-portal
%{_datadir}/xdg-desktop-portal/nugdesk-portals.conf
%{_userunitdir}/nugdesk-session.target

%changelog
* Sat Jan 02 2027 Pinniped OS <noreply@pinniped-os.invalid> - 0.6^20261230git0f9b1b4-3
- Keep the desktop and its windows when the screen changes size
- Send the keyboard to the window in use after it's opened, clicked or tapped
- Don't print the shell's OSC sequences in NugTerm

* Fri Jan 01 2027 Pinniped OS <noreply@pinniped-os.invalid> - 0.6^20261230git0f9b1b4-2
- Fix a crash at login when a keyboard is attached

* Fri Jan 01 2027 Pinniped OS <noreply@pinniped-os.invalid> - 0.6^20261230git0f9b1b4-1
- Package NugDesk from Nugget Linux's nugdesk branch, ported to Wayland
