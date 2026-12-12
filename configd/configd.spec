# configd, the webOS configuration service (com.webos.service.config), for
# the LuneOS card shell (Caspian, factory#101). Luna Surface Manager asks it
# for its output geometry and other com.webos.surfacemanager.* keys at start
# (packages#84).
#
# Source: LG's webosose/configd at submissions/27, the tag meta-webos-ports
# (branch wrynose) builds (meta-luneos/recipes-webos-ose/configd, WEBOS_VERSION
# 1.2.0-27). The recipe names the tag object, 1a21310; this pins the commit
# it points to. webOS-ports has no fork of it.
#
# Built as meta-webos-ports builds it (webos_cmake, webos_system_bus,
# webos_systemd), without the tests, which upstream leaves commented out.
# The recipe's DEPENDS lists gtest for them; the build uses none.
#
# Paths. webOS.cmake takes them from environment variables, and configd
# compiles several in:
#   - sbindir is %%{_sbindir} (/usr/bin since Fedora merged sbin), so the
#     role file's exeName matches where the daemon is; ls-hubd checks it.
#   - webos_runtimeinfodir is /run, as in luna-service2, for configd.pid.
#   - The layers are read from /etc/configd (configd-data ships them), its
#     own settings from /etc/palm/configd.json and its JSON schemas from
#     /etc/palm/schemas/configd.
#   - The merged configuration is cached in /var/preferences/configd_db.json.
#     configd creates the directory itself when it writes the cache.
#
# The cache answers getConfigs, so a layer file that changes after the
# first boot is served stale until /var/preferences/configd_db.json is
# removed. LuneOS's device-config generator deletes it when it rewrites the
# geometry.
#
# Left out: the upstart job (/etc/init/configd.conf), which systemd does not
# read.
#
# Added here: configd.service, from meta-webos-ports and changed for Fedora
# (see the header of that file), not enabled by default.

%global commit 99873ce1395fa8e1b4dc0d6792192dc78547434a
%global sha256 3b62967f1f68f515ad4e2f903b14a1c0317255a4d0690c61dc5c153ca747950a
%global snapdate 20250116
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           configd
Version:        1.2.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Configuration service for webOS
License:        Apache-2.0
URL:            https://github.com/webosose/configd
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Source1:        configd.service

BuildRequires:  boost-devel
BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  luna-service2-rpm-macros
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(luna-service2)
BuildRequires:  pkgconfig(luna-service2++)
BuildRequires:  pkgconfig(pbnjson_c)
BuildRequires:  pkgconfig(pbnjson_cpp)
BuildRequires:  pkgconfig(PmLogLib)

# The layers configd reads: layers.json and the base layer.
Requires:       configd-data
Requires:       %{name}-libs%{?_isa} = %{version}-%{release}

%{?systemd_requires}

%description
configd (com.webos.service.config) serves configuration to other webOS
services over the webOS system bus. It merges JSON layers from
/etc/configd, selected by priority and by conditions such as the device
name, and answers getConfigs and setConfigs. configd-tool inspects and
compares its databases.

%package libs
Summary:        Client library for the webOS configuration service

%description libs
libconfigd, a small C library for clients of configd.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}-libs%{?_isa} = %{version}-%{release}

%description devel
The header and pkg-config file for building clients against libconfigd.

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
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5
%cmake_build

%install
%cmake_install
rm -r %{buildroot}%{_sysconfdir}/init
sed 's|@SBINDIR@|%{_sbindir}|' %{SOURCE1} > configd.service
install -Dpm0644 configd.service %{buildroot}%{_unitdir}/configd.service
# ls-hubd only reads bus files that a manifest lists.
%luna_service2_manifest

# Nothing may land outside /usr and /etc.
test "$(ls %{buildroot})" = "$(printf 'etc\nusr')"

%post
%systemd_post configd.service

%preun
%systemd_preun configd.service

%postun
%systemd_postun_with_restart configd.service

%files
%license LICENSE
%doc README.md
%{_bindir}/configd-tool
%{_sbindir}/configd
%config(noreplace) %{_sysconfdir}/palm/configd.json
%{_sysconfdir}/palm/schemas/configd/
%{_datadir}/luna-service2/api-permissions.d/com.webos.service.config.api.json
%{_datadir}/luna-service2/client-permissions.d/com.webos.service.config.perm.json
%{_datadir}/luna-service2/groups.d/com.webos.service.config.groups.json
%{_datadir}/luna-service2/manifests.d/%{name}.manifest.json
%{_datadir}/luna-service2/roles.d/com.webos.service.config.role.json
%{_datadir}/luna-service2/services.d/com.webos.service.config.service
%{_unitdir}/configd.service

%files libs
%license LICENSE
%{_libdir}/libconfigd.so.1{,.*}

%files devel
%{_includedir}/libconfigd.h
%{_libdir}/libconfigd.so
%{_libdir}/pkgconfig/libconfigd.pc

%changelog
* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.2.0^20250116git99873ce-1
- Package configd, the webOS configuration service, with its system bus
  files and an unenabled systemd unit
