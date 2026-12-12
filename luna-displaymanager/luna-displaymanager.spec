# luna-displaymanager, the LuneOS display daemon, for the LuneOS card shell
# (Caspian, factory#101; packages#91). It registers com.palm.display,
# com.palm.ambientLightSensor and com.palm.SuspendBlocker, which the shell's
# brightness menu, OrientationHelper and lock screen call and which sleepd
# asks before it suspends. It runs the display state machine, backlight and
# ambient light, idle and lock timeouts and the power key.
#
# Source: webOS-ports/luna-displaymanager at the commit meta-webos-ports
# (branch wrynose) builds (meta-luneos/recipes-luneos/luna-displaymanager,
# PV 1.0.0+git). The repository has no tags, so this pins the commit.
#
# Built as meta-webos-ports builds it (webos_cmake_qt6, webos_system_bus,
# webos_systemd), against Qt 6 Core, Gui, Widgets and Sensors. It uses no
# private Qt API, so it does not pin the Qt version. It runs a
# QCoreApplication and needs no display server. sbindir is %%{_sbindir}
# (/usr/bin since Fedora merged sbin), so the role file's exeName matches
# where the daemon is; ls-hubd checks it. Upstream's unit tests run in
# %%check (the gtest binary, as ctest does not see it); they use
# stand-ins for the bus, nyx and luna-prefs.
#
# /etc/palm/luna.conf: upstream installs luna-sysmgr's settings file, which
# LunaSysMgrCommon's Settings class reads. It is shipped unchanged. It has
# no [Hardware] section. LunaSysMgrCommon takes the hardware type from
# [Hardware] Type in luna.conf, luna-platform.conf or luna-<device>.conf
# and defaults to "desktop". luna-sysmgr-conf sets Type=device in
# luna-platform.conf, as LuneOS does. Nothing requires it, so an image
# installs it. Without it this daemon runs in desktop mode: it holds a
# "display never off" request from the start, so the screen never blanks
# or locks on idle, and it ignores the ambient light sensor. It allows
# suspend only with the display off, so the device never suspends on idle
# either.
#
# Unit: upstream's files/systemd/luna-displaymanager.service, with ExecStart
# moved from /usr/sbin to %%{_sbindir}. It binds to nyx.target (nyx-lib)
# and wants luna-authmanager.service. It is not enabled by default. The
# recipe's postinst (ls-control scan-services and a restart) is left out:
# %%systemd_postun_with_restart restarts a running daemon on upgrade, and
# ls-hubd rereads its files when it starts.
#
# The recipe requires sleepd, com.webos.service.battery and
# luna-authmanager at run time. They are required here too: the daemon
# follows battery and charger state from batteryd, answers sleepd's suspend
# handshake, and asks luna-authmanager whether an unlock needs a passcode.
#
# Licence: Apache-2.0. Upstream has no licence file; the README and every
# source file grant Apache-2.0. The README is shipped as the licence text.

%global commit 1f42a7fa25454ddbcad99bff84985cc1eb0d49af
%global sha256 29776817db78c2c762a1d051e8ad32687daed242f758b58c2f820590d87aaa1b
%global snapdate 20261117
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           luna-displaymanager
Version:        1.0.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Display state, backlight and suspend blocking service for webOS
License:        Apache-2.0
URL:            https://github.com/webOS-ports/luna-displaymanager
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc-c++
BuildRequires:  gtest-devel
BuildRequires:  luna-service2-rpm-macros
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtsensors-devel
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gthread-2.0)
BuildRequires:  pkgconfig(json-c)
BuildRequires:  pkgconfig(LunaSysMgrCommon)
BuildRequires:  pkgconfig(luna-prefs)
BuildRequires:  pkgconfig(luna-service2)
BuildRequires:  pkgconfig(nyx)
BuildRequires:  pkgconfig(pbnjson_c)
BuildRequires:  pkgconfig(pbnjson_cpp)
BuildRequires:  pkgconfig(PmLogLib)

Requires:       com.webos.service.battery
Requires:       luna-authmanager
Requires:       sleepd
# The unit binds to nyx.target and needs ls-hubd.
Requires:       luna-service2%{?_isa}
Requires:       nyx-lib%{?_isa}
%{?systemd_requires}

%description
luna-displaymanager is the LuneOS display daemon. It runs the display state
machine (on, dimmed, off, locked, on a call, docked and suspended), sets the
backlight and keypad light, follows the ambient light sensor, applies the
idle and lock timeouts, handles the power key and the proximity sensor on
calls, and holds off suspend while the display is on. It is on the webOS
system bus as com.palm.display, com.palm.ambientLightSensor and
com.palm.SuspendBlocker. It also installs /etc/palm/luna.conf, the system
manager settings that LunaSysMgrCommon reads.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
export sbindir=%{_sbindir}
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
    -DBUILD_TESTING:BOOL=ON
%cmake_build

%install
%cmake_install

sed 's|^ExecStart=/usr/sbin/|ExecStart=%{_sbindir}/|' files/systemd/%{name}.service \
    > %{name}.service
install -Dpm0644 %{name}.service %{buildroot}%{_unitdir}/%{name}.service

# ls-hubd only reads bus files that a manifest lists.
%luna_service2_manifest

%check
# Upstream adds the test with add_test() but never calls enable_testing(),
# so ctest finds nothing. Run the gtest binary itself.
%{_vpath_builddir}/tests/displaymanager-tests

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun_with_restart %{name}.service

%files
%license README.md
%{_sbindir}/LunaDisplayManager
%dir %{_sysconfdir}/palm
%config(noreplace) %{_sysconfdir}/palm/luna.conf
%{_datadir}/luna-service2/api-permissions.d/%{name}.api.json
%{_datadir}/luna-service2/client-permissions.d/%{name}.perm.json
%{_datadir}/luna-service2/groups.d/%{name}.groups.json
%{_datadir}/luna-service2/manifests.d/%{name}.manifest.json
%{_datadir}/luna-service2/roles.d/%{name}.role.json
%{_datadir}/luna-service2/services.d/%{name}.service
%{_unitdir}/%{name}.service

%changelog
* Sat Dec 12 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.0^20261117git1f42a7f-1
- Package luna-displaymanager, which provides com.palm.display,
  com.palm.ambientLightSensor and com.palm.SuspendBlocker, with its system
  bus files, /etc/palm/luna.conf and an unenabled systemd unit
