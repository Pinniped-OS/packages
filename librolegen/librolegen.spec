# librolegen, which writes webOS system bus role files for services, for the
# LuneOS card shell (Caspian, factory#101). serviceinstaller and the LuneOS
# app manager use it.
#
# Source: LG's webosose/librolegen at submissions/6, the commit
# meta-webos-ports (branch wrynose) builds. The webOS-ports fork is older
# (2023) and meta-webos-ports doesn't use it.

%global commit b8fb817b533d80dcbcaacbb8af82a9c97f5c6fb5
%global sha256 777cf029a53e12b5800ab14a92854e5bff49998a043b316a580a6ec9ff28a1e1
%global snapdate 20240816
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           librolegen
Version:        2.1.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Generates webOS system bus role files
License:        Apache-2.0
URL:            https://github.com/webosose/librolegen
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig(glib-2.0)

%description
librolegen generates the role files that the webOS system bus
(luna-service2) needs for JavaScript services, native services and
applications, from the templates in /usr/share/rolegen/templates.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
The header and the pkg-config file (rolegen) for building against
librolegen.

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
%license LICENSE
%doc README.md
%{_libdir}/librolegen.so.2{,.*}
%{_datadir}/rolegen/

%files devel
%{_includedir}/rolegen.h
%{_libdir}/librolegen.so
%{_libdir}/pkgconfig/rolegen.pc

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 2.1.0^20240816gitb8fb817-1
- Package librolegen 2.1.0 (submissions/6)
