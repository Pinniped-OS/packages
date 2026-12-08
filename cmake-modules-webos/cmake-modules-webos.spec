# The CMake modules that every webOS component includes as webOS/webOS, for
# the LuneOS card shell (Caspian, factory#101). Build this package first: the
# other webOS packages in this repository BuildRequire it.
#
# Source: LG's webosose/cmake-modules-webos at submissions/8, the commit
# meta-webos-ports (branch wrynose) builds. webOS-ports has no fork of it.
#
# Patches, both from meta-webos-ports
# (meta-luneui/recipes-webos-ose/cmake-modules-webos), for CMake 4:
#   0001 raises cmake_minimum_required to 3.5 in webOS.cmake and in the
#        project's own CMakeLists.txt.
#   0002 stops webos_build_library() reading the LOCATION target property,
#        which is a hard error since CMake 4.0. Without it every library
#        that calls webos_build_library() fails to configure.
# Components still declare cmake_minimum_required(VERSION 2.8.x), so each of
# their specs passes -DCMAKE_POLICY_VERSION_MINIMUM=3.5 as well.
#
# The modules install into CMAKE_ROOT, %%{_datadir}/cmake/Modules/webOS, so
# include(webOS/webOS) works without CMAKE_MODULE_PATH. webOS.cmake also
# reads itself back from that path to check its version.

%global commit 82f4f25baedfed2ba33c7ee707f898f18da44b19
%global sha256 e3de9aa2f1104fc978ca53598d0135f9be66e52f8048313d715eee2bc9bf3c1f
%global snapdate 20240313
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           cmake-modules-webos
Version:        1.6.5^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        CMake modules used to build webOS components
License:        Apache-2.0
URL:            https://github.com/webosose/cmake-modules-webos
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Patch:          0001-webOS.cmake-update-cmake_minimum_required-to-3.5.0.patch
Patch:          0002-webOS.cmake-do-not-read-the-LOCATION-target-property.patch
BuildArch:      noarch
BuildRequires:  cmake
# The modules are only useful to CMake, and cmake-filesystem (pulled in by
# cmake) owns %%{_datadir}/cmake/Modules.
Requires:       cmake

%description
CMake functions and macros that the webOS Open Source Edition components
use to configure, build and install themselves: install paths, libraries,
programs, pkg-config files and system bus files.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
%cmake -DWEBOS_INSTALL_ROOT:PATH=/
%cmake_build

%install
%cmake_install

%files
%license LICENSE
%doc README.md
%{_datadir}/cmake/Modules/webOS/

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.6.5^20240313git82f4f25-1
- Package cmake-modules-webos 1.6.5 (submissions/8) with the meta-webos-ports
  patches for CMake 4
