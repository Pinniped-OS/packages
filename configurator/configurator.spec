# configurator (com.palm.configurator), which loads the db8 kinds and
# permissions that packages put in /etc/palm, for the LuneOS card shell
# (Caspian, factory#101; packages#95). db8 does not read those files
# itself. At boot, configurator-db8.service asks configurator to run, and
# configurator calls db8's putKind and putPermissions for each file.
# luna-next-cardshell ships two kinds and their permissions there.
#
# Source: webOS-ports/configurator at the commit meta-webos-ports (branch
# wrynose) builds (meta-luneos/recipes-webos-ose/configurator, PV
# 3.0.0-15). The fork's tags are LG's older submissions, so this pins the
# commit.
#
# Built as meta-webos-ports builds it (webos_cmake, webos_system_bus,
# webos_daemon, webos_systemd, WEBOS_TARGET_DISTRO luneos, first use not
# disabled). sbindir is %%{_sbindir} (/usr/bin since Fedora merged sbin),
# so the role file's exeName matches where the daemon is; ls-hubd checks
# it. ls-hubd starts the daemon when something calls com.palm.configurator
# (its services.d file is Type=dynamic), so it has no unit of its own.
# Upstream's unit tests run in %%check; they need no bus.
#
# Patch:
#   0001 stops BusClient.h defining MOJ_DEBUG. In db8's headers that macro
#        changes the layout of MojThreadMutex and every class holding one,
#        but db8's libraries are built without it, so the daemon and
#        libmojocore disagreed about those classes (GCC's LTO link warned
#        with -Wodr). Should go upstream.
#
# Units: meta-webos-ports' configurator-db8.service and its script, ported
# as Sources; each file's header says what changed. As the recipe does, the
# copies upstream installs to /etc/systemd/system are removed. The unit is
# not enabled by default.
#
# Tried in a container, with ls-hubd and db8's maindb started by hand and
# luna-next-cardshell's kinds and permissions in /etc/palm/db: the script
# made both kinds and their permissions and wrote a stamp for each file.
# Before it ran, db8 refused a put ("kind not registered"). After it, the
# shell's appId could put and find objects, a test permission file let a
# second appId read but not write, and a third appId was refused. A second
# run configured nothing and left the stamps alone.
#
# Not here:
#   - configurator-activity.service, which loads the activities in
#     /etc/palm/activities. It is bound to activitymanager.service, and
#     activitymanager is not packaged.
#   - The "filecache" type that configurator-db8.sh also asks for calls
#     com.palm.filecache, which is not packaged either. No package ships
#     /etc/palm/filecache_types, so there is nothing for it to do.

%global commit 33abef4f4e72436374750f1652c8a7caf2ad577c
%global sha256 0c32d5518a26c410a68d498b6617a5ae22c92684a1b61c84b4556299bc36075e
%global snapdate 20261104
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           configurator
Version:        3.0.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Loads the db8 kinds and permissions of webOS services and apps
License:        Apache-2.0
URL:            https://github.com/webOS-ports/configurator
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Source1:        configurator-db8.service
Source2:        configurator-db8.sh
Patch:          0001-BusClient-don-t-define-MOJ_DEBUG.patch

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc-c++
BuildRequires:  gtest-devel
BuildRequires:  luna-service2-rpm-macros
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(PmLogLib)
BuildRequires:  pkgconfig(db8)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(luna-service2)

# The unit needs db8's units and ls-hubd; the script needs luna-send
# (luna-service2) and logger (util-linux-core).
Requires:       db8%{?_isa}
Requires:       luna-service2%{?_isa}
Requires:       util-linux-core
%{?systemd_requires}

%description
Configurator is the webOS service com.palm.configurator. It reads the db8
kind and permission files that services and apps install under /etc/palm
and /usr/palm, and creates those kinds and permissions in db8, once for
each version of each file. This package has the daemon, its system bus
files, and configurator-db8.service, which runs it at boot.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
export sbindir=%{_sbindir}
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
    -DWEBOS_TARGET_DISTRO:STRING=luneos \
    -DBUILD_TESTING:BOOL=ON
%cmake_build

%install
%cmake_install

# The unit and its script are meta-webos-ports', from the Sources.
rm -r %{buildroot}%{_sysconfdir}/systemd
rmdir %{buildroot}%{_sysconfdir}
install -Dpm0644 %{SOURCE1} %{buildroot}%{_unitdir}/configurator-db8.service
install -Dpm0755 %{SOURCE2} %{buildroot}%{_libexecdir}/%{name}/configurator-db8.sh

# ls-hubd only reads bus files that a manifest lists.
%luna_service2_manifest

# Nothing may land outside /usr.
test "$(ls %{buildroot})" = "usr"

%check
%ctest

%post
%systemd_post configurator-db8.service

%preun
%systemd_preun configurator-db8.service

%postun
# A oneshot that has already run; nothing to restart.
%systemd_postun configurator-db8.service

%files
%license LICENSE
%doc README.md
%{_sbindir}/configurator
%{_libexecdir}/%{name}/
%{_datadir}/luna-service2/api-permissions.d/com.webos.service.configurator.api.json
%{_datadir}/luna-service2/client-permissions.d/com.webos.service.configurator.perm.json
%{_datadir}/luna-service2/groups.d/com.webos.service.configurator.groups.json
%{_datadir}/luna-service2/manifests.d/%{name}.manifest.json
%{_datadir}/luna-service2/roles.d/com.palm.configurator.role.json
%{_datadir}/luna-service2/services.d/com.palm.configurator.service
%{_unitdir}/configurator-db8.service

%changelog
* Sat Dec 12 2026 Pinniped OS <noreply@pinniped-os.invalid> - 3.0.0^20261104git33abef4-1
- Package configurator from the webOS-ports fork at 33abef4, with
  meta-webos-ports' configurator-db8.service (not enabled by default)
