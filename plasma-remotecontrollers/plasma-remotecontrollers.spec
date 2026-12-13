# plasma-remotecontrollers, the Plasma Bigscreen daemon that turns TV remotes
# (HDMI-CEC, evdev) and game controllers (evdev, SDL3) into keyboard and
# pointer input, with its settings module.
#
# Fedora 45 has no package for it (checked in Fedora's repositories,
# src.fedoraproject.org and Bodhi). KDE has not released it since 5.27.12,
# the last Qt 5 version, and its download server has no tarball for it. This
# builds the head of the master branch, which is Qt 6 and KF 6 and says
# 6.4.50, pinned to a commit and checked against a SHA-256 sum. GitLab makes
# the archive on request, so its checksum is not stable if GitLab changes how
# it makes archives; re-fetch and recheck the sum when moving to a new commit.
# Move to a release tarball once KDE publishes one.
#
# Built with: libcec (CEC remotes), SDL3 (game controllers) and libevdev
# (evdev controllers). Wiimote support is off: Fedora has no libxwiimote, and
# upstream does not recommend it.
#
# Added here:
#   - A patch (0001) that links the settings module against Qt6::Qml. Upstream
#     finds and links it nowhere, and the module fails to compile without it.
#   - The udev rule moves from /usr/lib64/udev/rules.d, where upstream installs
#     it (KDE_INSTALL_LIBDIR), to %%{_udevrulesdir}, the only place udev reads.
#
# Not tested on a device.

%global commit 1e9014d7222dd20df146493ae58a582e0e188ab6
%global sha256 efaf5213b3260e1ce5a5c226e35839b0d39ceff854597e984bd5fc5fe4113cf6
%global snapdate 20260727
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           plasma-remotecontrollers
Version:        6.4.50^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Remote controls and game controllers as input for Plasma Bigscreen
# Source files are GPL-2.0-only OR GPL-3.0-only OR LicenseRef-KDE-Accepted-GPL
# (most), GPL-2.0-or-later, LGPL-2.0-or-later, CC0-1.0 and
# LGPL-2.1-only OR LGPL-3.0-only OR LicenseRef-KDE-Accepted-LGPL. The build
# files and plasma-remotecontrollersrc are BSD-2-Clause. The KDE LicenseRefs
# let the KDE e.V. move the code to later GPL and LGPL versions it approves.
License:        (GPL-2.0-only OR GPL-3.0-only OR LicenseRef-KDE-Accepted-GPL) AND GPL-2.0-or-later AND LGPL-2.0-or-later AND (LGPL-2.1-only OR LGPL-3.0-only OR LicenseRef-KDE-Accepted-LGPL) AND BSD-2-Clause AND CC0-1.0
URL:            https://invent.kde.org/plasma-bigscreen/plasma-remotecontrollers
Source0:        %{url}/-/archive/%{commit}/%{name}-%{commit}.tar.gz
Patch:          0001-link-the-settings-module-against-Qt6-Qml.patch

BuildRequires:  cmake
BuildRequires:  extra-cmake-modules
BuildRequires:  kf6-rpm-macros
BuildRequires:  gcc-c++
BuildRequires:  cmake(KF6Config)
BuildRequires:  cmake(KF6CoreAddons)
BuildRequires:  cmake(KF6DBusAddons)
BuildRequires:  cmake(KF6Declarative)
BuildRequires:  cmake(KF6I18n)
BuildRequires:  cmake(KF6ItemModels)
BuildRequires:  cmake(KF6KCMUtils)
BuildRequires:  cmake(KF6Notifications)
BuildRequires:  cmake(KF6Package)
BuildRequires:  cmake(KF6Solid)
BuildRequires:  cmake(KF6StatusNotifierItem)
BuildRequires:  cmake(KF6WindowSystem)
BuildRequires:  cmake(LibTaskManager)
BuildRequires:  cmake(PlasmaWaylandProtocols)
BuildRequires:  cmake(Qt6Core)
BuildRequires:  cmake(Qt6DBus)
BuildRequires:  cmake(Qt6Gui)
BuildRequires:  cmake(Qt6Qml)
BuildRequires:  cmake(Qt6WaylandClient)
BuildRequires:  cmake(ScreenSaverDBusInterface)
BuildRequires:  cmake(SDL3)
BuildRequires:  pkgconfig(libcec) >= 6
BuildRequires:  pkgconfig(libevdev)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
BuildRequires:  systemd-rpm-macros

%description
plasma-remotecontrollers runs in the Plasma Bigscreen session and turns the
events of TV remotes (through HDMI-CEC), game controllers and other evdev
devices into the keyboard and pointer events the interface is driven with.
It has a settings module for the key mapping of each device.

It needs write access to /dev/uinput. The package's udev rule gives the
input group that access.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
%cmake_kf6
%cmake_build

%install
%cmake_install
# Upstream installs the udev rule under KDE_INSTALL_LIBDIR (lib64), which
# udev doesn't read.
install -d %{buildroot}%{_udevrulesdir}
mv %{buildroot}%{_libdir}/udev/rules.d/40-uinput.rules %{buildroot}%{_udevrulesdir}/
rmdir %{buildroot}%{_libdir}/udev/rules.d %{buildroot}%{_libdir}/udev
%find_lang %{name} --all-name

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/org.kde.plasma-remotecontrollers.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/org.kde.plasma.remotecontrollers.metainfo.xml

%files -f %{name}.lang
%license LICENSES/*.txt
%doc README.md
%config(noreplace) %{_sysconfdir}/xdg/autostart/org.kde.plasma-remotecontrollers.desktop
%config(noreplace) %{_sysconfdir}/xdg/plasma-remotecontrollersrc
%{_bindir}/plasma-remotecontrollers
%{_udevrulesdir}/40-uinput.rules
%{_qt6_plugindir}/plasma/kcms/systemsettings/kcm_mediacenter_remotecontrollers.so
%{_qt6_qmldir}/org/kde/plasma/remotecontrollers/
%{_datadir}/applications/kcm_mediacenter_remotecontrollers.desktop
%{_datadir}/applications/org.kde.plasma-remotecontrollers.desktop
%{_datadir}/dbus-1/interfaces/org.kde.plasma.remotecontrollers.*.xml
%{_datadir}/knotifications6/plasma-remotecontrollers.notifyrc
%{_datadir}/metainfo/org.kde.plasma.remotecontrollers.metainfo.xml
%{_datadir}/qlogging-categories6/plasma-remotecontrollers.categories

%changelog
* Sun Dec 13 2026 Pinniped OS <noreply@pinniped-os.invalid> - 6.4.50^20260727git1e9014d-1
- Package plasma-remotecontrollers from the head of master (6.4.50)
