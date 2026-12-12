# Shared webOS QML modules, for the LuneOS card shell (Caspian,
# factory#101): WebOS.Global, WebOS.DeveloperTools, PmLog, PmTrace,
# PerformanceLog, AudioService, FpsCounter and TextFile.
# luna-surfacemanager-base imports the first five; qml-webos-bridge and
# qml-webos-framework import PmLog and WebOS.Global.
#
# Source: LG's webosose/qml-webos-components at submissions/59, the tag
# meta-webos-ports (branch wrynose) builds
# (meta-luneos/recipes-webos-ose/qml-webos-components, WEBOS_VERSION
# 1.0.0-59). webOS-ports has no fork of it. The recipe pins the tag object
# (bf114a6); this pins the commit it points to.
#
# Built with qmake, as the recipe builds it, without LTTng. The paths that
# WebOS.Global compiles in and returns to QML (WebOS.qmlDir,
# WebOS.localizationDir, WebOS.applicationDir) are the recipe's, mapped to
# Fedora: luna-surfacemanager reads its settings.json through WebOS.qmlDir.
#
# Private Qt API: WebOS.DeveloperTools uses QUnifiedTimer from QtCore's
# private headers, so it only works with the Qt it was built against. The
# Requires below pin qt6-qtbase to the version at build time; a Qt update
# needs a rebuild.
#
# Patches:
#   0001 is meta-webos-ports' patch for WebOS.DeveloperTools, unchanged.
#        Qt 6.12 has setSpeedModifier() and no setSlowModeEnabled(), which
#        the submissions/59 code calls. Upstream-Status: Pending; it should
#        go to webosose.
#
# webos/mousearea installs WebOS.MouseArea from a qml/ directory that the
# repository does not have, so it installs nothing. WebOSMouseArea comes
# with WebOS.Global instead.

%global commit 5c450331412a99b77c0314bd54adbd4d2eaf8fc6
%global sha256 3a9a685fc53f108717d75086e9290f1f450dee1868498fcfcb2715cd98e2821a
%global snapdate 20231030
%global shortcommit %(c=%{commit}; echo ${c:0:7})

# QML plugins are not libraries for others to link.
%global __provides_exclude_from ^%{_qt6_qmldir}/.*\\.so$

# Fedora's Qt is built with force_debug_info, so qmake's release builds take
# the *_RELEASE_WITH_DEBUGINFO flags ("-O2 -g"), which %%qmake_qt6 doesn't
# set. Pass Fedora's build flags (hardening, PIE) through them.
%global qmake_fedora_flags QMAKE_CFLAGS_RELEASE_WITH_DEBUGINFO="${CFLAGS}" QMAKE_CXXFLAGS_RELEASE_WITH_DEBUGINFO="${CXXFLAGS}" QMAKE_LFLAGS_RELEASE_WITH_DEBUGINFO="${LDFLAGS}"

Name:           qml-webos-components
Version:        1.0.0^%{snapdate}git%{shortcommit}
Release:        2%{?dist}
Summary:        Shared QML modules for webOS
License:        Apache-2.0
URL:            https://github.com/webosose/qml-webos-components
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Patch:          0001-developertools-use-setSpeedModifier-for-Qt-6.12.patch

BuildRequires:  gcc-c++
BuildRequires:  make
# qweboskeyextension.h, for WebOS.Global.
BuildRequires:  qt-features-webos-devel
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtbase-private-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(luna-service2)
BuildRequires:  pkgconfig(PmLogLib)

%{?_qt6:Requires: %{_qt6}%{?_isa} = %{_qt6_version}}

%description
Shared QML modules for webOS: WebOS.Global (system paths, locale and
WebOSMouseArea), WebOS.DeveloperTools (debug console, resource and frame
rate views), PmLog, PmTrace and PerformanceLog (logging through PmLogLib),
AudioService (the webOS audio service), FpsCounter and TextFile.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
mkdir build
pushd build
%qmake_qt6 \
    %{qmake_fedora_flags} \
    WEBOS_INSTALL_QML=%{_qt6_qmldir} \
    WEBOS_INSTALL_WEBOS_APPLICATIONSDIR=/usr/palm/applications \
    WEBOS_QT_LOCALIZATION_QM_BASEDIR=%{_datadir}/qml/locales \
    ..
%make_build
popd

%install
%make_install -C build INSTALL_ROOT=%{buildroot}
# See the header: nothing to install for WebOS.MouseArea.
test ! -e %{buildroot}%{_qt6_qmldir}/WebOS/MouseArea ||
    rmdir %{buildroot}%{_qt6_qmldir}/WebOS/MouseArea

# Nothing may land outside /usr.
test "$(ls %{buildroot})" = usr

%files
%license LICENSE
%doc README.md
%{_qt6_qmldir}/AudioService/
%{_qt6_qmldir}/FpsCounter/
%{_qt6_qmldir}/PerformanceLog/
%{_qt6_qmldir}/PmLog/
%{_qt6_qmldir}/PmTrace/
%{_qt6_qmldir}/TextFile/
%dir %{_qt6_qmldir}/WebOS
%{_qt6_qmldir}/WebOS/DeveloperTools/
%{_qt6_qmldir}/WebOS/Global/

%changelog
* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.0^20231030git5c45033-2
- Rebuild for Fedora's Qt 6.12.1

* Tue Dec 08 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.0^20231030git5c45033-1
- Package qml-webos-components 1.0.0 (submissions/59) with the
  meta-webos-ports setSpeedModifier patch
