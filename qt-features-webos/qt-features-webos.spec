# Common qmake features and the key code header of webOS, for the LuneOS
# card shell (Caspian, factory#101). The first layer of the compositor stack:
# qtwayland-webos and luna-surfacemanager load these features and include
# qweboskeyextension.h, and luna-surfacemanager runs generate_qmap at build
# time to write its keymap.
#
# Source: webOS-ports' fork at the commit meta-webos-ports (branch wrynose)
# builds (meta-luneos/recipes-webos-ose/qt-features-webos). The fork is
# webosose 1.0.0-58 with the patches LuneOS used to carry merged in. It has
# no tags, so this pins the commit.
#
# Everything here is for building other packages, so there are only -devel
# and -qmake-modules packages. meta-webos-ports builds generate_qmap in its
# -native recipe only (the "host_build" branch of tools/tools.pro); here it
# is built on its own from tools/generate_qmap and shipped in -devel.
#
# The qmake-modules subpackage is Pinniped's answer to the biggest gap
# between Fedora's Qt and the Qt LuneOS builds. qtwayland-webos and
# luna-surfacemanager build Qt modules and plugins with qmake
# (load(qt_module), load(qt_plugin)). Qt 6 dropped the qmake files for that
# and the perl syncqt.pl that goes with them. meta-webos-ports restores them
# by patching qtbase (meta-luneos/recipes-qt/qt6/qtbase, patches 9903 and
# 9905); Fedora's qtbase is not patched. So this spec applies the same two
# patches to an empty directory, adds 0001 (see its header) to make them
# work with Fedora's unpatched Qt 6, and installs the result in
# %%{_datadir}/qt-features-webos/qmake-modules. Builds that need it set
# QMAKEPATH to that directory. Nothing outside it changes, and nothing at run
# time uses it.
#
# Licence: Apache-2.0, except qevdevkeyboard_defaultmap_p.h, a copy of Qt's
# evdev keymap that generate_qmap compiles in, and the restored Qt qmake
# files. Those are Qt's (LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only).

%global commit cbfb80350a342d2694e4481cc323a9843bcb4652
%global sha256 b837cd9c0079d0b970abbe1b1cc85e0194343f3807a0ea87af451d403dc260df
%global snapdate 20261113
%global shortcommit %(c=%{commit}; echo ${c:0:7})

# Fedora's Qt is built with force_debug_info, so qmake's release builds take
# the *_RELEASE_WITH_DEBUGINFO flags ("-O2 -g"), which %%qmake_qt6 doesn't
# set. Pass Fedora's build flags (hardening, PIE) through them.
%global qmake_fedora_flags QMAKE_CFLAGS_RELEASE_WITH_DEBUGINFO="${CFLAGS}" QMAKE_CXXFLAGS_RELEASE_WITH_DEBUGINFO="${CXXFLAGS}" QMAKE_LFLAGS_RELEASE_WITH_DEBUGINFO="${LDFLAGS}"

Name:           qt-features-webos
Version:        1.0.0^%{snapdate}git%{shortcommit}
Release:        2%{?dist}
Summary:        Common Qt features for webOS components
License:        Apache-2.0
URL:            https://github.com/webOS-ports/qt-features-webos
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
# From meta-webos-ports (branch wrynose, commit bc662a2),
# meta-luneos/recipes-qt/qt6/qtbase. Applied to an empty directory in %%prep,
# not to the sources above.
Source1:        9903-Revert-Remove-qmake-files-that-provide-support-for-b.patch
Source2:        9905-Revert-Remove-syncqt.pl.patch
Source3:        0001-qmake-module-features-build-against-Fedora-Qt.patch

BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  patch
BuildRequires:  qt6-qtbase-devel

%description
qmake features (webos.prf, webos-service.prf and friends), the webOS key code
header and the generate_qmap keymap tool, shared by webOS Qt components.

%package devel
Summary:        %{summary}
License:        Apache-2.0 AND (LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only)
Requires:       qt6-qtbase-devel%{?_isa}

%description devel
qmake features (webos.prf, webos-variables.prf, webos-service.prf and
webos-desktop.prf), the qweboskeyextension.h key code header and the
generate_qmap tool, which writes the webOS evdev keymap in Qt's .qmap format.
webOS Qt components such as qtwayland-webos and luna-surfacemanager need them
to build.

%package qmake-modules
Summary:        Qt 5's qmake files for building Qt modules, for Qt 6
License:        LGPL-3.0-only OR GPL-2.0-only OR GPL-3.0-only
BuildArch:      noarch
# syncqt.pl and findclasslist.pl run at build time of the consumers. List
# their perl modules, since perl-interpreter alone lacks some (English).
Requires:       perl-interpreter
Requires:       perl(Config)
Requires:       perl(Cwd)
Requires:       perl(English)
Requires:       perl(File::Basename)
Requires:       perl(File::Path)
Requires:       perl(File::Spec)
Requires:       perl(strict)
Requires:       perl(warnings)

%description qmake-modules
The qmake features Qt 5 used to build Qt modules and plugins (qt_module.prf,
qt_plugin.prf, qt_build_config.prf and the rest) and the perl syncqt.pl
header tool, restored as LuneOS restores them. qtwayland-webos and
luna-surfacemanager still build with them. They install in their own
directory; set QMAKEPATH to %{_datadir}/qt-features-webos/qmake-modules to
use them. Only for building packages.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -n %{name}-%{commit}
mkdir qmake-modules
for p in %{SOURCE1} %{SOURCE2} %{SOURCE3}; do
    patch -p1 -d qmake-modules --no-backup-if-mismatch < "${p}"
done

%build
mkdir build generate_qmap
pushd build
%qmake_qt6 %{qmake_fedora_flags} WEBOS_INSTALL_HEADERS=%{_includedir} ..
%make_build
popd
pushd generate_qmap
%qmake_qt6 %{qmake_fedora_flags} ../tools/generate_qmap/generate_qmap.pro
%make_build
popd

%install
%make_install -C build INSTALL_ROOT=%{buildroot}
%make_install -C generate_qmap INSTALL_ROOT=%{buildroot}

qm=%{buildroot}%{_datadir}/qt-features-webos/qmake-modules
install -d "${qm}/libexec"
cp -a qmake-modules/mkspecs "${qm}/"
chmod 0755 "${qm}/mkspecs/features/data/unix/findclasslist.pl"
install -m 0755 qmake-modules/libexec/syncqt.pl "${qm}/libexec/"

%files devel
%license LICENSE
%doc README.md
%{_includedir}/qweboskeyextension.h
%{_qt6_archdatadir}/mkspecs/features/webos.prf
%{_qt6_archdatadir}/mkspecs/features/webos-desktop.prf
%{_qt6_archdatadir}/mkspecs/features/webos-service.prf
%{_qt6_archdatadir}/mkspecs/features/webos-variables.prf
%{_qt6_bindir}/generate_qmap

%files qmake-modules
%{_datadir}/qt-features-webos/

%changelog
* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.0^20261113gitcbfb803-2
- Rebuild for Fedora's Qt 6.12.1
- Rename patch 0001: it works around Fedora's unpatched qtbase, not Qt 6.11

* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.0^20261113gitcbfb803-1
- Package qt-features-webos from the webOS-ports fork, with Qt 5's qmake
  module files in a qmake-modules subpackage
