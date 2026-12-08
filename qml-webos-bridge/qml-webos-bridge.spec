# The WebOSServices QML module, for the LuneOS card shell (Caspian,
# factory#101): QML types that call webOS system bus (luna-service2)
# services, and the models built on them (launch points, running apps,
# alerts, toasts, pincode prompts). luna-surfacemanager-base and the card
# shell import it.
#
# Source: LG's webosose/qml-webos-bridge at submissions/136, the tag
# meta-webos-ports (branch wrynose) builds
# (meta-luneos/recipes-webos-ose/qml-webos-bridge, WEBOS_VERSION
# 1.0.0-136). webOS-ports has no fork of it. The recipe pins the tag object
# (0b6c27b); this pins the commit it points to. The recipe carries no
# patches, and neither does this spec.
#
# Built with qmake, as the recipe builds it. The top-level .qmake.conf loads
# qt_build_config, which Fedora's Qt 6 no longer ships, so this needs
# qt-features-webos-qmake-modules though the recipe does not list it.
#
# No Qt private API, so no exact Qt pins.
#
# Left out: the recipe's /usr/lib/qt5 -> . symlink. It is there for QML that
# names /usr/lib/qt5/qml paths, and nothing in this package,
# luna-surfacemanager or the card shell does.

%global commit 1c4f5f1ef28d0f682747d75157f6323d51ed2b47
%global sha256 12713558f853c30043bb35b80b9f2295be84a78843e2feb3da3a2d346fe4d105
%global snapdate 20241008
%global shortcommit %(c=%{commit}; echo ${c:0:7})

# QML plugins are not libraries for others to link.
%global __provides_exclude_from ^%{_qt6_qmldir}/.*\\.so$

# Fedora's Qt is built with force_debug_info, so qmake's release builds take
# the *_RELEASE_WITH_DEBUGINFO flags ("-O2 -g"), which %%qmake_qt6 doesn't
# set. Pass Fedora's build flags (hardening, PIE) through them.
%global qmake_fedora_flags QMAKE_CFLAGS_RELEASE_WITH_DEBUGINFO="${CFLAGS}" QMAKE_CXXFLAGS_RELEASE_WITH_DEBUGINFO="${CXXFLAGS}" QMAKE_LFLAGS_RELEASE_WITH_DEBUGINFO="${LDFLAGS}"

Name:           qml-webos-bridge
Version:        1.0.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        QML bindings for webOS system bus services
License:        Apache-2.0
URL:            https://github.com/webosose/qml-webos-bridge
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  qt-features-webos-qmake-modules
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(luna-service2)

# LaunchPointsModel.qml imports PmLog. The recipe has the same run-time
# dependency.
Requires:       qml-webos-components%{?_isa}

%description
The WebOSServices QML module: Service and LunaServiceManager types for
calling webOS system bus (luna-service2) services from QML, typed wrappers
for the application manager, system, notification and settings services,
and list models built on them.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
export QMAKEPATH=%{_datadir}/qt-features-webos/qmake-modules
mkdir build
pushd build
%qmake_qt6 \
    %{qmake_fedora_flags} \
    WEBOS_INSTALL_QML=%{_qt6_qmldir} \
    ..
%make_build
popd

%install
%make_install -C build INSTALL_ROOT=%{buildroot}

# Nothing may land outside /usr.
test "$(ls %{buildroot})" = usr

%files
%license LICENSE
%doc README.md
%{_qt6_qmldir}/WebOSServices/

%changelog
* Tue Dec 08 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.0^20241008git1c4f5f1-1
- Package qml-webos-bridge 1.0.0 (submissions/136)
