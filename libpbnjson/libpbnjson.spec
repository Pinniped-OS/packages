# Palm's Better Native JSON library (C and C++), for the LuneOS card shell
# (Caspian, factory#101). Nearly every webOS component links it.
#
# Source: LG's webosose/libpbnjson at submissions/22, the commit
# meta-webos-ports (branch wrynose) builds. webOS-ports has no fork of it.
#
# Patches, all from meta-webos-ports
# (meta-luneui/recipes-webos-ose/libpbnjson):
#   0001 fixes a header guard typo that GCC warns about.
#   0002 ports two add_custom_command() calls off the SOURCE signature,
#        which CMake 4 removed.
#   0003 drops -D__STRICT_ANSI__, which breaks <type_traits> with GCC 16.
#
# Built as meta-webos-ports builds the target library: no docs, no tests,
# no tools. pbnjson_validate is still compiled (CMake always adds its
# directory), so Boost is needed, but it isn't installed.
#
# Licence: the code is Apache-2.0. The two grammars are turned into C by
# lemon, which copies its parser template (lempar.c, a public domain
# dedication with a blessing) into the generated parsers, so the binaries
# also carry blessing-licensed code.

%global commit eb518b7a0c4706c9191de069992ae49812fc4fbc
%global sha256 e3b15ea11ad26c344ed48c7f587d0b6e6b44d6dd2fa51460318c6d190a0b3a17
%global snapdate 20241002
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           libpbnjson
Version:        2.15.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Palm's Better Native JSON library
License:        Apache-2.0 AND blessing
URL:            https://github.com/webosose/libpbnjson
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Patch:          0001-format_attribute.h-fix-typo-in-macro-name.patch
Patch:          0002-validation-port-add_custom_command-off-SOURCE-signature.patch
Patch:          0003-CMakeLists.txt-drop-D__STRICT_ANSI__.patch

BuildRequires:  boost-devel
BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  flex
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  gmp-devel
BuildRequires:  gperf
# Fedora ships lemon as a subpackage of sqlite.
BuildRequires:  lemon
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(liburiparser)
BuildRequires:  pkgconfig(yajl)

%description
libpbnjson is the JSON library of webOS: a DOM and SAX parser, a generator,
JSON schema validation and JSON queries, with a C API (libpbnjson_c) and a
C++ API (libpbnjson_cpp). It is built on yajl.

%package devel
Summary:        Development files for %{name}
License:        Apache-2.0
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Headers and pkg-config files (pbnjson_c, pbnjson_cpp) for building against
libpbnjson.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
export libdir=%{_libdir}
export webos_pkgconfigdir=%{_libdir}/pkgconfig
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
    -DPBNJSON_INSTALL_TOOLS:BOOL=FALSE
%cmake_build

%install
%cmake_install

%files
%license LICENSE
%doc README.md
%{_libdir}/libpbnjson_c.so.2{,.*}
%{_libdir}/libpbnjson_cpp.so.2{,.*}

%files devel
%{_includedir}/pbnjson/
%{_includedir}/pbnjson.h
%{_includedir}/pbnjson.hpp
%{_libdir}/libpbnjson_c.so
%{_libdir}/libpbnjson_cpp.so
%{_libdir}/pkgconfig/pbnjson_c.pc
%{_libdir}/pkgconfig/pbnjson_cpp.pc

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 2.15.0^20241002giteb518b7-1
- Package libpbnjson 2.15.0 (submissions/22) with the meta-webos-ports
  patches for CMake 4 and GCC 16
