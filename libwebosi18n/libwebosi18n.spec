# libwebosi18n, the webOS localization library for C and C++ components
# that don't use Qt, for the LuneOS card shell (Caspian, factory#101).
# luna-sysservice links it.
#
# Source: LG's webosose/libwebosi18n at submissions/11, the tag
# meta-webos-ports (branch wrynose) builds (meta-luneos/recipes-webos-ose/
# libwebosi18n, WEBOS_VERSION 1.0.1-11). webOS-ports has no fork of it.
# This pins the commit the tag points to.
#
# Built as meta-webos-ports builds it (webos_cmake, webos_library), with no
# changes.
#
# Licence: Apache-2.0. Upstream has no licence file; the README and the
# source headers grant Apache-2.0. The README is shipped as the licence
# text.

%global commit 085b419d47ac1acecee114e9ef0a8f1c736f0af5
%global sha256 63819b259141bff78a813042acbb6d7e1be74974e51aa2c7db5809e8de5def9b
%global snapdate 20240930
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           libwebosi18n
Version:        1.0.1^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Localization library for webOS components in C and C++
License:        Apache-2.0
URL:            https://github.com/webosose/libwebosi18n
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  boost-devel
BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig(pbnjson_c)
BuildRequires:  pkgconfig(pbnjson_cpp)

%description
libwebosi18n gives webOS components that don't use Qt localized strings
from resource bundles, locale names and locale matching, through C and
C++ interfaces.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
# IString.h includes boost/regex.hpp.
Requires:       boost-devel%{?_isa}
Requires:       libpbnjson-devel%{?_isa}

%description devel
The headers and the pkg-config file (webosi18n) for building against
libwebosi18n.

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
%{_libdir}/libwebosi18n.so.1{,.*}
%{_datadir}/libwebosi18n/

%files devel
%{_includedir}/webosi18n/
%{_includedir}/webosi18n.h
%{_includedir}/webosi18n_C.h
%{_libdir}/libwebosi18n.so
%{_libdir}/pkgconfig/webosi18n.pc

%changelog
* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.1^20240930git085b419-1
- Package libwebosi18n 1.0.1 (submissions/11)
