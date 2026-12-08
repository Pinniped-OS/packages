# Qt 6 bindings for ConnMan, from Sailfish OS's libconnman-qt, for the
# Caspian (LuneOS card shell) image. Nothing in Fedora ships it: no
# libconnman-qt, no connman-qt, no -qt6 name (src.fedoraproject.org has no
# such repository) and no review request. No Copr project has it either.
#
# Source: sailfishos/libconnman-qt at tag 1.4.27, pinned by commit and
# checked against a SHA-256 sum. LuneOS (meta-webos-ports, branch wrynose)
# builds the same commit, which its recipe still labels 1.4.25, and carries
# the two patches below.
#
# Licence: upstream ships no licence text file, only per-file headers.
#   - Apache-2.0: most of the library and the QML plugin (Intel and Jolla
#     headers).
#   - BSD-3-Clause: the VPN classes (vpnmanager, vpnmodel, vpnconnection),
#     marshalutils and qdbusxml2cpp_dbus_types.h. They are compiled into the
#     library, so LuneOS's plain Apache-2.0 is incomplete.
#   - LGPL-2.1: only examples/counters, which is not built or installed.
# There is no text to ship with %%license. Ask upstream to add one before
# submitting this to Fedora.
#
# Built with HAVE_LIBDBUSACCESS=0. Sailfish builds against libdbusaccess,
# which restricts which processes may call the agent and session APIs; it is
# not in Fedora. Without it every caller on the bus is allowed.
#
# ConnMan is not in Fedora either (src.fedoraproject.org/rpms/connman is
# retired and orphaned), so this repository packages it (connman/), with the
# LuneOS patch 0001 needs. The library builds without the daemon; the QML
# plugin requires it.
#
# Left out of the install:
#   - libconnman-qt6.prl: qmake records the build directory in it.
#   - The tests and examples. Neither is built.
#   - The MeeGo.Connman import that Sailfish's Qt 5 spec adds. Nothing in
#     LuneOS imports it.
%global commit 105761b334c9ce5461d24a32b69dea39635b6cdf
%global src_sha256 b03936f69e6a9cbf51cbfa0d468bbb886bb166285b6f9ebacbfbd10c834e111d

Name:           libconnman-qt6
Version:        1.4.27
Release:        2%{?dist}
Summary:        Qt 6 bindings for ConnMan
License:        Apache-2.0 AND BSD-3-Clause
URL:            https://github.com/sailfishos/libconnman-qt
Source0:        %{url}/archive/%{commit}/libconnman-qt-%{commit}.tar.gz
# Carried by LuneOS (meta-webos-ports, meta-luneos/recipes-connectivity/libconnman-qt).
# 0001 needs LuneOS's patched connman for the property it exposes; against
# another connman, useDeviceMACAddressAvailable is false. 0002 is
# sailfishos/libconnman-qt pull request 57, not yet merged.
Patch0:         0001-libconnman-qt-Add-NetworkService.useDeviceMACAddress.patch
Patch1:         0002-libconnman-qt-Answer-RequestBrowser.patch

BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  pkgconfig(Qt6Qml)
BuildRequires:  qt6-qtbase-devel

%description
Qt bindings for ConnMan's D-Bus interfaces: the manager, technologies,
services, sessions, the clock and VPNs, and an agent for passphrase and
captive-portal requests.

%package declarative
Summary:        QML plugin (Connman) for the Qt 6 ConnMan bindings
Requires:       %{name}%{?_isa} = %{version}-%{release}
# connman is packaged here (connman/), since Fedora retired it.
Requires:       connman

%description declarative
The Connman QML module, which gives Qt Quick access to ConnMan through
libconnman-qt6. It requires the ConnMan daemon.

%package devel
Summary:        Development files for the Qt 6 ConnMan bindings
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Headers and the pkgconfig file for building against libconnman-qt6.

%prep
echo "%{src_sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n libconnman-qt-%{commit}

%build
%qmake_qt6 VERSION=%{version} HAVE_LIBDBUSACCESS=0 connman-qt.pro
%make_build

%install
make install INSTALL_ROOT=%{buildroot}
rm -f %{buildroot}%{_libdir}/libconnman-qt6.prl

%files
%{_libdir}/libconnman-qt6.so.1*

%files declarative
%{_qt6_qmldir}/Connman/

%files devel
%{_includedir}/connman-qt6/
%{_libdir}/libconnman-qt6.so
%{_libdir}/pkgconfig/connman-qt6.pc

%changelog
* Tue Dec 08 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.4.27-2
- Require connman from the QML plugin, now that this repository packages it

* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.4.27-1
- Package libconnman-qt 1.4.27 for Qt 6, with the two LuneOS patches
