# aura-browser, the Plasma Bigscreen web browser: a Qt WebEngine browser
# that is driven with a remote control.
#
# Fedora 45 has no package for it (checked in Fedora's repositories,
# src.fedoraproject.org and Bodhi). The tarball is KDE's 26.11.0 release. It
# is published under download.kde.org/unstable, not /stable, and has a
# detached .sig that this spec does not check; the SHA-256 sum below does the
# integrity check. Its interface needs the org.kde.bigscreen.ui QML module,
# which plasma-bigscreen installs.
#
# Bundled code, built into the binary (app/third-party):
#   - Brave's ad-block client, bloom-filter-cpp and hashset-cpp, from
#     Brian R. Bondy's 2015 code (MPL-2.0). They are not packaged in Fedora.
#   - An EasyList snapshot from May 2022 (easylist.txt), which the ad blocker
#     compiles in as a resource. EasyList is dual licensed under GPL-3.0-or-later
#     and CC-BY-SA-3.0. Upstream's .reuse/dep5 doesn't list it. It's several
#     years old, so the block list is stale; it is not updated at run time.
#
# Not tested on a device.

%global sha256 0f5007e4e665874020c3042a2c7a914898516e91a385be20144f437ea7ef77be

Name:           aura-browser
Version:        26.11.0
Release:        1%{?dist}
Summary:        Web browser for Plasma Bigscreen
# Source files: MPL-2.0 (the bundled ad blocker), GPL-2.0-or-later,
# LGPL-2.0-or-later and CC0-1.0. EasyList is GPL-3.0-or-later OR CC-BY-SA-3.0;
# GPL-3.0-or-later is taken here, which GPL-2.0-or-later code can join. The
# build files are BSD-2-Clause and are not installed.
License:        GPL-2.0-or-later AND LGPL-2.0-or-later AND MPL-2.0 AND CC0-1.0 AND (GPL-3.0-or-later OR CC-BY-SA-3.0)
URL:            https://invent.kde.org/plasma-bigscreen/aura-browser
Source0:        https://download.kde.org/unstable/%{name}/%{version}/%{name}-%{version}.tar.xz

BuildRequires:  cmake
BuildRequires:  extra-cmake-modules
BuildRequires:  gcc-c++
BuildRequires:  kf6-rpm-macros
BuildRequires:  cmake(KF6Config)
BuildRequires:  cmake(KF6CoreAddons)
BuildRequires:  cmake(KF6Crash)
BuildRequires:  cmake(KF6DBusAddons)
BuildRequires:  cmake(KF6I18n)
BuildRequires:  cmake(KF6Kirigami)
BuildRequires:  cmake(Qt6Core)
BuildRequires:  cmake(Qt6Gui)
BuildRequires:  cmake(Qt6Qml)
BuildRequires:  cmake(Qt6Quick)
BuildRequires:  cmake(Qt6QuickControls2)
BuildRequires:  cmake(Qt6WebChannelQuick)
BuildRequires:  cmake(Qt6WebEngineQuick)
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
# The org.kde.bigscreen.ui QML module, which the interface imports.
BuildRequires:  plasma-bigscreen
Requires:       plasma-bigscreen
Requires:       hicolor-icon-theme
Requires:       kf6-kirigami

# The bundled ad blocker.
Provides:       bundled(ad-block) = 0
Provides:       bundled(bloom-filter-cpp) = 0
Provides:       bundled(hashset-cpp) = 0

%description
Aura Browser is the web browser of Plasma Bigscreen. It is a full-screen
Qt WebEngine browser made to be used from a couch: a remote control or game
controller moves a pointer and picks links, and the interface shows large
site tiles and a built-in ad blocker.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup

%build
%cmake_kf6
%cmake_build

%install
%cmake_install
%find_lang %{name} --all-name

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/org.kde.aura-browser.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/org.kde.aura-browser.metainfo.xml

%files -f %{name}.lang
%license LICENSES/*.txt app/third-party/LICENSE
%doc README.md
%{_bindir}/aura-browser
%{_datadir}/applications/org.kde.aura-browser.desktop
%{_metainfodir}/org.kde.aura-browser.metainfo.xml
%{_datadir}/icons/hicolor/scalable/apps/org.kde.aura-browser.svg

%changelog
* Sun Dec 13 2026 Pinniped OS <noreply@pinniped-os.invalid> - 26.11.0-1
- Package aura-browser 26.11.0
