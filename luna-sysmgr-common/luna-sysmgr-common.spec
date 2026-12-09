# luna-sysmgr-common, the settings, preferences, device info and Nyx helper
# library that the LuneOS card shell's QML plugins (luneos-components) link,
# for Caspian (factory#101).
#
# Source: webOS-ports/luna-sysmgr-common at the commit meta-webos-ports
# (branch wrynose) builds (meta-luneui/recipes-webos-owo/luna-sysmgr-common,
# PV 3.0.0-4). The fork has no tags, so this pins the commit.
#
# Built as meta-webos-ports builds it (webos_cmake_qt6), against Qt 6. The
# recipe's DEPENDS also lists librolegen and serviceinstaller; the build
# uses neither, so they are not BuildRequires here.
#
# Settings are read from /etc/palm/luna.conf, luna-platform.conf and
# luna-<hardware>.conf. LuneOS ships the platform files in
# luna-sysmgr-conf, which is not packaged: without them the library keeps
# its compiled-in defaults.
#
# Licence: Apache-2.0. Upstream has no licence file; the README grants
# Apache-2.0 for all content "except otherwise noted". Three HP files
# (Src/nyx/NyxLedControl.{h,cpp}, include/LedControl.h) carry only "All
# rights reserved" and no licence of their own, so the README's grant
# covers them. The README is shipped as the licence text.

%global commit 57d3f074fc809ab985b79bbefaded289123d0457
%global sha256 e564210636b6ba45440faf45c8770a955ffc20620526c6815e6b4e124894b791
%global snapdate 20261106
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           luna-sysmgr-common
Version:        3.0.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Common library of the webOS system manager
License:        Apache-2.0
URL:            https://github.com/webOS-ports/luna-sysmgr-common
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  qt6-qtbase-devel
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gthread-2.0)
BuildRequires:  pkgconfig(json-c)
BuildRequires:  pkgconfig(luna-prefs)
BuildRequires:  pkgconfig(luna-service2)
BuildRequires:  pkgconfig(nyx)
BuildRequires:  pkgconfig(pbnjson_cpp)
BuildRequires:  pkgconfig(PmLogLib)
BuildRequires:  pkgconfig(sqlite3)

%description
LunaSysMgrCommon holds the parts that the webOS system manager and web app
manager share: the system settings, locale and animation preferences,
device information, JSON helpers, timers and tasks, and wrappers for
Nyx LEDs, input and sensors. In LuneOS the card shell's QML plugins use it.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       qt6-qtbase-devel%{?_isa}
# The installed headers include these libraries' headers.
Requires:       pkgconfig(glib-2.0)
Requires:       pkgconfig(luna-service2)
Requires:       pkgconfig(nyx)
Requires:       pkgconfig(pbnjson_cpp)
Requires:       pkgconfig(PmLogLib)

%description devel
Headers and the pkg-config file (LunaSysMgrCommon) for building against
%{name}.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
export libdir=%{_libdir}
export webos_pkgconfigdir=%{_libdir}/pkgconfig
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5
%cmake_build

%install
%cmake_install

%files
%license README.md
%{_libdir}/libLunaSysMgrCommon.so.3{,.*}

%files devel
%{_includedir}/sysmgr-common/
%{_libdir}/libLunaSysMgrCommon.so
%{_libdir}/pkgconfig/LunaSysMgrCommon.pc

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 3.0.0^20261106git57d3f07-1
- Package luna-sysmgr-common from the webOS-ports fork, built against Qt 6
