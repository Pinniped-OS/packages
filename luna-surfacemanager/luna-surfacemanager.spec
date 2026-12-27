# Luna Surface Manager, the webOS Wayland compositor, for the LuneOS card
# shell (Caspian, factory#101). The card shell (luna-next-cardshell) is QML
# that runs inside it.
#
# Source: webOS-ports' fork at the commit meta-webos-ports (branch wrynose)
# builds (meta-luneos/recipes-webos-ose/luna-surfacemanager, PV 2.0.0-424).
# The fork has no tags, so this pins the commit.
#
# Built as meta-webos-ports builds it: qmake, CONFIG+=compositor_base and
# cursor_theme, no multi-input, no LTTng, no tests. The qmake build makes Qt
# modules (load(qt_module)), which needs qt-features-webos-qmake-modules.
# It logs through PmLogLib, so it needs pmloglib.
#
# Subpackages follow LuneOS: the WebOSCoreCompositor libraries here, the
# compositor binary, its QML, keymap, cursors and bus files in -base,
# headers in -devel. The systemd units and the environment file are in
# luna-surfacemanager-conf.
#
# Private Qt API: WebOSCoreCompositor subclasses QtWaylandCompositor and
# QtQuick internals, so it only works with the Qt it was built against. The
# Requires below pin qt6-qtbase, qt6-qtdeclarative and qt6-qtwayland to the
# versions at build time; a Qt update needs a rebuild.
#
# Patches:
#   0001 finds webos-wayland-extensions' XML in /usr/share/wayland-webos,
#        not Fedora's /usr/share/qt6/wayland-webos. Could go upstream.
#
# -base requires the packages of the QML modules its QML imports, which rpm
# does not see: qml-webos-bridge (WebOSServices), qml-webos-components
# (WebOS.Global, WebOS.DeveloperTools, PmLog, PmTrace, PerformanceLog) and
# qml-webos-framework (Eos.Window, Eos.Controls, Eos.Items).
#
# Not packaged here, needed at run time by -base and in neither Fedora nor
# this repository yet: PmLogCtl, which surface-manager.sh calls but survives
# without.

%global commit 57fc6e407b0c61a47f0ffdfef7698af1d15d0117
%global sha256 8d5d140e53db6ee07dbe558238b01aa1b89205515ea78fd78d25398a1bb4785d
%global snapdate 20261124
%global shortcommit %(c=%{commit}; echo ${c:0:7})

# Versions of the Qt packages at build time, for the pins below. Empty when
# they are not installed, as when the source RPM is made.
%global qtdeclarative_version %(rpm -q --qf '%%{version}' qt6-qtdeclarative-devel >/dev/null 2>&1 && rpm -q --qf '%%{version}' qt6-qtdeclarative-devel)
%global qtwayland_version %(rpm -q --qf '%%{version}' qt6-qtwayland-devel >/dev/null 2>&1 && rpm -q --qf '%%{version}' qt6-qtwayland-devel)

# Fedora's Qt is built with force_debug_info, so qmake's release builds take
# the *_RELEASE_WITH_DEBUGINFO flags ("-O2 -g"), which %%qmake_qt6 doesn't
# set. Pass Fedora's build flags (hardening, PIE) through them.
%global qmake_fedora_flags QMAKE_CFLAGS_RELEASE_WITH_DEBUGINFO="${CFLAGS}" QMAKE_CXXFLAGS_RELEASE_WITH_DEBUGINFO="${CXXFLAGS}" QMAKE_LFLAGS_RELEASE_WITH_DEBUGINFO="${LDFLAGS}"

Name:           luna-surfacemanager
Version:        2.0.0^%{snapdate}git%{shortcommit}
Release:        5%{?dist}
Summary:        The core of the Luna Surface Manager, the webOS compositor
License:        Apache-2.0
URL:            https://github.com/webOS-ports/luna-surfacemanager
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Patch:          0001-weboscompositor-find-the-webOS-protocol-XML-under-the-prefix.patch
# An opaque output for displays that refuse ARGB8888 on their primary plane.
# Found on virtio-gpu, where the screen stayed blank (factory#101).
Patch:          0002-base-let-WEBOS_COMPOSITOR_ALPHA_BUFFER-0-give-an-opaque-output.patch
# Nested in another compositor (Caspian under droidc, in Selkie), follow the
# size the host gives the window.
Patch:          0003-weboscompositor-follow-the-host-compositor-s-window-size.patch

