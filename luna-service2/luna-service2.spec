# luna-service2, the webOS system bus (library, ls-hubd hub and tools), for
# the LuneOS card shell (Caspian, factory#101).
#
# Source: webOS-ports/luna-service2, branch webOS-ports/webOS-OSE. Pinned to
# ad17165, the branch head. meta-webos-ports (branch wrynose) builds e83cfeb,
# the commit before it; ad17165 only adds a webOS-ports fix for a hub assert
# when a proxied client leaves the client table twice.
#
# Built as meta-webos-ports builds it:
#   - WEBOS_TARGET_MACHINE_IMPL=hardware: ls-hubd tells systemd it is ready
#     (sd_notify) and ls-hubd, ls-monitor, luna-send and ls-control are
#     root-only (0700), as on LuneOS.
#   - No WEBOS_DISTRO_PRERELEASE, so no pre-release checks, and
#     SECURITY_HACKS_ENABLED=OFF, so no name can skip the permission checks.
#   - No LTTng, no tests, no docs.
#
# Paths. The webOS CMake modules take every path from an environment
# variable, and luna-service2 compiles several into its binaries and role
# files, so they are set once in %%build:
#   - sbindir is %%{_sbindir} (/usr/bin since Fedora merged sbin). The hub
#     matches a client's real executable against the role's exeName, so the
#     roles, MonitorExePath and the setcpushares-ls2 ExecPrefix (from
#     cpushareholder-stub) must name the real path.
#   - webos_runtimeinfodir is /run, not /var/run: the hub socket is in
#     /run/luna-service2 and its pid files in /run/ls2. ls-hubd creates both.
#   - The read-only system bus files stay in /usr/share/luna-service2
#     (roles.d, services.d, api-permissions.d, client-permissions.d,
#     groups.d, manifests.d, containers.d, proxy-agents.d), which is upstream's
#     layout and already under %%{_datadir}. This package owns them all.
#   - The writable ones stay in /var/luna-service2 and /var/luna-service2-dev,
#     created by a tmpfiles.d entry because /var starts empty on bootc.
#   - The hub's JSON schemas stay in /etc/palm/schemas/luna-service2, the
#     path upstream installs to and compiles in. Only a pre-release build
#     (LS_VALIDATE_CONF) reads them; they are shipped as upstream ships them.
#   - The empty legacy /usr/share/dbus-1 directories that upstream creates are
#     not shipped: Fedora's dbus owns them and nothing here uses them.
#
# Manifests. ls-hubd only reads the files that a manifest in manifests.d
# lists. Yocto writes one per package (webos_configure_manifest); here the
# luna-service2-rpm-macros subpackage has %%luna_service2_manifest, which does
# the same for an RPM buildroot. Every package with system bus files should
# BuildRequire it and call it at the end of %%install.
#
# Added here: ls-hubd.service, from meta-webos-ports and changed for Fedora
# (see the header of that file), not enabled by default.

%global commit ad1716577080830793e3f99fe22f321db284d2c1
%global sha256 f4165b9d68c436d72fe6923fbe93f5aa01aa94fe8cdb2d1b695f8ccf3d84ea91
%global snapdate 20261205
%global shortcommit %(c=%{commit}; echo ${c:0:7})

%global sysbusdir %{_datadir}/luna-service2

Name:           luna-service2
Version:        3.21.2^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        webOS system bus library, hub and tools
License:        Apache-2.0
URL:            https://github.com/webOS-ports/luna-service2
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Source1:        ls-hubd.service
Source2:        luna-service2.conf
Source3:        luna-service2-manifest
Source4:        macros.luna-service2

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(libsystemd)
BuildRequires:  pkgconfig(pbnjson_c)
BuildRequires:  pkgconfig(pbnjson_cpp)
BuildRequires:  pkgconfig(PmLogLib)
BuildRequires:  systemd-rpm-macros

# ls-hubd starts on-demand services through setcpushares-ls2.
Requires:       cpushareholder-stub
# The permissions and containers of the webOS OSE components (ares-cli, the
# web app manager, the QML runner). The hub runs without them, and a hard
# Requires would make a loop CI's build plan can't order: security-conf
# BuildRequires luna-service2-rpm-macros. Images that want it install it.
Recommends:     luna-service2-security-conf
%{?systemd_requires}

%description
luna-service2 (LS2) is the webOS system bus. It has a C library
(libluna-service2), a C++ library (libluna-service2++), the ls-hubd hub
that routes messages between services and checks their roles and
permissions, and the tools luna-send, luna-send-pub, ls-monitor and
ls-control.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       %{name}-rpm-macros = %{version}-%{release}

%description devel
Headers and pkg-config files (luna-service2, luna-service2++) for building
against luna-service2.

%package rpm-macros
Summary:        RPM macros for packages with webOS system bus files
BuildArch:      noarch

