# ConnMan, the connection manager, for Caspian (Pinniped-OS/packages#69).
#
# Why this is here: Fedora retired connman. src.fedoraproject.org/rpms/connman
# was orphaned for 6+ weeks and its last build was 1.34 (2021). Caspian's card
# shell talks to ConnMan through libconnman-qt, so Caspian needs it.
# Carrying the spec here is a stopgap. Unretiring connman in Fedora needs a
# Fedora packager and is the project owner's call; nothing here does that. If it
# happens, this package goes away.
#
# Where the spec comes from: the last Fedora dist-git spec (1.34-14, the
# commit before the dead.package one), brought up to ConnMan 2.0. Changed
# from it:
#   - Version 2.0. The tarball is checked against the SHA-256 sum that
#     kernel.org publishes in its sha256sums.asc next to it.
#   - License is SPDX. ConnMan's COPYING is GPL-2.0-only; src/shared/util.*
#     and the WireGuard plugin are LGPL-2.1-or-later, and some files say
#     GPL-2.0-or-later.
#   - Dropped: _hardened_build (Fedora's default now); the -devel package
#     (2.0 installs no headers, so connman.pc has nothing to point at); the
#     explicit BuildRequires: wpa_supplicant (configure only probes for the
#     path); the /etc D-Bus policy path (the policy installs under
#     /usr/share/dbus-1 now); the old %%setup, %%patch0 and make syntax.
#   - Kept: the crypto-policies patch, unchanged (it applies to 2.0 as it
#     stands). ConnMan 2.0 still hard-codes TLS 1.0 and SSL 3.0 for its https
#     checks, which Fedora's crypto policies refuse. Also kept: the iptables
#     firewall, the internal DNS backend, the Requires on wpa_supplicant.
#   - Added: a connman-vpn subpackage for the VPN daemon and its WireGuard
#     plugin (it is built whenever a VPN plugin is). The other VPN plugins
#     (OpenVPN, OpenConnect, vpnc, L2TP, PPTP) are not built: each runs an
#     outside client program, and Caspian has no use for them yet.
#
# Switching it on, and NetworkManager:
#   - No preset enables connman.service, connman-vpn.service or
#     connman-wait-online.service. Fedora's default is to leave a new unit
#     disabled, and the %%systemd_post scriptlets only apply the presets.
#     Installing this package changes nothing about the network on its own.
#   - There is no Conflicts: with NetworkManager. Fedora's old spec had none,
#     and the two can be installed together; what they must not do is run
#     together on the same interfaces. Caspian's image (factory build_files/
#     caspian) installs this package, enables connman.service and masks
#     NetworkManager.service. Images that don't use ConnMan don't install it.
#   - DNS: upstream's tmpfiles.d snippet (connman_resolvconf.conf, also in
#     Fedora's old spec) has "L /etc/resolv.conf" pointing at
#     /run/connman/resolv.conf. "L" only makes the link when the path is
#     missing; tested with systemd-tmpfiles --root, an existing symlink (the
#     systemd-resolved stub) or file is left alone. So installing this package
#     can't break DNS on an image that doesn't run ConnMan. The other side: on
#     a Fedora image that has the resolved stub link, connmand's DNS proxy is
#     not in use until the image points /etc/resolv.conf at
#     /run/connman/resolv.conf, or this is rebuilt with
#     --with-dns-backend=systemd-resolved. That is for the image to decide.
#   - D-Bus access: the policy lets root and "at_console" users talk to
#     net.connman. Fedora's dbus-broker reads at_console as a fixed list of
#     system users (gdm only), not as the user on the seat, so a normal
#     session user is refused. The image needs a policy drop-in for the card
#     shell's user or group. Not tested here; this is from the dbus-broker
#     source and the Fedora 45 build.
#
# Patches. meta-webos-ports (branch wrynose, commit bc662a2) carries 27 patch files
# (two are numbered 0001) on ConnMan 2.0, in meta-luneos/recipes-connectivity/connman/connman/. Caspian
# carries six of them, plus the crypto-policies patch of the old Fedora spec.
# Each carried patch has a header naming its origin and licence.
#   - 0008, the per-network MAC address (WiFiMACRandomization in main.conf and
#     the UseDeviceMACAddress service property). libconnman-qt's
#     useDeviceMACAddress patch needs it. It is off unless main.conf turns it
#     on, so the image sets WiFiMACRandomization = true to give the shell's
#     switch something to do. The upstream patch was rebased onto stock 2.0.
#   - 0010, Ethernet.Address follows the address the link has now. Without it
#     a network joined with its own address still shows the hardware one.
#   - 0004, connman-vpnd aborts on Manager.GetConnections with no VPN set up,
#     which libconnman-qt's VpnManager calls.
#   - 0005, a 204 reply counts as online. ConnMan's own check URL
#     (ipv4.connman.net) no longer answers, and stock 2.0 only accepts a 200
#     reply with an X-ConnMan-Status header, so no service ever leaves
#     "ready" on the defaults. The image sets OnlineCheckIPv4URL and
#     OnlineCheckIPv6URL to a generate_204 endpoint.
#   - 0015, no use after free of the regulatory domain. Switching Wi-Fi off
#     and on again within a second makes connmand abort.
#   - 0016, no free of a static table in libxtables. Wi-Fi tethering aborts
#     connmand when it adds the NAT rule, with iptables 1.8.13 or later.
#   - connman-1.33-crypto.patch (Fedora): ConnMan 2.0 still hard-codes TLS 1.0
#     and SSL 3.0 for its https checks, which Fedora's crypto policies refuse.
# Left out: 0001 to 0003 (the webos-connman-adapter API, which is not
# packaged), 0001-android-system (Halium), 0006 (BSSID, Frequency, MaxRate, EncryptionMode), 0007
# (DHCPHostname), 0009, 0011, 0014 and 0020 (smaller fixes), 0012, 0013, 0017
# to 0019 and 0024 to 0026 (MediaTek, Halium, oFono and hotspot work for the
# device ports), 0021 to 0023 (tests of those fixes), and the
# connman-vpn.service drop-in for the L2TP plugin, which is not built. Any of
# them can be added later by taking the file from meta-webos-ports.
# All carried patches are marked Upstream-Status: Pending or not sent, and
# could go to the ConnMan list (connman@lists.linux.dev).

