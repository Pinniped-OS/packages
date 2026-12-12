# luna-sysservice, the webOS system service, for the LuneOS card shell
# (Caspian, factory#101; packages#85). Its LunaSysService daemon registers
# com.webos.service.systemservice (system preferences, locale, time and
# timezone, wallpapers, ringtones, OS and device info) and
# com.webos.service.image. The card shell and luneos-components call
# com.webos.service.systemservice for preferences while they load.
#
# Source: webOS-ports/luna-sysservice at the commit meta-webos-ports (branch
# wrynose) builds (meta-luneos/recipes-webos-ose/luna-sysservice, PV
# 4.4.0-32). The fork has no tags, so this pins the commit.
#
# Built as meta-webos-ports builds it (webos_cmake, webos_system_bus,
# webos_daemon, webos_systemd, with Qt 6 for image scaling). The recipe
# also copies the localized strings in resources/ to
# /usr/share/localization/luna-sysservice; so does this spec.
#
# Paths: sbindir is %%{_sbindir} (/usr/bin since Fedora merged sbin), so the
# role file's exeName matches where the daemon is; ls-hubd checks it. The
# upstream unit hardcodes /usr/sbin, so its ExecStart is rewritten.
# webos_sysmgr_datadir is /usr/lib/luna on every architecture, as in
# LuneOS and luna-init; webOS.cmake would otherwise make it lib64.
#
# Run time: the daemon reads luna-init's defaults (/etc/palm/locale.txt,
# region.json, defaultPreferences.txt, /usr/palm/ext-timezones.json) and
# tzdata's zoneinfo, so it requires both. It keeps its preferences in
# /var/luna/preferences, which it creates itself. The recipe also pulls in
# sntp for network time; Fedora sets the clock with chrony, so nothing is
# required for that here. /etc/palm/defaultPreferences-platform.txt comes
# from luna-sysmgr-conf, which is not packaged; the daemon runs without it.
#
# The systemd unit is installed but not enabled: no preset enables it. An
# image that runs the card shell enables it next to ls-hubd.service.

%global commit 9f784570b476fcfd1dd070156d5a4dfef5fe743e
%global sha256 6b8f703ae369b3112e8f8c1c3c83487c2786bd94ee5f2a68695278c788f0fdb9
%global snapdate 20261107
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           luna-sysservice
Version:        4.4.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        System service for webOS: preferences, locale, time and wallpapers
License:        Apache-2.0
URL:            https://github.com/webOS-ports/luna-sysservice
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  luna-service2-rpm-macros
BuildRequires:  qt6-qtbase-devel
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(libxml-2.0)
BuildRequires:  pkgconfig(liburiparser)
BuildRequires:  pkgconfig(luna-service2)
BuildRequires:  pkgconfig(luna-service2++)
BuildRequires:  pkgconfig(nyx)
BuildRequires:  pkgconfig(pbnjson_c)
BuildRequires:  pkgconfig(pbnjson_cpp)
BuildRequires:  pkgconfig(PmLogLib)
BuildRequires:  pkgconfig(sqlite3)
BuildRequires:  pkgconfig(webosi18n)

Requires:       luna-init
Requires:       tzdata
%{?systemd_requires}

%description
LunaSysService is the webOS system service. On the system bus as
com.webos.service.systemservice it stores system preferences and serves
the locale, region, time, timezone, wallpaper, ringtone, OS and device
information that the card shell and applications read. As
com.webos.service.image it scales and converts images.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
export sbindir=%{_sbindir}
export webos_sysmgr_datadir=%{_prefix}/lib/luna
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5
%cmake_build

%install
%cmake_install
install -d %{buildroot}%{_datadir}/localization/%{name}
cp -pr resources %{buildroot}%{_datadir}/localization/%{name}/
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
%license LICENSE
%doc README.md
%{_sbindir}/LunaSysService
%dir %{_sysconfdir}/palm
%dir %{_sysconfdir}/palm/backup
%config(noreplace) %{_sysconfdir}/palm/backup/com.webos.service.systemservice.backupRegistration.json
%config(noreplace) %{_sysconfdir}/palm/sysservice-backupkeys.json
%config(noreplace) %{_sysconfdir}/palm/sysservice.conf
%{_datadir}/localization/%{name}/
%{_datadir}/luna-service2/api-permissions.d/com.webos.service.systemservice.api.json
%{_datadir}/luna-service2/client-permissions.d/com.webos.service.systemservice.perm.json
%{_datadir}/luna-service2/groups.d/com.webos.service.systemservice.groups.json
%{_datadir}/luna-service2/manifests.d/%{name}.manifest.json
%{_datadir}/luna-service2/roles.d/com.webos.service.systemservice.service.role.json
%{_datadir}/luna-service2/services.d/com.webos.service.systemservice.service
%{_unitdir}/%{name}.service

%changelog
* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 4.4.0^20261107git9f78457-1
- Package luna-sysservice, which provides com.webos.service.systemservice,
  with its system bus files and an unenabled systemd unit
