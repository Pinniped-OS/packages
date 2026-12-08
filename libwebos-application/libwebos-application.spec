# libwebos-application, lifecycle support (relaunch, activate) for native
# webOS applications over luna-service2, for the LuneOS card shell
# (Caspian, factory#101). luneos-components' LuneOS.Service QML plugin
# links it.
#
# Source: webOS-ports/libwebos-application at the commit meta-webos-ports
# (branch wrynose) builds (meta-luneos/recipes-luneos/libwebos-application,
# PV 0.1.0-3). The repository has no tags, so this pins the commit.
#
# Built as meta-webos-ports builds it (webos_cmake): no patches.

%global commit e628103a9f032d263f0097f0c86f19b8f6867bbe
%global sha256 086c9d10f7eba9a0d5dda62c7d062a01aac88c6204a370cc8dd91bbb00469ba9
%global snapdate 20240219
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           libwebos-application
Version:        0.1.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Lifecycle support for native webOS applications
License:        LGPL-3.0-only
URL:            https://github.com/webOS-ports/libwebos-application
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc
# project() enables C++ too.
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(luna-service2)
BuildRequires:  pkgconfig(pbnjson_c)

%description
libwebos-application lets a native application register with the webOS
application manager over luna-service2 and receive its lifecycle events,
such as relaunch with new parameters.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
The header and the pkg-config file (webos-application) for building against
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
%license COPYING
%doc README.md
%{_libdir}/libwebos-application.so.0{,.*}

%files devel
%{_includedir}/webos_application.h
%{_libdir}/libwebos-application.so
%{_libdir}/pkgconfig/webos-application.pc

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0.1.0^20240219gite628103-1
- Package libwebos-application from webOS-ports
