# The webOS extensions to Qt's Wayland support, for the LuneOS card shell
# (Caspian, factory#101): the webos-wayland-egl platform plugin that webOS
# apps run on, the webos shell integration and input context plugins, the
# webos-platform-interface library, and the compositor side EGL client
# buffer integration that luna-surfacemanager loads.
#
# Source: webOS-ports' fork at the commit meta-webos-ports (branch wrynose)
# builds (meta-luneos/recipes-webos-ose/qtwayland-webos, PV 6.0.0-95). The
# fork has no tags, so this pins the commit. Built with qmake, as LuneOS
# builds it; LuneOS gave up on the CMake build. The qmake build loads
# qt_module and qt_plugin, which come from qt-features-webos-qmake-modules.
#
# Private Qt API. Everything here subclasses or links Qt private API, so
# each build only works with the exact Qt it was built against:
#   * QtWaylandClient (qt6-qtbase-gui) and QtWaylandCompositor
#     (qt6-qtwayland) private headers;
#   * QWaylandEglWindow and friends from qtbase's wayland-egl client plugin.
#     Qt 6.10 moved them into a plugin that installs no headers, and Fedora
#     doesn't install them. LuneOS patches qtbase to install them
#     (qtbase 9908). Here Source1-4 are the same four headers, taken from
#     the qtbase tag Fedora builds, and the build fails if Fedora's Qt is not
#     that version. The platform plugin links that plugin by file name with
#     an $ORIGIN runpath, as upstream intends.
# The Requires below pin the Qt packages to the versions this was built
# against. Any new Qt version needs a rebuild, with qtegl_version and the
# four header sums in %%prep moved to the new tag first: %%prep stops the
# build until they match. A Fedora release bump of the same Qt version
# needs neither.
#
# meta-webos-ports also adds weboscompositorextensionclient.pc as an alias
# of webos-platform-interface.pc for older consumers; so does %%install.

%global commit d65022ac8ff2413af652706e4a50422bf5312f5c
%global sha256 96d0dddf30bf3e99e765340e645a1bf4ebd3dd9b859ac38ae178e8db56849739
%global snapdate 20261112
%global shortcommit %(c=%{commit}; echo ${c:0:7})

# The qtbase tag the four EGL client headers come from. Must equal
# %%{_qt6_version} at build time.
%global qtegl_version 6.12.1
%global qtegl_url https://raw.githubusercontent.com/qt/qtbase/v%{qtegl_version}/src/plugins/platforms/wayland/plugins/hardwareintegration/wayland-egl

# qt6-qtwayland's version at build time, for the pin below. Empty when it
# is not installed, as when the source RPM is made.
%global qtwayland_version %(rpm -q --qf '%%{version}' qt6-qtwayland-devel >/dev/null 2>&1 && rpm -q --qf '%%{version}' qt6-qtwayland-devel)

# The platform plugin links qtbase's wayland-egl client plugin, which has no
# SONAME. rpm would turn that into a Requires on
# libqt-plugin-wayland-egl.so()(64bit), which only Qt 5's qt5-qtwayland
# provides. The qt6-qtbase-gui pin below covers it instead.
%global __requires_exclude ^libqt-plugin-wayland-egl\\.so
# Qt plugins are not libraries for others to link.
%global __provides_exclude_from ^%{_qt6_plugindir}/.*\\.so$

# Fedora's Qt is built with force_debug_info, so qmake's release builds take
# the *_RELEASE_WITH_DEBUGINFO flags ("-O2 -g"), which %%qmake_qt6 doesn't
# set. Pass Fedora's build flags (hardening, PIE) through them.
%global qmake_fedora_flags QMAKE_CFLAGS_RELEASE_WITH_DEBUGINFO="${CFLAGS}" QMAKE_CXXFLAGS_RELEASE_WITH_DEBUGINFO="${CXXFLAGS}" QMAKE_LFLAGS_RELEASE_WITH_DEBUGINFO="${LDFLAGS}"

Name:           qtwayland-webos
Version:        6.0.0^%{snapdate}git%{shortcommit}
Release:        2%{?dist}
Summary:        The webOS extensions for Qt Wayland
License:        Apache-2.0
URL:            https://github.com/webOS-ports/qtwayland-webos
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Source1:        %{qtegl_url}/qwaylandeglclientbufferintegration_p.h
Source2:        %{qtegl_url}/qwaylandeglinclude_p.h
Source3:        %{qtegl_url}/qwaylandeglwindow_p.h
Source4:        %{qtegl_url}/qwaylandglcontext_p.h

BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  qt-features-webos-devel
BuildRequires:  qt-features-webos-qmake-modules
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtbase-private-devel
BuildRequires:  qt6-qtwayland-devel
BuildRequires:  wayland-protocols-devel
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-webos-client)
BuildRequires:  pkgconfig(xkbcommon)

%{?_qt6:Requires: %{_qt6}%{?_isa} = %{_qt6_version}}
%{?_qt6:Requires: qt6-qtbase-gui%{?_isa} = %{_qt6_version}}
%if "%{qtwayland_version}" != ""
Requires:       qt6-qtwayland%{?_isa} = %{qtwayland_version}
%endif