Name:           connman
Version:        2.0
Release:        1%{?dist}
Summary:        Daemon for managing internet connections on Linux
# COPYING is GPL-2.0-only. These files differ:
#   LGPL-2.1-or-later: src/shared/util.[ch], vpn/plugins/libwireguard.c,
#     vpn/plugins/wireguard.h
#   GPL-2.0-or-later: client/*, gdbus/*, src/shared/mnlg.[ch],
#     scripts/libppp-compat.h
License:        GPL-2.0-only AND GPL-2.0-or-later AND LGPL-2.1-or-later
URL:            https://git.kernel.org/pub/scm/network/connman/connman.git
Source0:        https://www.kernel.org/pub/linux/network/connman/connman-%{version}.tar.xz
# https://www.kernel.org/pub/linux/network/connman/sha256sums.asc
%global source0_sha256 d25c2ddc0b5ad13e986ec35ad765ae8d2f4b7acb47c958a05616c943cd082527

# From the last Fedora spec: ConnMan 2.0 still sets the TLS priority to TLS 1.0
# and SSL 3.0 only, which Fedora's crypto policies refuse.
Patch0:         connman-1.33-crypto.patch
# From meta-webos-ports (wrynose, bc662a2). See the notes above.
Patch0004:      0004-vpn-provider-skip-connections-with-no-object-path-i.patch
Patch0005:      0005-wispr-treat-HTTP-204-as-a-successful-online-check.patch
Patch0008:      0008-wifi-give-every-network-its-own-stable-MAC-address.patch
Patch0010:      0010-ipconfig-follow-the-MAC-address-of-the-link.patch
Patch0015:      0015-technology-do-not-free-the-regulatory-domain-it-is-s.patch
Patch0016:      0016-iptables-do-not-let-libxtables-free-the-static-optio.patch

