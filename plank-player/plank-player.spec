# plank-player, the Plasma Bigscreen media player: plays local audio and
# video with Qt Multimedia, driven with a remote control.
#
# Fedora 45 has no package for it (checked in Fedora's repositories,
# src.fedoraproject.org and Bodhi). The tarball is KDE's 26.11.0 release. It
# is published under download.kde.org/unstable, not /stable, and has a
# detached .sig that this spec does not check; the SHA-256 sum below does the
# integrity check. Its interface needs the org.kde.bigscreen.ui QML module,
# which plasma-bigscreen installs.
#
# Which formats play depends on the media libraries an image installs.
# Fedora's qt6-qtmultimedia requires libavcodec-free and GStreamer; the free
# ffmpeg leaves out patented codecs such as H.264. An image that wants them
# adds its own codec packages. That is not decided here.
#
# Not tested on a device.

%global sha256 2cea69c6790546c1e4d19cf6a8320be28c780f5856993e78683fe1640eb49d66

Name:           plank-player
Version:        26.11.0
Release:        1%{?dist}
Summary:        Media player for Plasma Bigscreen
# Source files: GPL-2.0-or-later and CC0-1.0. The build files are
# BSD-2-Clause and are not installed.
License:        GPL-2.0-or-later AND CC0-1.0
URL:            https://invent.kde.org/plasma-bigscreen/plank-player
Source0:        https://download.kde.org/unstable/%{name}/%{version}/%{name}-%{version}.tar.xz

BuildRequires:  cmake
BuildRequires:  extra-cmake-modules
BuildRequires:  gcc-c++
BuildRequires:  kf6-rpm-macros
BuildRequires:  cmake(KF6Config)
BuildRequires:  cmake(KF6I18n)
BuildRequires:  cmake(KF6Kirigami)
BuildRequires:  cmake(KF6KIO)
BuildRequires:  cmake(Qt6Concurrent)
BuildRequires:  cmake(Qt6Core)
BuildRequires:  cmake(Qt6Gui)
BuildRequires:  cmake(Qt6Multimedia)
BuildRequires:  cmake(Qt6Qml)
BuildRequires:  cmake(Qt6Quick)
BuildRequires:  cmake(Qt6QuickControls2)
BuildRequires:  desktop-file-utils
BuildRequires:  libappstream-glib
# The org.kde.bigscreen.ui QML module, which the interface imports.
BuildRequires:  plasma-bigscreen
Requires:       hicolor-icon-theme
Requires:       kf6-kirigami
Requires:       plasma-bigscreen
Requires:       qt6-qtmultimedia

%description
Plank Player is the media player of Plasma Bigscreen. It browses folders of
audio and video files and plays them full screen, with playback options and
a history, and is made to be used from a couch with a remote control or game
controller.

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
desktop-file-validate %{buildroot}%{_datadir}/applications/org.kde.plank-player.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/org.kde.plank-player.metainfo.xml

%files -f %{name}.lang
%license LICENSES/*.txt
%doc README.md
%{_bindir}/plank-player
%{_datadir}/applications/org.kde.plank-player.desktop
%{_metainfodir}/org.kde.plank-player.metainfo.xml
%{_datadir}/icons/hicolor/scalable/apps/org.kde.plank-player.svg

%changelog
* Sun Dec 13 2026 Pinniped OS <noreply@pinniped-os.invalid> - 26.11.0-1
- Package plank-player 26.11.0
