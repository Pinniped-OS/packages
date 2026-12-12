# The webOS QML application framework, for the LuneOS card shell (Caspian,
# factory#101): the Eos QML modules (Eos.Window, Eos.Controls, Eos.Items,
# Eos.Style, Eos.SurfaceGroup, Eos.VirtualKeyboardOverlay) and the QML app
# runtime (qml-runner, boosterd, invoker) with its system bus files.
# luna-surfacemanager-base and the card shell import Eos.Window,
# Eos.Controls and Eos.Items.
#
# Source: webOS-ports' fork at the commit meta-webos-ports (branch wrynose)
# builds (meta-luneos/recipes-webos-ose/qml-webos-framework, PV
# 1.0.0-172). The fork has no tags, so this pins the commit. The recipe
# carries no patches, and neither does this spec.
#
# Built with qmake as the recipe builds it, with these differences:
#   - Only src and tools. The recipe also builds tests and examples into
#     -tests and -examples packages; nothing on the card shell's path uses
#     them. qmake's -after drops them, and the qdoc docs target that the
#     top-level project makes every build depend on.
#   - MACHINE is set for qmake. Yocto always exports it, and without it the
#     framework builds windows without an alpha channel
#     (NO_WINDOW_TRANSPARENCY), unlike LuneOS.
#   - The shaders: Eos.Items and Eos.Controls compile them with qsb at qmake
#     time and drop qsb's errors, so a missing qsb would install plain GLSL
#     that fails only at run time. %%build puts Qt's qsb on PATH, and
#     %%install checks that qsb can read every installed shader.
#
# Private Qt API: the Eos plugins and qml-runner use QtCore, QtGui, QtQuick
# and QtQml private headers, so they only work with the Qt they were built
# against. The Requires below pin qt6-qtbase, qt6-qtbase-gui and
# qt6-qtdeclarative to the versions at build time; a Qt update needs a
# rebuild.
#
# The recipe also has qt5compat-qmlplugins in its run-time list; no QML that
# this package installs imports Qt5Compat, so it is left out.

%global commit 0a8e10135db25281bb74404bddc50240fa393b8c
%global sha256 7b0cbd5f798e5e800edb23561ce10ed5f3de0f02fbaefd91f09d520680b885e6
%global snapdate 20261109
%global shortcommit %(c=%{commit}; echo ${c:0:7})

# qt6-qtdeclarative's version at build time, for the pin below. Empty when
# it is not installed, as when the source RPM is made.
%global qtdeclarative_version %(rpm -q --qf '%%{version}' qt6-qtdeclarative-devel >/dev/null 2>&1 && rpm -q --qf '%%{version}' qt6-qtdeclarative-devel)

# QML plugins are not libraries for others to link.
%global __provides_exclude_from ^%{_qt6_qmldir}/.*\\.so$

# Fedora's Qt is built with force_debug_info, so qmake's release builds take
# the *_RELEASE_WITH_DEBUGINFO flags ("-O2 -g"), which %%qmake_qt6 doesn't
# set. Pass Fedora's build flags (hardening, PIE) through them.
%global qmake_fedora_flags QMAKE_CFLAGS_RELEASE_WITH_DEBUGINFO="${CFLAGS}" QMAKE_CXXFLAGS_RELEASE_WITH_DEBUGINFO="${CXXFLAGS}" QMAKE_LFLAGS_RELEASE_WITH_DEBUGINFO="${LDFLAGS}"

%global sysbusdir %{_datadir}/luna-service2

Name:           qml-webos-framework
Version:        1.0.0^%{snapdate}git%{shortcommit}
Release:        2%{?dist}
Summary:        QML widgets and app runtime for webOS
License:        Apache-2.0
URL:            https://github.com/webOS-ports/qml-webos-framework
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  gcc-c++
BuildRequires:  luna-service2-rpm-macros
BuildRequires:  make
BuildRequires:  qt-features-webos-devel
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtbase-private-devel
BuildRequires:  qt6-qtdeclarative-devel
# qsb, for the shaders.
BuildRequires:  qt6-qtshadertools-devel
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(luna-service2)
BuildRequires:  pkgconfig(PmLogLib)
BuildRequires:  pkgconfig(webos-platform-interface)

