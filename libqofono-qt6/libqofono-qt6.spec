# Qt 6 bindings for oFono, from Sailfish OS's libqofono, for the Caspian
# (LuneOS card shell) image. Nothing in Fedora ships it: no libqofono, no
# qofono, no -qt6 name (src.fedoraproject.org has no such repository), and
# the one review request, qofono-qt5 (rhbz#2020440), was closed NOTABUG by
# its submitter. The only Copr build is Qt 5 (erlend/lomiri-on-fedora).
#
# Source: sailfishos/libqofono at tag 0.133, pinned by commit and checked
# against a SHA-256 sum. LuneOS (meta-webos-ports, branch wrynose) builds
# the same commit and carries the two patches below.
#
# Left out of the install:
#   - /opt/tests and /opt/examples. CMake always builds the unit tests and
#     the ofonotest example and installs them under /opt, which Fedora
#     packages may not use. The tests need phonesim and a bus to run anyway.
#   - The MeeGo.QOfono import that Sailfish's Qt 5 spec adds. Nothing in
#     LuneOS imports it.
#
# Qt 6 comes through -DQT_MAJOR_VERSION=6: upstream's CMake defaults to Qt 5
# and its LIBQOFONO_VERSION default is stale, so both are passed in.
#
# The package is named -qt6, as Sailfish names its Qt 5 build libqofono-qt5,
# so a Qt 5 build could sit beside it: the library, headers and pkgconfig
# file already carry the suffix.
%global commit 591a6c424fa1dcec44d697c80b07a65cd8faee2f
%global src_sha256 01c2b258d6a943d57e89b996a0ce80c5427bb18f2a685e148b69d469fe4bd0fa

Name:           libqofono-qt6
Version:        0.133
Release:        1%{?dist}
Summary:        Qt 6 bindings for oFono
License:        LGPL-2.1-only
URL:            https://github.com/sailfishos/libqofono
Source0:        %{url}/archive/%{commit}/libqofono-%{commit}.tar.gz
# Carried by LuneOS (meta-webos-ports, meta-luneos/recipes-connectivity/libqofono).
# 0001 backports upstream commit 3aed1b8 from the jb64920 branch, not yet on
# master. 0002 is sailfishos/libqofono pull request 37, not yet merged.
Patch0:         0001-libqofono-Expose-VoWiFi-registration-and-call-bearer.patch
Patch1:         0002-libqofono-Say-whether-a-call-is-carried-over-IMS.patch

BuildRequires:  cmake
BuildRequires:  gcc-c++
BuildRequires:  ninja-build
BuildRequires:  pkgconfig(Qt6Core)
BuildRequires:  pkgconfig(Qt6DBus)
BuildRequires:  pkgconfig(Qt6Qml)
BuildRequires:  pkgconfig(Qt6Quick)
BuildRequires:  pkgconfig(Qt6Test)

%description
Qt bindings for oFono's D-Bus interfaces: modems, SIM, network registration,
voice calls, messages, mobile data and supplementary services.

%package declarative
Summary:        QML plugin (QOfono) for the Qt 6 oFono bindings
Requires:       %{name}%{?_isa} = %{version}-%{release}
Recommends:     ofono

%description declarative
The QOfono QML module, which gives Qt Quick access to oFono through
libqofono-qt6. oFono is a separate daemon and is only recommended.

%package devel
Summary:        Development files for the Qt 6 oFono bindings
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Headers, the pkgconfig file and the oFono D-Bus interface XML for building
against libqofono-qt6.

%prep
echo "%{src_sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n libqofono-%{commit}

%build
%cmake \
    -DQT_MAJOR_VERSION=6 \
    -DLIBQOFONO_VERSION=%{version}
%cmake_build

%install
%cmake_install
# Unit tests and the example app, installed under /opt by upstream.
rm -rf %{buildroot}/opt

%files
%license COPYING
%{_libdir}/libqofono-qt6.so.0*

%files declarative
%{_qt6_qmldir}/QOfono/

%files devel
%{_includedir}/qofono-qt6/
%{_libdir}/libqofono-qt6.so
%{_libdir}/pkgconfig/qofono-qt6.pc

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0.133-1
- Package libqofono 0.133 for Qt 6, with the two LuneOS patches
