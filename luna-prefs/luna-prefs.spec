# luna-prefs, the webOS preferences manager, and luna-prefs-data, the
# system properties it reads, for the LuneOS card shell (Caspian,
# factory#101).
#
# Its system bus files go into the %%{_datadir}/luna-service2/*.d
# directories, which luna-service2 owns; the library dependency pulls it in.
# ls-hubd only finds them through a manifest, which %%luna_service2_manifest
# (from luna-service2-rpm-macros) writes, as meta-webos-ports'
# webos_configure_manifest class does.
#
# Source: LG's webosose/luna-prefs at submissions/22, the commit
# meta-webos-ports (branch wrynose) builds. The webOS-ports fork is older
# (2023) and meta-webos-ports doesn't use it.
#
# Patch, from meta-webos-ports (meta-luneui/recipes-webos-ose/luna-prefs):
#   0001 lets com.palm.preferences call com.palm.*, com.webos.* and
#        org.webosports.* services (LuneOS specific).
#
# Added here:
#   - A tmpfiles.d entry for /var/preferences, where the service and the
#     library keep their databases. On a bootc image /var starts empty.
#   - luna-prefs-data, a noarch subpackage with the files that the
#     meta-webos-ports recipe luna-prefs-data writes from Yocto variables.
#     The values are LuneOS's defaults, with productLineVersion set to
#     LuneOS's WEBOS_DISTRO_API_VERSION (3.5.0). machineName is the Yocto
#     MACHINE there; there is no equivalent here, so it is "generic". All
#     are %%config(noreplace), so an image or device package can change them.

%global commit 57ce126d8114e4544a2d718ed61628ada3118149
%global sha256 bdace49e0dae3004ba1ae320f527f90142b1da1a6e2df00f1a3bbac388864092
%global snapdate 20241025
%global shortcommit %(c=%{commit}; echo ${c:0:7})

%global propsdir %{_sysconfdir}/prefs/properties

Name:           luna-prefs
Version:        3.0.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        webOS preferences manager
License:        Apache-2.0
URL:            https://github.com/webosose/luna-prefs
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Source1:        luna-prefs.conf
Patch:          0001-luna-prefs-Fix-outbound-permissions.patch

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(json-c)
BuildRequires:  pkgconfig(luna-service2)
BuildRequires:  luna-service2-rpm-macros
BuildRequires:  pkgconfig(nyx)
BuildRequires:  pkgconfig(sqlite3)
BuildRequires:  systemd-rpm-macros

Requires:       %{name}-data = %{version}-%{release}

%description
luna-prefs stores and serves webOS system and application properties. It
has a library (libluna-prefs), the com.palm.preferences system bus service
(luna-prefs-service) and a command line tool (lunaprop).

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
The header and the pkg-config file (luna-prefs) for building against
libluna-prefs.

%package data
Summary:        System properties for the webOS preferences manager
BuildArch:      noarch

%description data
The device and OS properties in /etc/prefs/properties that luna-prefs
serves as system properties, and the list of properties that applications
may read.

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
%luna_service2_manifest
install -Dpm0644 %{SOURCE1} %{buildroot}%{_tmpfilesdir}/luna-prefs.conf
install -d %{buildroot}%{_localstatedir}/preferences

install -d %{buildroot}%{propsdir}
prop() { printf '%s' "$2" > %{buildroot}%{propsdir}/$1; }
prop deviceName "LuneOS Device"
prop deviceNameBranded "LuneOS Device"
prop deviceNameShort "LuneOS Device"
prop deviceNameShortBranded "LuneOS Device"
prop machineName "generic"
prop productLineName "LuneOS Device"
prop productLineVersion "3.5.0"
prop productClass "Tablet"
prop browserOsName "LuneOS"
echo "com.palm.properties.nduid" > %{buildroot}%{_sysconfdir}/prefs/public_properties

%files
%license LICENSE
%doc README.md
%{_bindir}/luna-prefs-service
%{_bindir}/lunaprop
%{_libdir}/libluna-prefs.so.3{,.*}
%{_datadir}/luna-service2/api-permissions.d/com.palm.preferences.api.json
%{_datadir}/luna-service2/groups.d/com.palm.preferences.groups.json
%{_datadir}/luna-service2/manifests.d/luna-prefs.manifest.json
%{_datadir}/luna-service2/roles.d/com.palm.preferences.service.role.json
%{_datadir}/luna-service2/services.d/com.palm.preferences.service
%{_tmpfilesdir}/luna-prefs.conf
%ghost %dir %{_localstatedir}/preferences

%files devel
%{_includedir}/lunaprefs.h
%{_libdir}/libluna-prefs.so
%{_libdir}/pkgconfig/luna-prefs.pc

%files data
%license LICENSE
%dir %{_sysconfdir}/prefs
%dir %{propsdir}
%config(noreplace) %{propsdir}/*
%config(noreplace) %{_sysconfdir}/prefs/public_properties

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 3.0.0^20241025git57ce126-1
- Package luna-prefs 3.0.0 (submissions/22) with the meta-webos-ports
  outbound permissions patch, and luna-prefs-data