BuildRequires:  gcc-c++
BuildRequires:  luna-service2-rpm-macros
BuildRequires:  make
BuildRequires:  qt-features-webos-devel
BuildRequires:  qt-features-webos-qmake-modules
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtbase-private-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  qt6-qtwayland-devel
BuildRequires:  qtwayland-webos-devel
BuildRequires:  pkgconfig(PmLogLib)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(wayland-server)
BuildRequires:  pkgconfig(wayland-webos-server)
BuildRequires:  pkgconfig(xkbcommon)

%{?_qt6:Requires: %{_qt6}%{?_isa} = %{_qt6_version}}
%if "%{qtdeclarative_version}" != ""
Requires:       qt6-qtdeclarative%{?_isa} = %{qtdeclarative_version}
%endif
%if "%{qtwayland_version}" != ""
Requires:       qt6-qtwayland%{?_isa} = %{qtwayland_version}
%endif

%description
The WebOSCoreCompositor and WebOSCoreCompositorExtension libraries: the
core of Luna Surface Manager, the Qt Wayland compositor of webOS.

%package base
Summary:        The Luna Surface Manager compositor
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       luna-surfacemanager-conf
# The QML modules that the WebOSCompositorBase QML imports.
Requires:       qml-webos-bridge%{?_isa}
Requires:       qml-webos-components%{?_isa}
Requires:       qml-webos-framework%{?_isa}
Requires:       qtwayland-webos%{?_isa}
Requires:       xkeyboard-config

%description base
The surface-manager compositor binary and its startup script, the
WebOSCompositorBase QML, the webOS keymap and cursor theme, and the files
that register it on the webOS system bus.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       qt6-qtbase-devel%{?_isa}
Requires:       qt6-qtdeclarative-devel%{?_isa}
Requires:       qt6-qtwayland-devel%{?_isa}

%description devel
Headers, pkg-config files and qmake module files (weboscompositor,
weboscompositorextension) for building compositor extensions and shells
against %{name}.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
export QMAKEPATH=%{_datadir}/qt-features-webos/qmake-modules
mkdir build
pushd build
# The install paths meta-webos-ports' webos_qmake6 class passes, mapped to
# Fedora's. An empty one installs into / without complaint.
%qmake_qt6 \
    %{qmake_fedora_flags} \
    CONFIG-=create_cmake \
    CONFIG+=compositor_base \
    CONFIG+=cursor_theme \
    CONFIG+=no_multi_input \
    WEBOS_INSTALL_BINS=%{_bindir} \
    WEBOS_INSTALL_LIBS=%{_libdir} \
    WEBOS_INSTALL_HEADERS=%{_qt6_headerdir} \
    WEBOS_INSTALL_QML=%{_qt6_qmldir} \
    WEBOS_INSTALL_QTPLUGINSDIR=%{_qt6_plugindir} \
    WEBOS_INSTALL_DATADIR=%{_datadir} \
    WEBOS_INSTALL_SYSCONFDIR=%{_sysconfdir} \
    WEBOS_INSTALL_SYSBUS_DATADIR=%{_datadir}/luna-service2 \
    WEBOS_INSTALL_SYSBUS_SERVICEDIR=%{_datadir}/luna-service2/services.d \
    WEBOS_INSTALL_SYSBUS_ROLESDIR=%{_datadir}/luna-service2/roles.d \
    WEBOS_INSTALL_SYSBUS_APIDIR=%{_datadir}/luna-service2/api-permissions.d \
    WEBOS_INSTALL_SYSBUS_PERMDIR=%{_datadir}/luna-service2/client-permissions.d \
    WEBOS_INSTALL_SYSBUS_GROUPDIR=%{_datadir}/luna-service2/groups.d \
    ..
# From meta-webos-ports: the qtwaylandscanner headers are not dependencies
# of the moc objects that include them, so a parallel build can compile
# those first and fail. Generate every Makefile, then the headers, first.
%make_build qmake_all
%make_build -C modules/weboscompositor \
    compiler_qtwayland_server_header_make_all \
    compiler_qtwayland_server_code_make_all
%make_build
popd

