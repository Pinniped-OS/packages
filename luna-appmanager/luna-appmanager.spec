# luna-appmanager, the LuneOS application manager, for Caspian (factory#101).
# Its LunaAppManager daemon also runs the boot manager,
# org.webosports.bootmgr, which the card shell waits for before it loads
# (packages#83).
#
# Source: webOS-ports/luna-appmanager at the commit meta-webos-ports (branch
# wrynose) builds (meta-luneos/recipes-luneos/luna-appmanager, PV
# 1.0.0-24+git). The repository has no tags, so this pins the commit.
#
# Built as meta-webos-ports builds it (webos_cmake_qt6, webos_system_bus,
# webos_systemd). The recipe's DEPENDS also lists freetype and qtdeclarative;
# the build uses neither.
#
# Paths: sbindir is %%{_sbindir} (/usr/bin since Fedora merged sbin), so the
# role file's exeName matches where the daemon is; ls-hubd checks it. The
# upstream unit hardcodes /usr/sbin, so its ExecStart is rewritten.
#
# Boot states. The boot manager answers luna://org.webosports.bootmgr/getStatus
# with "startup" until both com.webos.surfacemanager.cardshell (the card
# shell) and com.palm.webappmanager (WebAppMgr) are on the bus. Then it goes
# to "firstuse", or to "normal" when /var/luna/preferences/ran-firstuse and
# first-use-profile-created both exist. The card shell loads on any answer,
# but has no state (gestures and the system menu off) until "firstuse" or
# "normal". The services it calls in those states (WebAppMgr, SAM, display,
# accounts, configurator, db8) are not packaged yet.
#
# The systemd unit is installed but not enabled: no preset enables it. An
# image that runs the card shell enables it next to ls-hubd.service and
# surface-manager.service.
#
# Changed here: app-install, a no-op script that LunaAppManager runs at
# start, is installed 0755 rather than upstream's 0744.
#
# Added here: a tmpfiles.d entry for /var/luna/preferences, which the boot
# manager watches for first use's markers.
#
# Left out: service/com.palm.appinstaller.pubsub (CMake does not install it
# and the pubsub service is not packaged), and the doxygen docs.
#
# Licence: Apache-2.0. The README grants it for all content "except
# otherwise noted", and the source headers say Apache-2.0. There is no
# licence file, so the README is shipped as the licence text.

%global commit 53043eebbb1d1cd8fc1231a3d8b0195125707551
%global sha256 9c7cd1cb8703a5a6cbe10cc0baee3fa440adb64c2498cba5ebe275c00c9b9a0f
%global snapdate 20261202
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           luna-appmanager
Version:        1.0.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        LuneOS application manager and boot manager
License:        Apache-2.0
URL:            https://github.com/webOS-ports/luna-appmanager
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Source1:        luna-appmanager.conf

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  luna-service2-rpm-macros
BuildRequires:  qt6-qtbase-devel
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gthread-2.0)
BuildRequires:  pkgconfig(json-c)
BuildRequires:  pkgconfig(luna-prefs)
BuildRequires:  pkgconfig(luna-service2)
BuildRequires:  pkgconfig(LunaSysMgrCommon)
BuildRequires:  pkgconfig(nyx)
BuildRequires:  pkgconfig(openssl)
BuildRequires:  pkgconfig(pbnjson_c)
BuildRequires:  pkgconfig(pbnjson_cpp)
BuildRequires:  pkgconfig(PmLogLib)
BuildRequires:  pkgconfig(rolegen)
BuildRequires:  pkgconfig(serviceinstaller)
BuildRequires:  pkgconfig(sqlite3)

%{?systemd_requires}

%description
LunaAppManager keeps the list of installed LuneOS applications, their
launch points and the handlers for MIME types and URLs, installs and
removes application packages, and launches applications through the
application manager service. It also runs the LuneOS boot manager, which
tells the card shell whether the device is starting up, in first use or
in normal operation.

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
%luna_service2_manifest
sed 's|^ExecStart=/usr/sbin/|ExecStart=%{_sbindir}/|' files/systemd/%{name}.service \
    > %{name}.service
install -Dpm0644 %{name}.service %{buildroot}%{_unitdir}/%{name}.service
install -Dpm0644 %{SOURCE1} %{buildroot}%{_tmpfilesdir}/%{name}.conf
install -d %{buildroot}%{_localstatedir}/luna/preferences
# Upstream installs this no-op script 0744; make it a normal executable.
chmod 0755 %{buildroot}%{_sbindir}/app-install

%check
%ctest

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun_with_restart %{name}.service

%files
%license README.md
%{_sbindir}/LunaAppManager
%{_sbindir}/app-install
%{_datadir}/luna-service2/api-permissions.d/%{name}.api.json
%{_datadir}/luna-service2/groups.d/%{name}.groups.json
%{_datadir}/luna-service2/manifests.d/%{name}.manifest.json
%{_datadir}/luna-service2/client-permissions.d/%{name}.perm.json
%{_datadir}/luna-service2/roles.d/%{name}.role.json
%{_datadir}/luna-service2/services.d/%{name}.service
%{_unitdir}/%{name}.service
%{_tmpfilesdir}/%{name}.conf
%ghost %dir %{_localstatedir}/luna
%ghost %dir %{_localstatedir}/luna/preferences

%changelog
* Wed Dec 09 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.0^20261202git53043ee-1
- Package luna-appmanager, which provides the org.webosports.bootmgr boot
  manager, with its system bus files and an unenabled systemd unit
