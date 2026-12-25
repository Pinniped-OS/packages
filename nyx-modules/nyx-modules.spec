# The generic Nyx modules, for the LuneOS card shell (Caspian, factory#101).
# libnyx (nyx-lib) loads one module per device type from
# %%{_libdir}/nyx/modules and aborts the calling program when the module is
# not there: sleepd aborted at start for want of nyxSystemMain.module.
#
# Source: the webOS-ports fork at the commit meta-webos-ports (branch
# wrynose) builds (meta-luneos/recipes-webos-ose/nyx-modules, PV 7.1.0-26).
# The fork has no tags, so this pins the commit. The recipe carries no
# patches, and neither does this spec.
#
# Modules. NYX_MODULES_REQUIRED is the recipe's default list, the one LuneOS
# builds for a machine that is not Halium:
#   ALS BATTERY CHARGER DEVICEINFO DISPLAY HAPTICS KEYS LED MSMMTP OSINFO
#   SYSTEM TOUCHPANEL
# TOUCHPANEL needs NYX_TOUCHPANEL_MODE_WAKE_GESTURE, which nyx-lib has from
# f1c6a14; "--without touchpanel" builds against an older nyx-lib.
# The camera flash module (nyxLedTorch) is built too: it is on unless
# NYXMOD_OW_LEDTORCH is set to FALSE, which the recipe does not do.
# Not built, as in the recipe's default list: GPS (needs nmeaparser, a webOS
# library that is not packaged; LuneOS builds it only for the PinePhones),
# SECURITY, SECURITY2 and CEC.
# The modules find their devices at run time (udev, sysfs, /etc/nyx.conf),
# so one build serves every machine and architecture. On a machine without
# a device the module loads and its calls return an error.
#
# WEBOS_TARGET_MACHINE_IMPL is "hardware", the value the recipe's
# webos_machine_impl_dep class gives every machine but qemu. Only the keys
# module reads it: "hardware" reads the input devices named in nyx.conf,
# "emulator" reads a fixed qemu keyboard.
#
# OSInfo and DeviceInfo answer with strings fixed at build time. They are
# LuneOS's own (meta-luneos/conf/distro), not Fedora's, because the webOS
# services and the shell show them as the webOS version:
#   DISTRO_NAME                       LuneOS
#   DISTRO_VERSION                    1.0
#   WEBOS_DISTRO_API_VERSION          3.5.0
#   WEBOS_DISTRO_RELEASE_CODENAME     luneos-Espressino
#   WEBOS_DISTRO_BUILD_ID             unofficial
#   WEBOS_DISTRO_RELEASE_PLATFORMCODE empty, as LuneOS leaves it
#   WEBOS_DISTRO_PRERELEASE           empty, a release build
#   WEBOS_BUILD_DATETIME              the snapshot date at 00:00:00
# WEBOS_DISTRO_MANUFACTURING_VERSION keeps upstream's default, "(unknown)".
# The Fedora release and kernel come from lsb_release and uname at run time.
#
# Changed from the recipe:
#   - WEBOS_DISTRO_API_VERSION is passed. The recipe leaves it out, so
#     LuneOS's OSInfo answers "(unknown)" for it.
#   - WEBOS_BUILD_DATETIME is fixed. Upstream's default is the time of the
#     build, which would make every rebuild differ.
#   - No gzip dependency. The recipe has one, and nothing in the modules
#     built here runs gzip.
#   - files/systemd/nyx.target.d/wait-touchscreen.conf is not installed. The
#     recipe installs it for the HP TouchPad only.
#   - The three test programs go in nyx-modules-tests, as in the recipe.
#
# Run-time commands. OSInfo runs lsb_release and uname, and the system
# module runs shutdown and reboot; those are required. DeviceInfo runs
# "ifconfig eth0" (net-tools) and "hcitool dev" (bluez-deprecated) for the
# wired and Bluetooth addresses and answers with an empty string without
# them; they are not required. The mass storage module starts
# /usr/bin/umtprd, which Fedora does not have, when asked to turn MTP on.
#
# DeviceInfo keeps the device ID it generates in /var/lib/nyx/nduid and
# creates that directory itself.
#
# Nothing to enable: the package has no units.

%bcond touchpanel 1