%install
%make_install -C build INSTALL_ROOT=%{buildroot}
rm -f %{buildroot}%{_libdir}/*.la
# The .prl files record the build directory.
sed -i '/^QMAKE_PRL_BUILD_DIR/d' %{buildroot}%{_libdir}/*.prl
# As meta-webos-ports does: this placeholder import would hide the
# WebOSCompositor import the card shell provides.
rm -r %{buildroot}%{_qt6_qmldir}/WebOSCompositorBase/imports/WebOSCompositor
install -d %{buildroot}%{_datadir}/webos-keymap
%{_qt6_bindir}/generate_qmap %{buildroot}%{_datadir}/webos-keymap/webos-keymap.qmap
# ls-hubd only reads bus files that a manifest lists. Without it, the hub
# refuses com.webos.surfacemanager.
%luna_service2_manifest

# Nothing may land outside /usr and /etc.
test "$(ls %{buildroot})" = "$(printf 'etc\nusr')"

%files
%license LICENSE
%doc README.md
%{_libdir}/libWebOSCoreCompositor.so.0{,.*}
%{_libdir}/libWebOSCoreCompositorExtension.so.0{,.*}

%files base
%dir %{_sysconfdir}/surface-manager.d
%dir %{_sysconfdir}/surface-manager.d/eglfs-integrations
%config(noreplace) %{_sysconfdir}/surface-manager.d/eglfs-integrations/*.env
%config(noreplace) %{_sysconfdir}/surface-manager.d/product.env
%{_bindir}/surface-manager
%{_bindir}/surface-manager-screen-tester
%{_bindir}/surface-manager.sh
%{_datadir}/icons/webos/
%{_datadir}/webos-keymap/
%{_datadir}/luna-service2/api-permissions.d/com.webos.surfacemanager.api.json
%{_datadir}/luna-service2/client-permissions.d/com.webos.surfacemanager.perm.json
%{_datadir}/luna-service2/groups.d/com.webos.surfacemanager.groups.json
%{_datadir}/luna-service2/roles.d/com.webos.surfacemanager.role.json
%{_datadir}/luna-service2/services.d/com.webos.surfacemanager.service
%{_datadir}/luna-service2/manifests.d/%{name}.manifest.json
%{_qt6_qmldir}/WebOSCompositor/
%{_qt6_qmldir}/WebOSCompositorBase/

%files devel
%{_qt6_headerdir}/WebOSCoreCompositor/
%{_qt6_headerdir}/WebOSCoreCompositorExtension/
%{_libdir}/libWebOSCoreCompositor.prl
%{_libdir}/libWebOSCoreCompositor.so
%{_libdir}/libWebOSCoreCompositorExtension.so
%{_libdir}/pkgconfig/WebOSCoreCompositor.pc
%{_libdir}/pkgconfig/WebOSCoreCompositorExtension.pc
%{_qt6_archdatadir}/mkspecs/modules/qt_lib_weboscompositor.pri
%{_qt6_archdatadir}/mkspecs/modules/qt_lib_weboscompositor_private.pri
%{_qt6_archdatadir}/mkspecs/modules/qt_lib_weboscompositorextension.pri
%{_qt6_archdatadir}/mkspecs/modules/qt_lib_weboscompositorextension_private.pri

%changelog
* Sun Dec 27 2026 Pinniped OS <noreply@pinniped-os.invalid> - 2.0.0^20261124git57fc6e4-5
- Follow the host compositor's window size when the compositor runs nested
  on Qt's wayland platform (Caspian under droidc)

* Fri Dec 25 2026 Pinniped OS <noreply@pinniped-os.invalid> - 2.0.0^20261124git57fc6e4-4
- Let WEBOS_COMPOSITOR_ALPHA_BUFFER=0 turn off the output window's alpha
  buffer, for displays that only scan out XRGB8888

* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 2.0.0^20261124git57fc6e4-3
- Rebuild for Fedora's Qt 6.12.1
- Drop the patch that built against Qt 6.11; upstream already targets 6.12

* Tue Dec 08 2026 Pinniped OS <noreply@pinniped-os.invalid> - 2.0.0^20261124git57fc6e4-2
- Require the webOS QML modules that -base imports, now that this repository
  packages them
- Write the luna-service2 manifest for -base's bus files

* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 2.0.0^20261124git57fc6e4-1
- Package luna-surfacemanager from the webOS-ports fork, built against
  Fedora's Qt 6.11
