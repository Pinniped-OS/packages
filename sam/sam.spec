# sam, the webOS System and Application Manager, for the LuneOS card shell
# (Caspian, factory#101; packages#86). It is
# com.webos.service.applicationManager (and com.webos.applicationManager,
# com.webos.service.applicationmanager): the card shell's launcher asks it
# for the installed applications and launch points (listApps,
# listLaunchPoints, getAppInfo) and launches applications through it, and
# LuneOS's boot manager (luna-appmanager) starts its boot-time applications
# through it.
#
# Source: webOS-ports/sam at the commit meta-webos-ports (branch wrynose)
# builds (meta-luneos/recipes-webos-ose/sam, PV 2.0.0-81). The fork has no
# tags, so this pins the commit.
#
# Built as meta-webos-ports builds it (webos_cmake, webos_daemon,
# webos_system_bus, webos_systemd), without its installed tests. The unit
# tests run in %%check.
#
# Paths: sbindir is %%{_sbindir} (/usr/bin since Fedora merged sbin), so the
# role file's exeName matches where the daemon is; ls-hubd checks it.
#
# The systemd unit and its start script are meta-webos-ports' (sam.service,
# sam.sh in the recipe's files). Changed here:
# - ExecStart and ExecStartPre point at where this package installs the
#   daemon and the script (%%{_sbindir}, %%{_libexecdir}/sam);
# - an [Install] section, so an image can enable it.
# The unit is installed but not enabled: no preset enables it. An image
# that runs the card shell enables it next to ls-hubd.service.
#
# Left out: the recipe's run-time dependency on ecryptfs-utils. SAM only
# calls it for applications installed into the encrypted store, which
# nothing here installs, and Fedora does not ship it.
#
# Licence: Apache-2.0 (LICENSE).

%global commit 38b0375eb7b393cb35694d06674a55108f05d778
%global sha256 53057814d6097aee83b1f3d4cf1c674f8db94b67df6bcce0c871f50de116960e
%global snapdate 20261214
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           sam
Version:        2.0.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        webOS System and Application Manager
License:        Apache-2.0
URL:            https://github.com/webOS-ports/sam
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Source1:        sam.service
Source2:        sam.sh

BuildRequires:  boost-devel
BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  libicu-devel
BuildRequires:  luna-service2-rpm-macros
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gtest)
BuildRequires:  pkgconfig(luna-service2)
BuildRequires:  pkgconfig(luna-service2++)
BuildRequires:  pkgconfig(pbnjson_c)
BuildRequires:  pkgconfig(pbnjson_cpp)
BuildRequires:  pkgconfig(PmLogLib)

Requires:       luna-service2
# sam.sh finds applications a crashed SAM left behind with pgrep and pkill.
Requires:       procps-ng
%{?systemd_requires}

%description
SAM keeps the list of installed webOS applications and their launch
points, and launches, tracks and closes applications. The LuneOS card
shell reads its launcher from SAM and starts applications through it.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
export sbindir=%{_sbindir}
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
    -DWEBOS_CONFIG_BUILD_TESTS:BOOL=TRUE
%cmake_build

%install
%cmake_install
%luna_service2_manifest
sed -e 's|^ExecStart=/usr/sbin/|ExecStart=%{_sbindir}/|' \
    -e 's|^ExecStartPre=.*|ExecStartPre=%{_libexecdir}/sam/sam.sh|' \
    %{SOURCE1} > sam.service
install -Dpm0644 sam.service %{buildroot}%{_unitdir}/sam.service
install -Dpm0755 %{SOURCE2} %{buildroot}%{_libexecdir}/sam/sam.sh

%check
%ctest

%post
%systemd_post sam.service

%preun
%systemd_preun sam.service

%postun
%systemd_postun_with_restart sam.service

%files
%license LICENSE
%doc README.md
%{_sbindir}/sam
%{_libexecdir}/sam/
%dir %{_sysconfdir}/palm
%dir %{_sysconfdir}/palm/schemas
%config(noreplace) %{_sysconfdir}/palm/sam-conf.json
%{_sysconfdir}/palm/schemas/sam/
%{_datadir}/luna-service2/api-permissions.d/com.webos.sam.api.json
%{_datadir}/luna-service2/client-permissions.d/com.webos.sam.perm.json
%{_datadir}/luna-service2/groups.d/com.webos.sam.groups.json
%{_datadir}/luna-service2/manifests.d/%{name}.manifest.json
%{_datadir}/luna-service2/roles.d/com.webos.sam.role.json
%{_datadir}/luna-service2/services.d/com.webos.sam.service
%{_unitdir}/sam.service

%changelog
* Fri Dec 25 2026 Pinniped OS <noreply@pinniped-os.invalid> - 2.0.0^20261214git38b0375-1
- Package SAM, which provides com.webos.service.applicationManager, with
  its system bus files and an unenabled systemd unit