%description rpm-macros
The luna_service2_manifest RPM macro, which writes the manifest that
ls-hubd needs to find a package's role, service, permission and groups
files.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
export libdir=%{_libdir}
export sbindir=%{_sbindir}
export webos_pkgconfigdir=%{_libdir}/pkgconfig
export webos_runtimeinfodir=/run
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
    -DWEBOS_TARGET_MACHINE_IMPL:STRING=hardware \
    -DSECURITY_HACKS_ENABLED:BOOL=OFF
%cmake_build

%install
%cmake_install
rm -r %{buildroot}%{_datadir}/dbus-1

sed 's|@SBINDIR@|%{_sbindir}|' %{SOURCE1} > ls-hubd.service
install -Dpm0644 ls-hubd.service %{buildroot}%{_unitdir}/ls-hubd.service
install -Dpm0644 %{SOURCE2} %{buildroot}%{_tmpfilesdir}/luna-service2.conf

sed -e 's|@SYSBUS_DATADIR@|%{sysbusdir}|' \
    -e 's|@SYSBUS_LEGACYDIR@|%{_datadir}/ls2|' \
    %{SOURCE3} > luna-service2-manifest
install -Dpm0755 luna-service2-manifest \
    %{buildroot}%{_rpmconfigdir}/luna-service2-manifest
install -Dpm0644 %{SOURCE4} %{buildroot}%{_rpmmacrodir}/macros.luna-service2

# The directories other packages install into.
for d in api-permissions.d client-permissions.d containers.d groups.d \
         manifests.d proxy-agents.d roles.d services.d; do
    install -d %{buildroot}%{sysbusdir}/$d
done

# The writable directories, created at boot by luna-service2.conf.
for v in %{_localstatedir}/luna-service2 %{_localstatedir}/luna-service2-dev; do
    for d in api-permissions.d client-permissions.d manifests.d roles.d \
             services.d; do
        install -d %{buildroot}$v/$d
    done
done

%{buildroot}%{_rpmconfigdir}/luna-service2-manifest %{buildroot} %{name}

%post
%systemd_post ls-hubd.service

%preun
%systemd_preun ls-hubd.service

%postun
%systemd_postun_with_restart ls-hubd.service

%files
%license LICENSE
%doc README.md
%{_bindir}/luna-send
%{_bindir}/luna-send-pub
%{_sbindir}/ls-control
%{_sbindir}/ls-hubd
%{_sbindir}/ls-monitor
%{_libdir}/libluna-service2.so.3{,.*}
%{_libdir}/libluna-service2++.so.3{,.*}
%dir %{_sysconfdir}/luna-service2
%config(noreplace) %{_sysconfdir}/luna-service2/ls-hubd.conf
%config(noreplace) %{_sysconfdir}/pmlog.d/ls-hub.conf
%dir %{_sysconfdir}/palm
%dir %{_sysconfdir}/palm/schemas
%{_sysconfdir}/palm/schemas/luna-service2/
%dir %{sysbusdir}
%dir %{sysbusdir}/api-permissions.d
%dir %{sysbusdir}/client-permissions.d
%dir %{sysbusdir}/containers.d
%dir %{sysbusdir}/groups.d
%dir %{sysbusdir}/manifests.d
%dir %{sysbusdir}/proxy-agents.d
%dir %{sysbusdir}/roles.d
%dir %{sysbusdir}/services.d
%{sysbusdir}/api-permissions.d/com.webos.service.bus.api.json
%{sysbusdir}/api-permissions.d/luna-service2.api.json
%{sysbusdir}/client-permissions.d/luna-service2.perm.json
%{sysbusdir}/groups.d/com.webos.service.bus.groups.json
%{sysbusdir}/groups.d/luna-service2.groups.json
%{sysbusdir}/manifests.d/luna-service2.manifest.json
%{sysbusdir}/roles.d/com.webos.lunasend.role.json
%{sysbusdir}/roles.d/com.webos.lunasendpub.role.json
%{sysbusdir}/roles.d/ls-monitor.role.json
%{_unitdir}/ls-hubd.service
%{_tmpfilesdir}/luna-service2.conf
%ghost %dir %{_localstatedir}/luna-service2
%ghost %dir %{_localstatedir}/luna-service2/*.d
%ghost %dir %{_localstatedir}/luna-service2-dev
%ghost %dir %{_localstatedir}/luna-service2-dev/*.d

%files devel
%{_includedir}/luna-service2/
%{_includedir}/luna-service2++/
%{_libdir}/libluna-service2.so
%{_libdir}/libluna-service2++.so
%{_libdir}/pkgconfig/luna-service2.pc
%{_libdir}/pkgconfig/luna-service2++.pc

%files rpm-macros
%license LICENSE
%{_rpmconfigdir}/luna-service2-manifest
%{_rpmmacrodir}/macros.luna-service2

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 3.21.2^20261205gitad17165-1
- Package luna-service2 3.21.2 from the webOS-ports/webOS-OSE branch, with
  an ls-hubd systemd unit and the %%luna_service2_manifest macro
