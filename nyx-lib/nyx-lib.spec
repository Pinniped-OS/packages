# Nyx, the webOS hardware portability layer, for the LuneOS card shell
# (Caspian, factory#101). Programs ask libnyx for a device (battery, LED,
# keys, system, ...) and libnyx loads the module that implements it.
#
# Source: the webOS-ports fork (branch webOS-ports/webOS-OSE), at the commit
# meta-webos-ports (branch wrynose) builds. Its recipe carries no patches,
# and neither does this spec.
#
# libnyx is no use without modules. It loads them by absolute path from
# %%{_libdir}/nyx/modules, which this package owns but leaves empty. The
# modules (nyx-modules, or nyx-modules-hybris on Halium devices) are not
# packaged yet. meta-webos-ports pulls them in from an image packagegroup,
# not from this recipe, and this spec does the same: no Requires.

%global commit 5240410b0f900af95a68b6f10202b9f07800e061
%global sha256 a01d230bf5b6291481d3bec431cd0e940af75a6487651eda035daa7e67b71448
%global snapdate 20260922
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           nyx-lib
Version:        7.3.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        webOS hardware portability layer library
License:        Apache-2.0
URL:            https://github.com/webOS-ports/nyx-lib
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc
# project(nyx) names no languages, so CMake looks for a C++ compiler too.
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(PmLogLib)
BuildRequires:  systemd-rpm-macros

%description
Nyx is the hardware portability layer of webOS. libnyx gives programs one
API for batteries, chargers, LEDs, keys, sensors, the system and other
devices, and loads the module that implements each device on the machine.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
# nyx/module/nyx_log.h includes PmLogLib.h.
Requires:       pmloglib-devel%{?_isa}

%description devel
Headers and the pkg-config file (nyx) for building programs and Nyx
modules against libnyx.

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
install -d %{buildroot}%{_libdir}/nyx/modules
install -Dpm0644 files/systemd/nyx.target %{buildroot}%{_unitdir}/nyx.target

%post
%systemd_post nyx.target

%preun
%systemd_preun nyx.target

%postun
%systemd_postun nyx.target

%files
%license LICENSE
%doc README.md
%{_libdir}/libnyx.so.7{,.*}
%dir %{_libdir}/nyx
%dir %{_libdir}/nyx/modules
%{_unitdir}/nyx.target

%files devel
%{_includedir}/nyx/
%{_libdir}/libnyx.so
%{_libdir}/pkgconfig/nyx.pc

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 7.3.0^20260922git5240410-1
- Package nyx-lib 7.3.0 from the webOS-ports fork at 5240410