%{?_qt6:Requires: %{_qt6}%{?_isa} = %{_qt6_version}}
%{?_qt6:Requires: qt6-qtbase-gui%{?_isa} = %{_qt6_version}}
%if "%{qtdeclarative_version}" != ""
Requires:       qt6-qtdeclarative%{?_isa} = %{qtdeclarative_version}
%endif
# Eos.Style imports WebOS.Global.
Requires:       qml-webos-components%{?_isa}

%description
The webOS QML application framework: the Eos QML modules (Eos.Window for
webOS application windows, Eos.Controls, Eos.Items, Eos.Style,
Eos.SurfaceGroup and Eos.VirtualKeyboardOverlay), and the runtime that
starts QML applications: qml-runner, the boosterd launch service and its
invoker client, with their webOS system bus files.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
export PATH=%{_qt6_bindir}:${PATH}
export MACHINE=%{_target_cpu}
mkdir build
pushd build
%qmake_qt6 \
    %{qmake_fedora_flags} \
    CONFIG-=create_cmake \
    WEBOS_INSTALL_BINS=%{_bindir} \
    WEBOS_INSTALL_QML=%{_qt6_qmldir} \
    WEBOS_INSTALL_DATADIR=%{_datadir} \
    WEBOS_INSTALL_SYSCONFDIR=%{_sysconfdir} \
    WEBOS_INSTALL_SYSBUS_DATADIR=%{sysbusdir} \
    WEBOS_INSTALL_SYSBUS_SERVICEDIR=%{sysbusdir}/services.d \
    WEBOS_INSTALL_SYSBUS_ROLESDIR=%{sysbusdir}/roles.d \
    WEBOS_INSTALL_SYSBUS_APIDIR=%{sysbusdir}/api-permissions.d \
    WEBOS_INSTALL_SYSBUS_PERMDIR=%{sysbusdir}/client-permissions.d \
    WEBOS_INSTALL_SYSBUS_GROUPDIR=%{sysbusdir}/groups.d \
    .. \
    -after "SUBDIRS -= tests examples" "PRE_TARGETDEPS -= docs"
%make_build
popd

%install
%make_install -C build INSTALL_ROOT=%{buildroot}
%luna_service2_manifest

# Every installed shader must be qsb output, not the GLSL source. qsb -d
# prints the shader's stage for a .qsb file; for anything else it prints an
# error, but still exits 0.
shaders=$(find %{buildroot}%{_qt6_qmldir}/Eos -name '*.frag' -o -name '*.vert')
test -n "${shaders}"
for s in ${shaders}; do
    case "$(%{_qt6_bindir}/qsb -d "${s}" 2>&1)" in
        *Stage:*) ;;
        *) echo "not compiled: ${s}" >&2; exit 1 ;;
    esac
done

# Nothing may land outside /usr.
test "$(ls %{buildroot})" = usr

%files
%license LICENSE
%doc README.md
%{_bindir}/boosterd
%{_bindir}/invoker
%{_bindir}/qml-runner
%{_bindir}/qml-runner-dev
%dir %{_qt6_qmldir}/Eos
%{_qt6_qmldir}/Eos/Controls/
%{_qt6_qmldir}/Eos/Items/
%{_qt6_qmldir}/Eos/Style/
%{_qt6_qmldir}/Eos/SurfaceGroup/
%{_qt6_qmldir}/Eos/VirtualKeyboardOverlay/
%{_qt6_qmldir}/Eos/Window/
%{sysbusdir}/api-permissions.d/com.webos.booster.api.json
%{sysbusdir}/client-permissions.d/com.webos.app.qmlrunner.perm.json
%{sysbusdir}/client-permissions.d/com.webos.booster.perm.json
%{sysbusdir}/groups.d/com.webos.booster.groups.json
%{sysbusdir}/manifests.d/%{name}.manifest.json
%{sysbusdir}/roles.d/com.webos.app.qmlrunner.role.json
%{sysbusdir}/roles.d/com.webos.booster.role.json
%{sysbusdir}/services.d/com.webos.booster.service

%changelog
* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.0^20261109git0a8e101-2
- Rebuild for Fedora's Qt 6.12.1

* Tue Dec 08 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.0^20261109git0a8e101-1
- Package qml-webos-framework from the webOS-ports fork, built against
  Fedora's Qt 6.11
