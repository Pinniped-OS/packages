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
# modules are the nyx-modules package (nyx-modules-hybris, for Halium
# devices, is not packaged). meta-webos-ports pulls them in from an image
# packagegroup, not from this recipe, and this spec does the same: no
# Requires.

%global commit d69e7cc6cd032820a16a6bc66d95e4aae225bc64
%global sha256 9d604b8e4dcc5622ac3f7ed81d59eaae7eb0a84b688665f94532e056949741c6
%global snapdate 20261225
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
* Fri Dec 25 2026 Pinniped OS <noreply@pinniped-os.invalid> - 7.3.0^20261225gitd69e7cc-1
- Update to the commit meta-webos-ports builds now, which nyx-modules'
  touch panel module needs

* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 7.3.0^20260922git5240410-1
- Package nyx-lib 7.3.0 from the webOS-ports fork at 5240410
