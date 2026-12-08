# The webOS logging library (C and C++), for the LuneOS card shell
# (Caspian, factory#101).
#
# Source: the webOS-ports fork (branch webOS-ports/webOS-OSE), at the commit
# meta-webos-ports (branch wrynose) builds. Its recipe carries no patches,
# and neither does this spec.
#
# Not packaged: pmloglib-private, the private headers that meta-webos-ports
# builds from the same source with -DBUILD_PRIVATE=ON. Only pmlogdaemon needs
# them, which is not on the card shell's path yet.

%global commit 2243bfb49b8feaf7d5c86b5a91345b37b007a071
%global sha256 46229cb352a9ceab7565899f1c92ebaf2155c611ef7de04e7efc062f8543131e
%global snapdate 20260924
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           pmloglib
Version:        3.3.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        webOS logging library
License:        Apache-2.0
URL:            https://github.com/webOS-ports/pmloglib
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(pbnjson_c)
# run-tests.sh gives each test a private /dev/shm with unshare when it can.
BuildRequires:  util-linux-core

%description
PmLogLib is the logging library of webOS. Programs log through named
contexts whose levels are set in /etc/pmlog.d. This package has the C
library (libPmLogLib) and its C++ wrapper (libPmLogLibCpp).

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Headers and pkg-config files (PmLogLib, PmLogLibCpp, PmLogLib-headers) for
building against PmLogLib.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
export libdir=%{_libdir}
export webos_pkgconfigdir=%{_libdir}/pkgconfig
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
    -DENABLE_TESTS:BOOL=ON
%cmake_build

%install
%cmake_install

%check
# One test at a time. Without a private mount namespace (as in CI's
# containers) the tests share /dev/shm, so test_sharing counts the contexts
# test_stress makes when they run in parallel.
%ctest -j1

%files
%license LICENSE
%doc README.md
%dir %{_sysconfdir}/pmlog.d
%config(noreplace) %{_sysconfdir}/pmlog.d/default.conf
%{_libdir}/libPmLogLib.so.3{,.*}
%{_libdir}/libPmLogLibCpp.so.3{,.*}

%files devel
%{_includedir}/PmLog.h
%{_includedir}/PmLogLib.h
%{_includedir}/PmLogMsg.h
%{_libdir}/libPmLogLib.so
%{_libdir}/libPmLogLibCpp.so
%{_libdir}/pkgconfig/PmLogLib.pc
%{_libdir}/pkgconfig/PmLogLib-headers.pc
%{_libdir}/pkgconfig/PmLogLibCpp.pc

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 3.3.0^20260924git2243bfb-1
- Package pmloglib 3.3.0 from the webOS-ports fork at 2243bfb
