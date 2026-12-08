# The webOS system bus security configuration (containers, groups and API
# permissions) for the LuneOS card shell (Caspian, factory#101).
# luna-service2 Requires it.
#
# Source: LG's webosose/luna-service2-security-conf at submissions/25, the
# version meta-webos-ports (branch wrynose) builds. The recipe names
# 7979a2a, which is the annotated tag object; the commit is 0f70d00.
# webOS-ports has no fork of it. A separate repository and recipe upstream,
# so a separate spec here.
#
# Licence: the repository has no LICENSE file. Its oss-pkg-info.yaml and
# CMakeLists.txt say Apache-2.0, and the recipe checks the common
# Apache-2.0 text, so the licence is Apache-2.0 with no file to ship.
#
# What it installs, all read by ls-hubd:
#   - containers.d: the executables (node, WebAppMgr, browser_shell,
#     qml-runner) that run several services in one process. Their paths are
#     %%{_bindir}, as upstream fills them in.
#   - The ares-cli API, groups and permission files, and
#     devmode_certificate.json, which lets the ares-cli developer tools use
#     the arescli.interface group. This is upstream's default on webOS OSE
#     and LuneOS.
# The manifest for the groups and permission files comes from
# %%luna_service2_manifest. Containers and the certificate need none.

%global commit 0f70d000df776c60742951df516e2326792da252
%global sha256 02be93d65c4193fc779f20628f0c8acc5322cdd088509096e26f64d795374748
%global snapdate 20240513
%global shortcommit %(c=%{commit}; echo ${c:0:7})

%global sysbusdir %{_datadir}/luna-service2

Name:           luna-service2-security-conf
Version:        1.0.2^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        webOS system bus security configuration
License:        Apache-2.0
URL:            https://github.com/webosose/luna-service2-security-conf
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
BuildArch:      noarch

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
# project() enables C and C++ by default, so CMake checks for compilers
# although nothing is compiled.
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  luna-service2-rpm-macros
# No Requires on luna-service2, which Requires this package: CI's build
# plan can't order a loop. This package co-owns the system bus directories
# it installs into instead.

%description
The containers, groups, API permissions and developer mode certificate
that the webOS system bus hub (ls-hubd) uses to decide which services may
call which methods.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5
%cmake_build

%install
%cmake_install
%luna_service2_manifest

%files
%doc README.md
%dir %{sysbusdir}
%dir %{sysbusdir}/api-permissions.d
%dir %{sysbusdir}/client-permissions.d
%dir %{sysbusdir}/containers.d
%dir %{sysbusdir}/groups.d
%dir %{sysbusdir}/manifests.d
%{sysbusdir}/api-permissions.d/ares-cli.api.json
%{sysbusdir}/client-permissions.d/ares-cli.perm.json
%{sysbusdir}/containers.d/com.palm.nodejs.container.json
%{sysbusdir}/containers.d/com.palm.webappmgr.container.json
%{sysbusdir}/containers.d/com.webos.browser-shell.container.json
%{sysbusdir}/containers.d/com.webos.qml-runner.container.json
%{sysbusdir}/devmode_certificate.json
%{sysbusdir}/groups.d/ares-cli.groups.json
%{sysbusdir}/manifests.d/%{name}.manifest.json

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.2^20240513git0f70d00-1
- Package luna-service2-security-conf 1.0.2 (submissions/25)
