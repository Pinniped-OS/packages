# com.webos.service.battery (batteryd), the webOS battery and charger
# service, for the LuneOS card shell (Caspian, factory#101; packages#85).
# The card shell's battery indicator calls it, and sleepd and the display
# manager watch it for charger changes.
#
# Source: webOS-ports/com.webos.service.battery at the commit
# meta-webos-ports (branch wrynose) builds (meta-luneos/recipes-luneos/
# com.webos.service.battery, PV 1.0.0-1+git). The fork has no tags, so
# this pins the commit.
#
# Built as meta-webos-ports builds it (webos_cmake, webos_system_bus,
# webos_systemd). batteryd reads the battery and charger through nyx-lib's
# modules, which a device package provides.
#
# Paths: sbindir is %%{_sbindir} (/usr/bin since Fedora merged sbin), so the
# role file's exeName matches where the daemon is; ls-hubd checks it. The
# upstream unit hardcodes /usr/sbin, so its ExecStart is rewritten. The unit
# copies /etc/default/com.webos.service.battery.conf into
# /var/preferences/com.webos.service.battery at each start, creating that
# directory itself.
#
# The build also makes libbatteryd, a small client library for the service
# that batteryd itself does not link. It ships with the daemon; its headers
# and pkg-config file are in -devel.
#
# The systemd unit is installed but not enabled: no preset enables it. It
# orders itself after activitymanager.service, which is not packaged; that
# is only ordering. An image that runs the card shell enables it next to
# ls-hubd.service.
#
# Licence: Apache-2.0. Upstream has no licence file; the README and the
# source headers grant Apache-2.0. The README is shipped as the licence
# text.

%global commit 14f1213c3d6d789de6ba7e14795633802a94edc9
%global sha256 552c69cc31f8461f38a2926b8e5f604f0bedc96dcd786cc112edd58afeccc48f
%global snapdate 20261125
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           com.webos.service.battery
Version:        1.0.0^%{snapdate}git%{shortcommit}
Release:        2%{?dist}
Summary:        Battery and charger service for webOS (batteryd)
License:        Apache-2.0
URL:            https://github.com/webOS-ports/com.webos.service.battery
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
# Found in a virtual machine, which batteryd powered off a minute after boot.
Patch:          0001-batteryd-do-not-power-off-a-machine-that-has-no-battery.patch
# The name batteryd calls is not on the bus (packages#92).
Patch:          0002-batteryd-ask-com.palm.sleep-to-power-off.patch

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc
BuildRequires:  luna-service2-rpm-macros
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(json-c)
BuildRequires:  pkgconfig(luna-service2)
BuildRequires:  pkgconfig(nyx)

%{?systemd_requires}

%description
batteryd monitors the battery and the charger through nyx-lib and reports
their state on the webOS system bus as com.webos.service.battery.

%package devel
Summary:        Development files for libbatteryd
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
The headers and the pkg-config file (batteryd) for building against
libbatteryd, the client library of the battery service.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
export libdir=%{_libdir}
export sbindir=%{_sbindir}
export webos_pkgconfigdir=%{_libdir}/pkgconfig
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5
%cmake_build

%install
%cmake_install
%luna_service2_manifest
sed 's|^ExecStart=/usr/sbin/|ExecStart=%{_sbindir}/|' files/systemd/%{name}.service \
    > %{name}.service
install -Dpm0644 %{name}.service %{buildroot}%{_unitdir}/%{name}.service

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun_with_restart %{name}.service

%files
%license README.md
%{_sbindir}/batteryd
%{_libdir}/libbatteryd.so.4{,.*}
%config(noreplace) %{_sysconfdir}/default/%{name}.conf
%{_datadir}/luna-service2/api-permissions.d/%{name}.api.json
%{_datadir}/luna-service2/client-permissions.d/%{name}.perm.json
%{_datadir}/luna-service2/groups.d/%{name}.groups.json
%{_datadir}/luna-service2/manifests.d/%{name}.manifest.json
%{_datadir}/luna-service2/roles.d/%{name}.role.json
%{_datadir}/luna-service2/services.d/%{name}.service
%{_unitdir}/%{name}.service

%files devel
%{_includedir}/batteryd/
%{_libdir}/libbatteryd.so
%{_libdir}/pkgconfig/batteryd.pc

%changelog
* Fri Dec 25 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.0^20261125git14f1213-2
- Do not power off a machine that has had no battery since batteryd started
- Call com.palm.sleep for the critical-battery power off; the name it called
  is not registered

* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.0^20261125git14f1213-1
- Package batteryd, which provides com.webos.service.battery, with its
  system bus files and an unenabled systemd unit
