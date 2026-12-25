# luna-next-cardshell, the LuneOS card shell, for Caspian (factory#101).
# It is QML that runs inside Luna Surface Manager: it installs the
# WebOSCompositor import (a ViewsRoot that replaces the compositor's
# default views), which luna-surfacemanager's base QML loads.
#
# Source: webOS-ports/luna-next-cardshell at the commit meta-webos-ports
# (branch wrynose) builds (meta-luneos/recipes-luneos/luna-next-cardshell,
# PV 0.6-0). The repository has no tags, so this pins the commit.
#
# Built as meta-webos-ports builds it (webos_cmake), with the shell in
# %%{_qt6_qmldir}/WebOSCompositor. luna-surfacemanager-base owns that
# directory too and puts only a README in it. The package has no compiled
# code, but %%{_qt6_qmldir} is under %%{_libdir}, so it is not noarch.
#
# Starting it: nothing to add. surface-manager.service and
# surface-manager-daemon.service from luna-surfacemanager-conf start the
# compositor, which finds this WebOSCompositor import by itself; LuneOS sets
# no extra environment for the shell. An image enables ls-hubd.service and
# surface-manager.service and boots to graphical.target with no display
# manager. A wayland-sessions file would not fit: the compositor runs as a
# root system service on DRM, not in a user session.
#
# Also installed, as the recipe does: the db8 kinds and permissions for the
# launcher, in /etc/palm/db. db8 is not packaged yet; they are only read by
# it. Left out:
#   - files/tweaks/luna-next-cardshell.json, which goes to
#     /usr/palm/services/org.webosports.service.tweaks.prefs for the tweaks
#     service. That service is not packaged; without it the shell uses its
#     defaults.
#   - qml/images/background.jpg and its CC BY-NC-SA 3.0 licence text. COPYING
#     puts the shell's old background under that non-free licence, and
#     nothing in the QML loads it (the wallpaper comes from the system
#     service's preferences).
#   - The LuneOS system sounds (/usr/palm/sounds) and wallpapers. The shell
#     plays and shows them when they exist and starts without them.
#
# QML imports, which rpm does not see: WebOSServices (qml-webos-bridge),
# which Notifications/NotificationAlertsArea.qml imports. The modules
# luna-surfacemanager-base's own QML imports come through -base.
#
# The recipe's run-time list also names libqofono (QOfono), but no QML here
# imports it; the shell reaches oFono over D-Bus (Nemo.DBus).
#
# Licence: COPYING lists the Apache-2.0 images and gives everything else as
# GPL-3.0. Most QML headers say GPL-3.0-or-later, some Apache-2.0, and
# Utils/ScreenGestureArea.qml (from colorful-home) MIT.

%global commit 933a437165a2f9b04f26c0e2b4cd6c3aa5e78dc1
%global sha256 3b8882e8d51cadb3a7a9ee61f3ef7cbe8b676dd06a58758cdbaaab45396c0562
%global snapdate 20261202
%global shortcommit %(c=%{commit}; echo ${c:0:7})

%global shelldir %{_qt6_qmldir}/WebOSCompositor

# QML and images only.
%global debug_package %{nil}

Name:           luna-next-cardshell
Version:        0.6^%{snapdate}git%{shortcommit}
Release:        3%{?dist}
Summary:        The LuneOS card shell
License:        GPL-3.0-only AND GPL-3.0-or-later AND Apache-2.0 AND MIT
URL:            https://github.com/webOS-ports/luna-next-cardshell
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
# project() checks for C and C++ compilers, though nothing is compiled.
BuildRequires:  gcc
BuildRequires:  gcc-c++
# For %%{_qt6_qmldir}.
BuildRequires:  qt6-rpm-macros

# The QML imports, which rpm does not see.
# WebOSCompositorBase and WebOSCoreCompositor, and the compositor itself:
Requires:       luna-surfacemanager-base%{?_isa}
# LunaNext.*, LuneOS.* and QtQuick.Controls.LuneOS:
Requires:       luneos-components%{?_isa}
# WebOSServices:
Requires:       qml-webos-bridge%{?_isa}
# Connman:
Requires:       libconnman-qt6-declarative%{?_isa}
# Nemo.DBus:
Requires:       nemo-qml-plugin-dbus-qt6%{?_isa}
# QtMultimedia:
Requires:       qt6-qtmultimedia%{?_isa}
# QtQuick, QtQuick.Controls, .Effects, .Layouts, .Shapes, .Window, QtQml:
Requires:       qt6-qtdeclarative%{?_isa}
# The boot manager the shell waits for on the bus before it leaves startup:
Requires:       luna-appmanager%{?_isa}

%description
The card shell of LuneOS: the status bar, launcher, dock, cards, gestures,
notifications, lock screen and system menus of the webOS user interface,
written in QML for Luna Surface Manager.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}
# The power menu and the shutdown screen call
# luna://com.webos.service.sleep/shutdown/..., a name nothing in LuneOS
# registers (packages#92). sleepd has these methods on com.palm.sleep, so
# power off and reboot go there. Fail if upstream moves the calls, so this
# doesn't go stale unseen.
calls="$(grep -rl 'luna://com.webos.service.sleep/shutdown/' qml)"
test -n "${calls}"
sed -i 's|luna://com.webos.service.sleep/shutdown/|luna://com.palm.sleep/shutdown/|' ${calls}
! grep -rn 'com.webos.service.sleep' qml

%build
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
    -DLUNA_NEXT_SHELL_DIR:PATH=%{shelldir}
%cmake_build

%install
%cmake_install
rm %{buildroot}%{shelldir}/qml/images/background.jpg
rm %{buildroot}%{shelldir}/qml/images/LICENSE-CC-BY-SA-NC.txt

for d in kinds permissions; do
    install -d %{buildroot}%{_sysconfdir}/palm/db/$d
    install -pm0644 configuration/db/$d/* %{buildroot}%{_sysconfdir}/palm/db/$d/
done

%files
%license COPYING
%doc README.md
%dir %{shelldir}
%{shelldir}/manifest.json
%{shelldir}/qmldir
%{shelldir}/qml/
%dir %{_sysconfdir}/palm
%dir %{_sysconfdir}/palm/db
%dir %{_sysconfdir}/palm/db/kinds
%dir %{_sysconfdir}/palm/db/permissions
%config(noreplace) %{_sysconfdir}/palm/db/kinds/org.webosports.lunalauncher*
%config(noreplace) %{_sysconfdir}/palm/db/permissions/org.webosports.lunalauncher*

%changelog
* Fri Dec 25 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0.6^20261202git933a437-3
- Call sleepd's shutdown methods on com.palm.sleep, the name it registers

* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0.6^20261202git933a437-2
- Require luna-appmanager, the boot manager the shell waits for

* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0.6^20261202git933a437-1
- Package luna-next-cardshell from webOS-ports