# Patch 0008 adds a source file to Makefile.am, so the build scripts are
# regenerated.
BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  libtool
BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  pkgconfig(dbus-1) >= 1.4
BuildRequires:  pkgconfig(glib-2.0) >= 2.44
BuildRequires:  pkgconfig(gnutls)
BuildRequires:  pkgconfig(libmnl)
BuildRequires:  pkgconfig(xtables) >= 1.4.11
BuildRequires:  pkgconfig(systemd)
BuildRequires:  readline-devel
BuildRequires:  systemd-rpm-macros
%{?systemd_requires}
# connmand drives Wi-Fi through wpa_supplicant over D-Bus.
Requires:       wpa_supplicant >= 1.0

%description
The ConnMan project provides a daemon for managing internet connections within
embedded devices running the Linux operating system. The Connection Manager is
designed to be slim and to use as few resources as possible, so it can be
easily integrated.

This package has the daemon, connmanctl and the plugins for Ethernet, Wi-Fi
(through wpa_supplicant), Bluetooth, oFono, USB gadget and WISPr portals. It
does not enable the service. Do not run it together with NetworkManager on the
same interfaces.

%package vpn
Summary:        ConnMan VPN daemon and WireGuard plugin
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description vpn
The ConnMan VPN daemon, connman-vpnd, with its WireGuard plugin. It does not
enable the service.

%prep
echo "%{source0_sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1

%build
autoreconf -fiv
# The tarball's own firewall default is iptables, and so is the old Fedora
# spec's: Fedora's iptables-devel provides xtables.pc.
# No VPN client plugins except WireGuard; see the notes at the top.
# --with-dns-backend=internal (the default) is kept: connmand answers DNS
# itself and the tmpfiles snippet makes /etc/resolv.conf point at it.
%configure \
    --disable-silent-rules \
    --disable-static \
    --enable-pie \
    --with-firewall=iptables \
    --with-dns-backend=internal \
    --with-systemdunitdir=%{_unitdir} \
    --with-tmpfilesdir=%{_tmpfilesdir}
%make_build

%install
%make_install
# Libtool archives of the plugins.
find %{buildroot} -name '*.la' -delete
# 2.0 installs no headers, so connman.pc has nothing to point at and there is
# no -devel package (the old spec had one for the headers 1.34 installed).
rm -f %{buildroot}%{_libdir}/pkgconfig/connman.pc

%check
%make_build check

%post
%systemd_post connman.service connman-wait-online.service

%preun
%systemd_preun connman.service connman-wait-online.service

%postun
%systemd_postun_with_restart connman.service

%post vpn
%systemd_post connman-vpn.service

%preun vpn
%systemd_preun connman-vpn.service

%postun vpn
%systemd_postun_with_restart connman-vpn.service

%files
%license COPYING
%doc README src/main.conf
%{_bindir}/connmand
%{_bindir}/connmand-wait-online
%{_bindir}/connmanctl
%{_unitdir}/connman.service
%{_unitdir}/connman-wait-online.service
%{_tmpfilesdir}/connman_resolvconf.conf
%{_datadir}/dbus-1/system.d/connman.conf
%{_mandir}/man1/connmanctl.1*
%{_mandir}/man5/connman-service.config.5*
%{_mandir}/man5/connman.conf.5*
%{_mandir}/man8/connman.8*

%files vpn
%{_bindir}/connman-vpnd
%{_unitdir}/connman-vpn.service
%{_datadir}/dbus-1/system-services/net.connman.vpn.service
%{_datadir}/dbus-1/system.d/connman-vpn-dbus.conf
%{_libdir}/connman/
%{_mandir}/man5/connman-vpn.conf.5*
%{_mandir}/man5/connman-vpn-provider.config.5*
%{_mandir}/man8/connman-vpn.8*

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 2.0-1
- Package ConnMan 2.0 from the last Fedora spec (1.34-14), for Caspian
- Drop the -devel package: 2.0 installs no headers
- Keep the Fedora crypto-policies patch
- Carry six meta-webos-ports patches: per-network MAC address, Ethernet
  address follows the link, regulatory domain use after free, iptables free
  of a static table, connman-vpnd abort on GetConnections, a 204 reply
  counts as online
