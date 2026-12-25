# /etc/nyx.conf, the device paths the Nyx modules (nyx-modules) read, for the
# LuneOS card shell (Caspian, factory#101).
#
# Source: the file meta-webos-ports (branch wrynose, commit 8c4a3f2) installs
# with meta-luneos/recipes-luneos/nyx-conf (PV 1.0). The groups, keys and
# empty values are the recipe's; the comments are shortened and say what
# applies here.
#
# Every value is empty, which makes each module look for its device itself.
# On LuneOS, luneos-device-config rewrites the file at boot from what it
# finds on the device and bind-mounts the result over this one. That is not
# packaged, so here the file stays as shipped until a device package or an
# image sets values in it. It is %%config(noreplace).
#
# The modules work without the file, except that the keys module logs an
# error on every open when it cannot load it. nyx-modules requires this
# package, as the recipe does.
#
# Left out: /etc/location/gpsConfig.conf, which the recipe also installs.
# Only the GPS module reads it, and nyx-modules is built without that module.
#
# Licence: Apache-2.0, the recipe's LICENSE. Upstream ships no licence text
# with the file.

Name:           nyx-conf
Version:        1.0
Release:        1%{?dist}
Summary:        Device configuration file for the webOS Nyx modules
License:        Apache-2.0
URL:            https://github.com/webOS-ports/meta-webos-ports
Source0:        nyx.conf
BuildArch:      noarch

%description
/etc/nyx.conf, where the Nyx modules of the webOS hardware portability layer
read the paths of the keys, touchscreen, battery, charger and LED devices.
Every value is empty, so each module looks for its device itself. A device
package or an image sets the values its hardware needs.

%prep

%build

%install
install -Dpm 0644 %{SOURCE0} %{buildroot}%{_sysconfdir}/nyx.conf

%files
%config(noreplace) %{_sysconfdir}/nyx.conf

%changelog
* Fri Dec 25 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0-1
- Package the default nyx.conf from meta-webos-ports
