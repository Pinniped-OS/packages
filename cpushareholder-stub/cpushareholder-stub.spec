# The stub CPU shares scripts for the LuneOS card shell (Caspian,
# factory#101). luna-service2 runs dynamic services through setcpushares-ls2
# and requires a cpushareholder. On webOS OSE and LuneOS these stubs only
# exec their arguments: no cgroup is set.
#
# Source: LG's webosose/cpushareholder-stub at submissions/4, the commit
# meta-webos-ports (branch wrynose) builds. webOS-ports has no fork of it.
#
# The build only runs webOS.cmake to install four shell scripts, so the
# package is noarch.

%global commit 266c9ecfe3cd1682612d1be554c4f88ddb509d4a
%global sha256 4399fc378187f7df72922602f693ef13b142a83860ebaaee7782799e2c6679a1
%global snapdate 20230925
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           cpushareholder-stub
Version:        2.0.1^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Stub webOS CPU shares scripts
License:        Apache-2.0
URL:            https://github.com/webosose/cpushareholder-stub
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
BuildArch:      noarch

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos

# As the meta-webos-ports recipe (RPROVIDES), so luna-service2 can require
# the virtual name.
Provides:       cpushareholder = %{version}-%{release}

%description
Stub versions of the webOS setcpushares-* scripts. webOS uses them to put
services, tasks and applications into CPU share groups. These stubs run the
given command unchanged.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake installs to /usr/sbin unless told otherwise. Fedora merged
# sbin into bin, so follow %%{_sbindir}.
export sbindir=%{_sbindir}
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5
%cmake_build

%install
%cmake_install

%files
%license LICENSE
%doc README.md
%{_sbindir}/setcpushares-ls2
%{_sbindir}/setcpushares-pdk
%{_sbindir}/setcpushares-task
%{_sbindir}/setcpushares-upstart

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 2.0.1^20230925git266c9ec-1
- Package cpushareholder-stub 2.0.1 (submissions/4)