%global commit e1390109f1e42b6dc55b7a744d9fdf17a4242571
%global sha256 f7dbea82b8aa9652f50e720a4e157cfeccd0640fe371654a47661d04db7fd6cd
%global snapdate 20261225
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           nyx-modules
Version:        7.1.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Generic modules for the webOS hardware portability layer
License:        Apache-2.0
URL:            https://github.com/webOS-ports/nyx-modules
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc
# project(nyx-modules) names no languages, so CMake looks for a C++ compiler
# too.
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(libcrypto)
BuildRequires:  pkgconfig(libudev)
%if %{with touchpanel}
BuildRequires:  pkgconfig(mtdev)
%endif
BuildRequires:  pkgconfig(nyx) >= 7.3
BuildRequires:  pkgconfig(PmLogLib)

# The module directory is nyx-lib's.
Requires:       nyx-lib%{?_isa}
Requires:       nyx-conf
# OSInfo runs lsb_release; the system module runs shutdown and reboot.
Requires:       lsb_release
Requires:       systemd

%description
The Nyx modules that work on any Linux machine: system (suspend, alarms,
shutdown), battery, charger, OS and device information, display, keys,
LEDs, camera flash, haptics, ambient light sensor and USB mass storage
mode. libnyx loads them for sleepd, batteryd, the display manager
and other webOS services. Each module finds its device at run time.

%package tests
Summary:        Test programs for the Nyx LED and system modules
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description tests
nyx-test-led, nyx-test-ledcontroller and nyx-test-system, which drive the
camera flash, the notification LED and the real-time clock and alarm
through Nyx from the command line.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
export libdir=%{_libdir}
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
    -DWEBOS_TARGET_MACHINE_IMPL:STRING=hardware \
    -DNYX_MODULES_REQUIRED:STRING="NYXMOD_OW_ALS;NYXMOD_OW_BATTERY;NYXMOD_OW_CHARGER;NYXMOD_OW_DEVICEINFO;NYXMOD_OW_DISPLAY;NYXMOD_OW_HAPTICS;NYXMOD_OW_KEYS;NYXMOD_OW_LED;NYXMOD_OW_MSMMTP;NYXMOD_OW_OSINFO;NYXMOD_OW_SYSTEM%{?with_touchpanel:;NYXMOD_OW_TOUCHPANEL}" \
    -DDISTRO_NAME:STRING="LuneOS" \
    -DDISTRO_VERSION:STRING="1.0" \
    -DWEBOS_DISTRO_API_VERSION:STRING="3.5.0" \
    -DWEBOS_DISTRO_RELEASE_CODENAME:STRING="luneos-Espressino" \
    -DWEBOS_DISTRO_RELEASE_PLATFORMCODE:STRING="" \
    -DWEBOS_DISTRO_BUILD_ID:STRING="unofficial" \
    -DWEBOS_DISTRO_PRERELEASE:STRING="" \
    -DWEBOS_BUILD_DATETIME:STRING="%{snapdate}000000" \
    -DWEBOS_CONFIG_BUILD_TESTS:BOOL=TRUE
%cmake_build

%install
%cmake_install

%check
# test_utils makes a file unreadable with chmod and expects the read to
# fail. It does not fail for root, and build-rpm.sh builds as root.
%ctest --exclude-regex '^test_utils$'

%files
%license LICENSE
%doc README.md
%{_libdir}/nyx/modules/nyxBatteryMain.module
%{_libdir}/nyx/modules/nyxChargerMain.module
%{_libdir}/nyx/modules/nyxDeviceInfoMain.module
%{_libdir}/nyx/modules/nyxDisplayMain.module
%{_libdir}/nyx/modules/nyxHapticsMain.module
%{_libdir}/nyx/modules/nyxKeysMain.module
%{_libdir}/nyx/modules/nyxLedTorch.module
%{_libdir}/nyx/modules/nyxMassStorageModeMain.module
%{_libdir}/nyx/modules/nyxMicroControllerLEDsDefault.module
%{_libdir}/nyx/modules/nyxOSInfoMain.module
%{_libdir}/nyx/modules/nyxSensorAlsDefault.module
%{_libdir}/nyx/modules/nyxSystemMain.module
%if %{with touchpanel}
%{_libdir}/nyx/modules/nyxTouchpanelMain.module
%endif

%files tests
%{_bindir}/nyx-test-led
%{_bindir}/nyx-test-ledcontroller
%{_bindir}/nyx-test-system

%changelog
* Fri Dec 25 2026 Pinniped OS <noreply@pinniped-os.invalid> - 7.1.0^20261225gite139010-1
- Package the generic Nyx modules from the webOS-ports fork at e139010
