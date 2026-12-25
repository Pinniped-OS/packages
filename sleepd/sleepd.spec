# sleepd, the webOS suspend, alarm and shutdown daemon, for the LuneOS card
# shell (Caspian, factory#101; packages#85). It registers com.palm.sleep,
# com.webos.service.power and com.webos.service.alarm.
#
# The card shell's power menu and shutdown screen call sleepd's /shutdown
# methods (machineOff, machineReboot and the shutdown handshake). Those are
# in the sleep.management group, which upstream grants to no client the
# shell runs as, so sleepd-cardshell.perm.json grants it to the card shell.
# The shell called them on com.webos.service.sleep, a name nothing
# registers; luna-next-cardshell is patched to use com.palm.sleep
# (packages#92).
#
# Source: webOS-ports/sleepd at the commit meta-webos-ports (branch wrynose)
# builds (meta-luneos/recipes-webos-ose/sleepd, PV 2.0.0-20). The fork has no
# tags, so this pins the commit.
#
# Built as meta-webos-ports builds it (webos_cmake, webos_system_bus,
# webos_daemon, webos_systemd). sleepd suspends and reboots through nyx-lib's
# system module, which a device package provides.
#
# Paths: sbindir is %%{_sbindir} (/usr/bin since Fedora merged sbin), so the
# role file's exeName matches where the daemon is; ls-hubd checks it. The
# upstream unit hardcodes /usr/sbin, so its ExecStart is rewritten.
#
# Changed here:
#   - Upstream installs an empty alarms.xml into
#     /var/preferences/com.palm.sleep. Nothing reads it, and a bootc image
#     does not take files under /var from packages, so it is left out.
#     sleepd keeps its timeout database in /var/preferences/com.palm.sleep
#     and creates that directory, but not its parent; a tmpfiles.d entry
#     creates both.
#   - Upstream's unit has no [Install] section, so it could not be enabled.
#     WantedBy=multi-user.target is added, as batteryd's and
#     luna-sysservice's units have. Could go upstream.
#   - The recipe installs 10-sleepd.conf into systemd's sleep.conf.d. It
#     sets SuspendState=mem for every suspend on the machine, whether or not
#     sleepd runs, so it is shipped as documentation only. An image that runs
#     sleepd copies it to /usr/lib/systemd/sleep.conf.d.
#
# The recipe requires com.webos.service.battery: sleepd reads the charger
# state from it at start. It is required here too.
#
# The systemd unit is installed but not enabled: no preset enables it. An
# image that runs the card shell enables it next to ls-hubd.service.

%global commit 1723828a4c546f61e3dc1b5a586ff32aa1bf600f
%global sha256 367438894c7eb88d87afd325764a47f8075419e6245b6e372f265d7564da27ba
%global snapdate 20261103
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           sleepd
Version:        2.0.0^%{snapdate}git%{shortcommit}
Release:        2%{?dist}
Summary:        Suspend, alarm and shutdown daemon for webOS
License:        Apache-2.0
URL:            https://github.com/webOS-ports/sleepd
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Source1:        sleepd.conf
Source2:        sleepd-cardshell.perm.json

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc
BuildRequires:  luna-service2-rpm-macros
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(json-c)
BuildRequires:  pkgconfig(libxml-2.0)
BuildRequires:  pkgconfig(luna-service2)
BuildRequires:  pkgconfig(nyx)
BuildRequires:  pkgconfig(PmLogLib)
BuildRequires:  pkgconfig(sqlite3)

Requires:       com.webos.service.battery
%{?systemd_requires}

%description
sleepd decides when a webOS device suspends, wakes it for alarms and
timeouts, and runs the shutdown and reboot handshake with applications.
It is on the webOS system bus as com.palm.sleep, com.webos.service.power
and com.webos.service.alarm.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
export sbindir=%{_sbindir}
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5
%cmake_build

%install
%cmake_install
rm %{buildroot}%{_localstatedir}/preferences/com.palm.sleep/alarms.xml
install -Dpm0644 %{SOURCE2} \
    %{buildroot}%{_datadir}/luna-service2/client-permissions.d/sleepd-cardshell.perm.json
%luna_service2_manifest
sed 's|^ExecStart=/usr/sbin/|ExecStart=%{_sbindir}/|' files/systemd/%{name}.service \
    > %{name}.service
printf '\n[Install]\nWantedBy=multi-user.target\n' >> %{name}.service
install -Dpm0644 %{name}.service %{buildroot}%{_unitdir}/%{name}.service
install -Dpm0644 %{SOURCE1} %{buildroot}%{_tmpfilesdir}/%{name}.conf
cp -p files/systemd/sleep.conf.d/10-sleepd.conf .

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun_with_restart %{name}.service

%files
%license LICENSE
%doc README.md 10-sleepd.conf
%{_sbindir}/sleepd
%config(noreplace) %{_sysconfdir}/default/sleepd.conf
%{_datadir}/luna-service2/api-permissions.d/com.webos.service.sleep.api.json
%{_datadir}/luna-service2/client-permissions.d/com.webos.service.sleep.perm.json
%{_datadir}/luna-service2/client-permissions.d/sleepd-cardshell.perm.json
%{_datadir}/luna-service2/groups.d/com.webos.service.sleep.groups.json
%{_datadir}/luna-service2/manifests.d/%{name}.manifest.json
%{_datadir}/luna-service2/roles.d/com.webos.service.sleep.role.json
%{_datadir}/luna-service2/services.d/com.webos.service.sleep.service
%{_unitdir}/%{name}.service
%{_tmpfilesdir}/%{name}.conf
%ghost %dir %{_localstatedir}/preferences/com.palm.sleep

%changelog
* Fri Dec 25 2026 Pinniped OS <noreply@pinniped-os.invalid> - 2.0.0^20261103git1723828-2
- Let the card shell call the shutdown methods (sleep.management)

* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 2.0.0^20261103git1723828-1
- Package sleepd, which provides com.palm.sleep, com.webos.service.power
  and com.webos.service.alarm, with its system bus files and an unenabled
  systemd unit