%description
webOS extensions for Qt Wayland: the webos-wayland-egl platform plugin
(QT_QPA_PLATFORM=webos-wayland-egl) that webOS applications run on, the webos
shell integration and Wayland input context plugins, the
webos-platform-interface library for clients, and the compositor-side
WebOSEglClientBuffer module and plugin that luna-surfacemanager uses.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       qt6-qtbase-devel%{?_isa}
Requires:       qt6-qtwayland-devel%{?_isa}

%description devel
Headers, pkg-config files (webos-platform-interface, WebOSEglClientBuffer)
and qmake module files for building against %{name}.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
sha256sum -c <<EOF
8577c4399f3c1b350f79d35bd070529b72409fa7e5d4548a5ca811ef1153d728  %{SOURCE1}
f9e075e8d3b1ea59bddead67e597579f3ad92ffcb3ea41c5839c5813b71ea9fb  %{SOURCE2}
0bdb081740f08a9c5e04b92085d9e3d27a4ac7b79c9a223cd89333fbf1b0ebc1  %{SOURCE3}
562bba790524132bcb6ab3fb3e2444c357974ed7c486a9eaa27e7ed389eba6ab  %{SOURCE4}
EOF
if [ "%{_qt6_version}" != "%{qtegl_version}" ]; then
    echo "error: the EGL client headers are from Qt %{qtegl_version}," \
         "but this is Qt %{_qt6_version}. Move qtegl_version and the" \
         "header sums to v%{_qt6_version}." >&2
    exit 1
fi
%autosetup -p1 -n %{name}-%{commit}
mkdir -p qtegl/QtWaylandClient/private
cp -p %{SOURCE1} %{SOURCE2} %{SOURCE3} %{SOURCE4} qtegl/QtWaylandClient/private/

%build
export QMAKEPATH=%{_datadir}/qt-features-webos/qmake-modules
mkdir build
pushd build
%qmake_qt6 \
    %{qmake_fedora_flags} \
    CONFIG-=create_cmake \
    WEBOS_INSTALL_HEADERS=%{_includedir} \
    WEBOS_INSTALL_LIBS=%{_libdir} \
    INCLUDEPATH+="${PWD}/../qtegl" \
    ..
%make_build
popd

%install
%make_install -C build INSTALL_ROOT=%{buildroot}
rm -f %{buildroot}%{_libdir}/*.la
# The .prl files record the build directory.
sed -i '/^QMAKE_PRL_BUILD_DIR/d' %{buildroot}%{_libdir}/*.prl
ln -s webos-platform-interface.pc \
    %{buildroot}%{_libdir}/pkgconfig/weboscompositorextensionclient.pc

%files
%license LICENSE
%doc README.md
%{_libdir}/libWebOSEglClientBuffer.so.0{,.*}
%{_libdir}/libwebos-platform-interface.so.1{,.*}
%{_qt6_plugindir}/platforminputcontexts/libwaylandplatforminputcontextplugin.so
%{_qt6_plugindir}/platforms/libwebos-wayland-egl.so
%{_qt6_plugindir}/wayland-graphics-integration-server/libwebos-wayland-egl-plugin.so
%{_qt6_plugindir}/wayland-shell-integration/libwebos.so

%files devel
%{_includedir}/webosforeign.h
%{_includedir}/webosinputmanager.h
%{_includedir}/webosinputpanellocator.h
%{_includedir}/webosplatform.h
%{_includedir}/webospresentationtime.h
%{_includedir}/webosshell.h
%{_includedir}/webosshellintegration.h
%{_includedir}/webosshellsurface.h
%{_includedir}/webossurfacegroup.h
%{_includedir}/webossurfacegroupcompositor.h
%{_includedir}/webossurfacegrouplayer.h
%{_includedir}/webostablet.h
%{_includedir}/webosxinput.h
%{_qt6_headerdir}/WebOSEglClientBuffer/
%{_libdir}/libWebOSEglClientBuffer.prl
%{_libdir}/libWebOSEglClientBuffer.so
%{_libdir}/libwebos-platform-interface.so
%{_libdir}/pkgconfig/WebOSEglClientBuffer.pc
%{_libdir}/pkgconfig/webos-platform-interface.pc
%{_libdir}/pkgconfig/weboscompositorextensionclient.pc
%{_qt6_archdatadir}/mkspecs/modules/qt_lib_webos_egl_clientbuffer.pri
%{_qt6_archdatadir}/mkspecs/modules/qt_lib_webos_egl_clientbuffer_private.pri

%changelog
* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 6.0.0^20261112gitd65022a-2
- Rebuild for Fedora's Qt 6.12.1: take the EGL client headers from qtbase
  v6.12.1
- Drop the patch that built against Qt 6.11; upstream already targets 6.12

* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 6.0.0^20261112gitd65022a-1
- Package qtwayland-webos from the webOS-ports fork, built against Fedora's
  Qt 6.11
