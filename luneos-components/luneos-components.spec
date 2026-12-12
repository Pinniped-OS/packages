# luneos-components, the QML modules of the LuneOS card shell and its apps
# (LunaNext.*, LuneOS.* and the QtQuick.Controls.LuneOS style), for
# Caspian (factory#101).
#
# Source: webOS-ports/luneos-components at the commit meta-webos-ports
# (branch wrynose) builds (meta-luneos/recipes-luneos/luneos-components,
# PV 0.5). The repository has no tags, so this pins the commit.
#
# Built as meta-webos-ports builds it (qt6-qmake), but only the modules
# directory: the gallery example installs into /usr/palm/applications, and
# test/ holds QML mocks for desktop runs. The recipe also lists
# LunaWebEngineViewStyle, which is not in the tree at this commit.
#
# LuneOS.Camera hands QML a GStreamer source through Qt Multimedia's
# QGstreamerVideoSource SPI header, which Fedora's Qt Multimedia does not
# ship (LuneOS builds it with -DFEATURE_gstreamer_qt_api=ON). Upstream's
# __has_include check then builds the camera factory as a stub that reports
# itself unavailable; barcode scanning (zbar) and the rest still work. The
# droidcamsrc element it wants comes from gst-droid, which is Halium-only.
#
# Private Qt API: LuneOS.Components and LunaNext.Shell use QtCore, QtQml and
# QtQuick private headers, and LuneOS.Camera Qt Multimedia's. As for
# luna-surfacemanager, the Requires below pin the Qt packages to the
# versions at build time; a Qt update needs a rebuild.
#
# Licence, from the file headers (COPYING is the GPL-3.0 text):
#   - GPL-3.0-only and GPL-3.0-or-later: most of the QML and C++.
#   - LGPL-2.1-only: the notification classes taken from Nemo's lipstick
#     (LunaNext/Shell/notifications).
#   - LGPL-3.0-only: quickutils, inversemouseareatype and fontutils
#     (Canonical).
#   - LGPL-3.0-or-later: the LuneOS.Components dialogs (Nokia).
#   - LGPL-3.0-only OR GPL-2.0-or-later: the QtQuick.Controls.LuneOS files
#     that started as Qt Quick Controls 2 (The Qt Company).
#   - Apache-2.0: reticleitem and the LuneOS.Passcode pin pad (Palm).
# LuneOS.Telephony's LICENSE is for libphonenumber.js, which the tree does
# not include.

%global commit 643c280bb0c7bc231303c3ff05f41717d137358a
%global sha256 7f82b6b853f0eb4503a163072673df59bbcce8d11c7a66ca28ee70d013ce1c19
%global snapdate 20261202
%global shortcommit %(c=%{commit}; echo ${c:0:7})

# Versions of the Qt packages at build time, for the pins below. Empty when
# they are not installed, as when the source RPM is made.
%global qtdeclarative_version %(rpm -q --qf '%%{version}' qt6-qtdeclarative-devel >/dev/null 2>&1 && rpm -q --qf '%%{version}' qt6-qtdeclarative-devel)
%global qtmultimedia_version %(rpm -q --qf '%%{version}' qt6-qtmultimedia-devel >/dev/null 2>&1 && rpm -q --qf '%%{version}' qt6-qtmultimedia-devel)

# Fedora's Qt is built with force_debug_info, so qmake's release builds take
# the *_RELEASE_WITH_DEBUGINFO flags ("-O2 -g"), which %%qmake_qt6 doesn't
# set. Pass Fedora's build flags (hardening, PIE) through them.
%global qmake_fedora_flags QMAKE_CFLAGS_RELEASE_WITH_DEBUGINFO="${CFLAGS}" QMAKE_CXXFLAGS_RELEASE_WITH_DEBUGINFO="${CXXFLAGS}" QMAKE_LFLAGS_RELEASE_WITH_DEBUGINFO="${LDFLAGS}"

Name:           luneos-components
Version:        0.5^%{snapdate}git%{shortcommit}
Release:        2%{?dist}
Summary:        QML components of the LuneOS card shell and apps
License:        GPL-3.0-only AND GPL-3.0-or-later AND LGPL-2.1-only AND LGPL-3.0-only AND LGPL-3.0-or-later AND (LGPL-3.0-only OR GPL-2.0-or-later) AND Apache-2.0
URL:            https://github.com/webOS-ports/luneos-components
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtbase-private-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  qt6-qtmultimedia-devel
BuildRequires:  qt6-qtsvg-devel
BuildRequires:  pkgconfig(gstreamer-1.0)
BuildRequires:  pkgconfig(gstreamer-photography-1.0)
BuildRequires:  pkgconfig(libqrencode)
BuildRequires:  pkgconfig(LunaSysMgrCommon)
BuildRequires:  pkgconfig(luna-service2)
BuildRequires:  pkgconfig(luna-service2++)
BuildRequires:  pkgconfig(webos-application)
BuildRequires:  pkgconfig(zbar)

%{?_qt6:Requires: %{_qt6}%{?_isa} = %{_qt6_version}}
%if "%{qtdeclarative_version}" != ""
Requires:       qt6-qtdeclarative%{?_isa} = %{qtdeclarative_version}
%endif
%if "%{qtmultimedia_version}" != ""
Requires:       qt6-qtmultimedia%{?_isa} = %{qtmultimedia_version}
%endif
# QML imports, which rpm does not see: QtSensors (LuneOS.System's
# orientation sensor). QtQuick.Effects and Qt.labs.folderlistmodel are in
# qt6-qtdeclarative, QtMultimedia in qt6-qtmultimedia. Eos.Window
# (qml-webos-framework), which the LuneOS.Forms AppWindow and the
# QtQuick.Controls.LuneOS ApplicationWindow import.
Requires:       qt6-qtsensors%{?_isa}
Requires:       qml-webos-framework%{?_isa}

%description
The QML modules that the LuneOS card shell and the LuneOS apps build on:
LunaNext.Common and LunaNext.Shell (settings, units, gestures, device keys,
notifications), LuneOS.Service (luna-service2 calls and db8 models),
LuneOS.Components, LuneOS.Forms, LuneOS.System, LuneOS.Camera,
LuneOS.Bluetooth, LuneOS.Passcode and LuneOS.Telephony, and the
QtQuick.Controls.LuneOS style.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
mkdir build
pushd build
%qmake_qt6 %{qmake_fedora_flags} CONFIG-=create_cmake ../modules/modules.pro
%make_build
popd

%install
%make_install -C build INSTALL_ROOT=%{buildroot}

%files
%license COPYING
%doc README.md
%{_qt6_qmldir}/LunaNext/
%{_qt6_qmldir}/LuneOS/
%{_qt6_qmldir}/QtQuick/Controls/LuneOS/

%changelog
* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0.5^20261202git643c280-2
- Rebuild for Fedora's Qt 6.12.1

* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0.5^20261202git643c280-1
- Package luneos-components from webOS-ports, built against Fedora's Qt 6.11
