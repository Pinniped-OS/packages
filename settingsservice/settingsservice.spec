# SettingsService, the webOS settings service (com.webos.settingsservice),
# for the LuneOS card shell (Caspian, factory#101). Luna Surface Manager
# subscribes to it for the locale at start (packages#84).
#
# Source: LG's webosose/settingsservice at submissions/22, the tag
# meta-webos-ports (branch wrynose) builds (meta-luneos/recipes-webos-ose/
# settingsservice, WEBOS_VERSION 1.0.22-22). The recipe names the tag
# object, 176fed1; this pins the commit it points to. webOS-ports has no
# fork of it.
#
# Built as meta-webos-ports builds it (webos_cmake, webos_system_bus,
# webos_systemd). The recipe's DEPENDS also lists glibmm and boost; the
# build uses only a header-only part of Boost.
#
# db8. SettingsService keeps the settings in db8 and talks to it over the
# system bus, so it needs db8 only at run time: Requires: db8, and the unit
# requires db8.service. db8 is packaged in packages#87. Until that is in,
# this package builds but does not install.
#
# Paths: sbindir is %%{_sbindir} (/usr/bin since Fedora merged sbin), so the
# role file's exeName matches where the daemon is; ls-hubd checks it. The
# defaults it loads are in /etc/palm (settingsservice-conf ships them), its
# db8 kinds and permissions in /etc/palm/settings and /etc/palm/db.
#
# Patches:
#   0002, 0003 are from meta-webos-ports (Upstream-Status: Pending upstream):
#        0002 moves the service from the old luna.internal group to
#        service.monitor, as luna-service2 renamed it; 0003 adds a
#        settings.private.query group for getSystemSettingsPriv.
#        meta-webos-ports' 0001 only fixes paths under service/, which the
#        recipe deletes and so does this spec, so it is not carried.
#   0004 builds against libbson 2, the only libbson in Fedora 45. Not for
#        upstream as is (see its header).
#
# Changed here: the unit is Type=simple, not notify, and runs SettingsService
# directly (see the header of settings-service.service).
#
# Left out: settings-service-recovery.service, which only writes a
# /tmp/settingsservice_ready flag that nothing in this repository reads, and
# the upstart jobs, which this build does not install (webos_build_daemon
# installs them only for upstart).
#
# Added here: a tmpfiles.d entry for /var/luna/preferences.

%global commit d914394eeb8882a6a4c7a86872ecfa9b2af3be1b
%global sha256 29aad7cab7a9e464a38a323d305b3e168e5751193c7577b77a0c9f3cbc4d378f
%global snapdate 20240917
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           settingsservice
Version:        1.0.22^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Settings service for webOS
License:        Apache-2.0
URL:            https://github.com/webosose/settingsservice
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Source1:        settings-service.service
Source2:        settingsservice.conf
Patch:          0002-com.webos.settingsservice-Change-luna.internal-to-se.patch
Patch:          0003-sysbus-add-a-settings.private.query-group-for-getSys.patch
Patch:          0004-build-against-libbson-2.patch

BuildRequires:  boost-devel
BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc-c++
BuildRequires:  luna-service2-rpm-macros
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(bson2)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gthread-2.0)
BuildRequires:  pkgconfig(luna-service2)
BuildRequires:  pkgconfig(openssl)
BuildRequires:  pkgconfig(pbnjson_c)
BuildRequires:  pkgconfig(pbnjson_cpp)
BuildRequires:  pkgconfig(PmLogLib)

# The settings are stored in db8, over the system bus.
Requires:       db8
# The defaults, descriptions and allow list that SettingsService loads.
Requires:       settingsservice-conf

%{?systemd_requires}

%description
SettingsService (com.webos.settingsservice) keeps the system settings of
webOS, such as the locale, sound and display settings, in db8 and serves
them over the webOS system bus with getSystemSettings and
setSystemSettings, with change notifications for subscribers.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}
# As meta-webos-ports does: the legacy role and service files here would
# duplicate the ones in files/sysbus.
rm -r service

%build
# webOS.cmake takes its install paths from these environment variables.
export sbindir=%{_sbindir}
# SettingsServiceCore is an internal library, linked into the daemon.
# Fedora's %%cmake builds shared libraries, which would leave it uninstalled.
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
    -DBUILD_SHARED_LIBS:BOOL=OFF
%cmake_build

%install
%cmake_install
sed 's|@SBINDIR@|%{_sbindir}|' %{SOURCE1} > settings-service.service
install -Dpm0644 settings-service.service %{buildroot}%{_unitdir}/settings-service.service
install -Dpm0644 %{SOURCE2} %{buildroot}%{_tmpfilesdir}/%{name}.conf
install -d %{buildroot}%{_localstatedir}/luna/preferences
# ls-hubd only reads bus files that a manifest lists.
%luna_service2_manifest

%post
%systemd_post settings-service.service

%preun
%systemd_preun settings-service.service

%postun
%systemd_postun_with_restart settings-service.service

%files
%license LICENSE
%doc README.md
%{_sbindir}/SettingsService
%dir %{_sysconfdir}/palm/settings
%{_sysconfdir}/palm/settings/kinds/
%{_sysconfdir}/palm/settings/permissions/
# db8 loads these kinds and permissions too; the directories are shared.
%dir %{_sysconfdir}/palm/db
%dir %{_sysconfdir}/palm/db/kinds
%dir %{_sysconfdir}/palm/db/permissions
%{_sysconfdir}/palm/db/kinds/com.webos.settings*
%{_sysconfdir}/palm/db/permissions/com.webos.settings*
%{_datadir}/luna-service2/api-permissions.d/com.webos.settingsservice.api.json
%{_datadir}/luna-service2/client-permissions.d/com.webos.settingsservice.perm.json
%{_datadir}/luna-service2/groups.d/com.webos.settingsservice.groups.json
%{_datadir}/luna-service2/manifests.d/%{name}.manifest.json
%{_datadir}/luna-service2/roles.d/com.webos.settingsservice.role.json
%{_datadir}/luna-service2/services.d/com.webos.settingsservice.service
%{_unitdir}/settings-service.service
%{_tmpfilesdir}/%{name}.conf
%ghost %dir %{_localstatedir}/luna
%ghost %dir %{_localstatedir}/luna/preferences

%changelog
* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.22^20240917gitd914394-1
- Package SettingsService, the webOS settings service, with its system bus
  files and an unenabled systemd unit
