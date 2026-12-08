# serviceinstaller, which adds and removes the system bus service and role
# files of installed webOS services, for the LuneOS card shell (Caspian,
# factory#101). The LuneOS app manager links it.
#
# Source: LG's webosose/serviceinstaller at submissions/8, the commit
# meta-webos-ports (branch wrynose) builds. The webOS-ports fork is older
# (2019), has no LICENSE file, and meta-webos-ports doesn't use it.
#
# Patch, from meta-webos-ports (meta-luneui/recipes-webos-ose/serviceinstaller):
#   0001 gives generated service files a .service suffix, which
#        luna-service2 expects.
#
# Shared, not static: upstream's add_library() names no type, so Yocto
# builds a static library and Fedora's %%cmake (BUILD_SHARED_LIBS=ON) a
# shared one. Fedora prefers shared libraries, and consumers link it with
# pkg-config either way.

%global commit 5e0ad0b67b7fc4036310d68706c4bf723f901b59
%global sha256 584db21f0d7ff2e3db49177e18620f108d786b5c6a198073e2ae95a720fdb5dd
%global snapdate 20240424
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           serviceinstaller
Version:        2.0.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Installs webOS system bus service and role files
License:        Apache-2.0
URL:            https://github.com/webosose/serviceinstaller
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Patch:          0001-Make-sure-generated-service-files-get-a-.service-suf.patch

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(luna-service2)
BuildRequires:  pkgconfig(pbnjson_c)
BuildRequires:  pkgconfig(pbnjson_cpp)
BuildRequires:  pkgconfig(rolegen)

%description
serviceinstaller is a library that installs and removes the system bus
(luna-service2) service and role files of webOS services, generating the
role files with librolegen.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
# serviceinstall.h includes glib.h, luna-service2/lunaservice.h,
# pbnjson.hpp and rolegen.h, and serviceinstaller.pc names no Requires.
Requires:       glib2-devel%{?_isa}
Requires:       libpbnjson-devel%{?_isa}
Requires:       librolegen-devel%{?_isa}
Requires:       pkgconfig(luna-service2)

%description devel
The header and the pkg-config file (serviceinstaller) for building against
serviceinstaller.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
# The sbin and services paths are also compiled into the library.
export libdir=%{_libdir}
export sbindir=%{_sbindir}
export webos_pkgconfigdir=%{_libdir}/pkgconfig
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5
%cmake_build

%install
%cmake_install

%files
%license LICENSE
%doc README.md
%{_libdir}/libserviceinstaller.so.2{,.*}

%files devel
%{_includedir}/serviceinstall.h
%{_libdir}/libserviceinstaller.so
%{_libdir}/pkgconfig/serviceinstaller.pc

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 2.0.0^20240424git5e0ad0b-1
- Package serviceinstaller 2.0.0 (submissions/8) with the meta-webos-ports
  .service suffix patch
