# The Nemo Mobile D-Bus QML plugin (Nemo.DBus) and its libnemodbus, from
# Sailfish OS, built for Qt 6 for the Caspian (LuneOS card shell) image.
# Nothing in Fedora ships it: no nemo-qml-plugin-dbus, no -qt6 name
# (src.fedoraproject.org has no such repository) and no review request.
# No Copr project has it either.
#
# Source: sailfishos/nemo-qml-plugin-dbus at tag 2.1.39, pinned by commit
# (df6e241) and checked against a SHA-256 sum. LuneOS (meta-webos-ports,
# branch wrynose) builds the same commit, naming it by the tag's object id,
# and carries the patch below. Upstream's own "Allow build with Qt 6" change
# is already in 2.1.39.
#
# Licence, from the file headers: the QML plugin (src/plugin) is
# LGPL-2.1-only, and libnemodbus (src/nemo-dbus) is BSD-3-Clause. Both texts
# ship as license.lgpl and license.bsd.
#
# Only src/ is built. The top-level project also has tests and doc:
#   - tests installs a QML test suite under /opt, which Fedora packages may
#     not use, and a test D-Bus daemon that needs glib and dbus-glib.
#   - doc needs sailfish-qdoc-template, which Fedora doesn't have.
# Both are dropped from SUBDIRS in %%prep.
#
# The org.nemomobile.dbus import that Sailfish's Qt 5 spec adds is left out.
# Nothing in LuneOS imports it; the card shell uses Nemo.DBus.
%global commit df6e2415fe70e1844067f93b3216ca0442f17c8e
%global src_sha256 80c47e5816e6910f557936a1c8c1ee75b752e3479d11334fb4c695bf07534ce1

Name:           nemo-qml-plugin-dbus-qt6
Version:        2.1.39
Release:        1%{?dist}
Summary:        D-Bus QML plugin and library from Nemo Mobile, for Qt 6
License:        LGPL-2.1-only AND BSD-3-Clause
URL:            https://github.com/sailfishos/nemo-qml-plugin-dbus
Source0:        %{url}/archive/%{commit}/nemo-qml-plugin-dbus-%{commit}.tar.gz
# Carried by LuneOS (meta-webos-ports, meta-luneos/recipes-support/nemo-qml-plugin-dbus).
# Sailfish pull request 22, not yet merged: signals reach QML functions, and
# a{sv} arguments arrive as plain objects, under Qt 6.
Patch0:         0001-Deliver-D-Bus-signals-to-QML-with-Qt-6.patch

BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  pkgconfig(Qt6Qml)
BuildRequires:  qt6-qtbase-devel

%description
The Nemo.DBus QML module, which lets QML call methods, read properties and
receive signals on the system and session bus, and publish services of its
own. It comes with libnemodbus, a C++ D-Bus helper library.

%package devel
Summary:        Development files for libnemodbus (Qt 6)
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Headers and the pkgconfig file for building against libnemodbus.

%prep
echo "%{src_sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n nemo-qml-plugin-dbus-%{commit}
sed -i 's/^SUBDIRS += src tests doc$/SUBDIRS += src/' dbus.pro
grep -qx 'SUBDIRS += src' dbus.pro

%build
%qmake_qt6 VERSION=%{version} dbus.pro
%make_build

%install
make install INSTALL_ROOT=%{buildroot}

%files
%license license.lgpl license.bsd
%{_libdir}/libnemodbus.so.2*
%{_qt6_qmldir}/Nemo/DBus/

%files devel
%{_includedir}/nemo-dbus/
%{_libdir}/libnemodbus.so
%{_libdir}/pkgconfig/nemodbus.pc

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 2.1.39-1
- Package nemo-qml-plugin-dbus 2.1.39 for Qt 6, with the LuneOS patch
