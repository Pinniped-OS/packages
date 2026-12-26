# webos-telephonyd, the LuneOS telephony daemon, for the LuneOS card shell
# (Caspian, factory#101; packages#85). It registers com.palm.telephony,
# com.webos.service.telephony and com.palm.wan on the webOS system bus and
# answers them from oFono over D-Bus. The card shell's status bar (carrier,
# signal, SIM state), airplane mode switch and SIM prompts read it; without
# it they wait for a service that never comes.
#
# Source: webOS-ports/webos-telephonyd at the commit meta-webos-ports (branch
# wrynose) builds (meta-luneos/recipes-luneos/webos-telephonyd, PV 0.1.0-1).
# The repository has no tags, so this pins the commit.
#
# Built as meta-webos-ports builds it (webos_cmake, webos_system_bus,
# webos_systemd), with upstream's unit tests run in %%check.
#
# Paths: sbindir is %%{_sbindir} (/usr/bin since Fedora merged sbin), so the
# role file's exeName matches where the daemon is; ls-hubd checks it. The
# upstream unit hardcodes /usr/sbin, so its ExecStart is rewritten.
#
# The recipe installs the db8 kinds and permissions for SMS and MMS
# messages and the activities that send them; so does %%install. The
# activities are for activitymanager, which is not packaged, so nothing
# reads them yet.
#
# oFono and mmsd-tng are what the daemon talks to. The recipe only
# recommends them, and so does this: the daemon starts without them and
# waits for oFono to appear on D-Bus. Fedora has no mmsd-tng, so MMS does
# not work.
#
# Licence: every source file carries the Apache-2.0 header; upstream ships
# no licence text to install.
#
# The systemd unit is installed but not enabled: no preset enables it. An
# image that runs the card shell enables it next to ls-hubd.service.

%global commit cd514f45ede4dad2456160c0955d73ea20faf70c
%global sha256 d2eb78fe486b10d7704830ee0f4565aac395b5d0314177b93a8b9c46cb475425
%global snapdate 20261220
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           webos-telephonyd
Version:        0.1.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Telephony daemon for webOS, on top of oFono
License:        Apache-2.0
URL:            https://github.com/webOS-ports/webos-telephonyd
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc
BuildRequires:  luna-service2-rpm-macros
BuildRequires:  systemd-rpm-macros
BuildRequires:  /usr/bin/gdbus-codegen
BuildRequires:  pkgconfig(gdk-pixbuf-2.0)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(gio-unix-2.0)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gobject-2.0)
BuildRequires:  pkgconfig(luna-prefs)
BuildRequires:  pkgconfig(luna-service2)
BuildRequires:  pkgconfig(pbnjson_c)
# The tests run a fake oFono on a private bus.
BuildRequires:  dbus-daemon

Recommends:     ofono
%{?systemd_requires}

%description
webos-telephonyd is the telephony service of LuneOS. It is on the webOS
system bus as com.palm.telephony, com.webos.service.telephony and
com.palm.wan, and answers from oFono: network and SIM state, signal
strength, airplane mode, mobile data, SMS and SIM toolkit.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
export sbindir=%{_sbindir}
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
    -DWITH_TESTS:BOOL=ON
%cmake_build

%install
%cmake_install
%luna_service2_manifest
install -Dpm0644 -t %{buildroot}%{_sysconfdir}/palm/db/kinds files/db8/kinds/*
install -Dpm0644 -t %{buildroot}%{_sysconfdir}/palm/db/permissions files/db8/permissions/*
install -Dpm0644 -t %{buildroot}%{_sysconfdir}/palm/activities/com.palm.telephony \
    files/activities/com.palm.telephony/*
sed 's|^ExecStart=/usr/sbin/|ExecStart=%{_sbindir}/|' files/systemd/%{name}.service \
    > %{name}.service
install -Dpm0644 %{name}.service %{buildroot}%{_unitdir}/%{name}.service

%check
%ctest

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun_with_restart %{name}.service

%files
%doc README.md
%{_sbindir}/webos-telephonyd
%dir %{_sysconfdir}/palm
%dir %{_sysconfdir}/palm/db
%dir %{_sysconfdir}/palm/db/kinds
%dir %{_sysconfdir}/palm/db/permissions
%dir %{_sysconfdir}/palm/activities
%dir %{_sysconfdir}/palm/activities/com.palm.telephony
%config(noreplace) %{_sysconfdir}/palm/db/kinds/com.palm.mmsmessage
%config(noreplace) %{_sysconfdir}/palm/db/kinds/com.palm.smsmessage
%config(noreplace) %{_sysconfdir}/palm/db/permissions/com.palm.mmsmessage
%config(noreplace) %{_sysconfdir}/palm/db/permissions/com.palm.smsmessage
%config(noreplace) %{_sysconfdir}/palm/activities/com.palm.telephony/outgoing-mms.json
%config(noreplace) %{_sysconfdir}/palm/activities/com.palm.telephony/outgoing-sms.json
%{_datadir}/luna-service2/api-permissions.d/%{name}.api.json
%{_datadir}/luna-service2/client-permissions.d/%{name}.perm.json
%{_datadir}/luna-service2/groups.d/%{name}.groups.json
%{_datadir}/luna-service2/manifests.d/%{name}.manifest.json
%{_datadir}/luna-service2/roles.d/%{name}.role.json
%{_datadir}/luna-service2/services.d/%{name}.service
%{_unitdir}/%{name}.service

%changelog
* Sat Dec 26 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0.1.0^20261220gitcd514f4-1
- Package webos-telephonyd, which provides com.palm.telephony,
  com.webos.service.telephony and com.palm.wan, with its system bus files
  and an unenabled systemd unit
