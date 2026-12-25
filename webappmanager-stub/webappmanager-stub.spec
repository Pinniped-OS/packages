# webappmanager-stub, a stand-in for the webOS web app manager, for the
# LuneOS card shell (Caspian, factory#101; packages#86).
#
# LuneOS's boot manager (luna-appmanager) answers "startup" until both the
# card shell and com.palm.webappmanager are on the system bus, and the card
# shell has no gestures or system menu until it answers something else. The
# real web app manager (WAM) runs web apps on LuneOS's patched Chromium,
# which is not packaged. This package registers the name instead, so the
# shell comes up without web apps:
# - listRunningApps answers with an empty list, which is what the boot
#   manager asks first;
# - launchApp, launchUrl, relaunch, killApp, closeByProcessId and pauseApp
#   answer returnValue false with an error text;
# - closeAllApps answers returnValue true.
#
# The source is this repository's own (webappmanager-stub.c, MIT). The bus
# files follow WAM's (webOS-ports/wam, files/sysbus): the same service name
# and the same webapplication.management group, with the two methods
# LunaAppManager calls that WAM's file doesn't list (launchUrl, relaunch).
# The client permissions give that group to the card shell, as WAM's file
# does, and to LunaAppManager's com.palm.applicationManager-webappmgr name.
#
# It conflicts with wam, the package name LuneOS uses, so the two can never
# both own the bus name.
#
# The systemd unit is installed but not enabled: no preset enables it. An
# image that runs the card shell without WAM enables it next to
# luna-appmanager.service.

Name:           webappmanager-stub
Version:        1.0
Release:        1%{?dist}
Summary:        Stand-in for the webOS web app manager
License:        MIT
URL:            https://github.com/Pinniped-OS/packages
Source0:        webappmanager-stub.c
Source1:        webappmanager-stub.role.json
Source2:        webappmanager-stub.ls2-service
Source3:        webappmanager-stub.api.json
Source4:        webappmanager-stub.groups.json
Source5:        webappmanager-stub.perm.json
Source6:        webappmanager-stub.service
Source7:        LICENSE

BuildRequires:  gcc
BuildRequires:  luna-service2-rpm-macros
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(luna-service2)

%{?systemd_requires}
Requires:       luna-service2

Provides:       webappmanager = %{version}-%{release}
Conflicts:      wam

%description
Registers com.palm.webappmanager on the webOS system bus on a system
without the web app manager. The LuneOS boot manager waits for that name
before it lets the card shell leave its startup state. The stand-in reports
that no web app is running and refuses to launch any.

%prep
cp -p %{SOURCE0} %{SOURCE7} .

%build
%{__cc} %{build_cflags} -Wall -Wextra -o %{name} %{name}.c %{build_ldflags} \
    $(pkg-config --cflags --libs glib-2.0 luna-service2)
for f in %{SOURCE1} %{SOURCE2} %{SOURCE6}; do
    sed 's|@BINDIR@|%{_bindir}|' "${f}" > "$(basename "${f}")"
done

%install
install -Dpm0755 %{name} %{buildroot}%{_bindir}/%{name}
ls2=%{buildroot}%{_datadir}/luna-service2
install -Dpm0644 %{name}.role.json ${ls2}/roles.d/%{name}.role.json
install -Dpm0644 %{name}.ls2-service ${ls2}/services.d/%{name}.service
install -Dpm0644 %{SOURCE3} ${ls2}/api-permissions.d/%{name}.api.json
install -Dpm0644 %{SOURCE4} ${ls2}/groups.d/%{name}.groups.json
install -Dpm0644 %{SOURCE5} ${ls2}/client-permissions.d/%{name}.perm.json
install -Dpm0644 %{name}.service %{buildroot}%{_unitdir}/%{name}.service
%luna_service2_manifest

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun_with_restart %{name}.service

%files
%license LICENSE
%{_bindir}/%{name}
%{_datadir}/luna-service2/api-permissions.d/%{name}.api.json
%{_datadir}/luna-service2/client-permissions.d/%{name}.perm.json
%{_datadir}/luna-service2/groups.d/%{name}.groups.json
%{_datadir}/luna-service2/manifests.d/%{name}.manifest.json
%{_datadir}/luna-service2/roles.d/%{name}.role.json
%{_datadir}/luna-service2/services.d/%{name}.service
%{_unitdir}/%{name}.service

%changelog
* Fri Dec 25 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0-1
- Add a stand-in for com.palm.webappmanager, so the LuneOS boot manager
  leaves its startup state on a system without the web app manager
