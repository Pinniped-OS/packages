# configd-data, the configuration layers that configd serves, for the LuneOS
# card shell (Caspian, factory#101; packages#84).
#
# Source: webOS-ports/configd-data at the commit meta-webos-ports (branch
# wrynose) builds (meta-luneos/recipes-webos-ose/configd-data, PV
# 1.0.0-2+git). The repository has no tags, so this pins the commit.
#
# Installed as the recipe installs it: layers.json, which lists the layer
# directories and their priorities, and the base layer's
# com.webos.surfacemanager.json, which is empty ({}).
#
# Left out: the per-machine com.webos.surfacemanager.json files. Yocto
# copies the one for ${MACHINE} over the empty base file; an RPM has no
# machine. Device settings go in device packages, as for
# luna-surfacemanager-conf.
#
# So this package alone does not set the compositor's output. Luna Surface
# Manager reads com.webos.surfacemanager.compositorGeometry
# ("<w>x<h>+<x>+<y>r<rotation>s<scale>") and falls back to
# 1920x1080+0+0r0s1, a TV default, when it is missing. A device package
# should install a com.webos.surfacemanager.json into
# /etc/configd/layers/overlay, the highest-priority layer, such as
#     {
#         "compositorGeometry": "<width>x<height>+0+0r0s1",
#         "devicePixelRatio": "<ratio>"
#     }
# compositorGeometry is the one the compositor needs. LuneOS also sets
# devicePixelRatio on every device, to scale web apps; nothing packaged in
# this repository reads it yet. The compositor also reads displayConfig,
# keyFilters, enableGeometryAnimation and disableProtectedContent, which may
# stay unset.
# configd caches the merged layers in /var/preferences/configd_db.json, so a
# device that changes the file after the first boot must delete the cache.
#
# The layers in layers.json that select by build time (nyx-cmd, from
# nyx-utils) and by /etc/prefs/properties/machineName have no files here;
# their directories are not shipped.
#
# Licence: Apache-2.0. The README grants it for all content "unless
# otherwise specified". There is no licence file, so the README is shipped
# as the licence text.

%global commit 50632e28100688651f8938c809c0a81719fdb626
%global sha256 08317b19110490c7fc0f89982caadc458519679da316bbb181669a682bbf6e96
%global snapdate 20261009
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           configd-data
Version:        1.0.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Configuration layers for the webOS configuration service
License:        Apache-2.0
URL:            https://github.com/webOS-ports/configd-data
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
BuildArch:      noarch

%description
The layer list and the base layer that configd, the webOS configuration
service, merges and serves. The overlay layer directory is where device
packages put their settings, such as the compositor's output geometry.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build

%install
install -Dpm0644 configs/layers.json %{buildroot}%{_sysconfdir}/configd/layers.json
install -Dpm0644 configs/layers/base/com.webos.surfacemanager.json \
    %{buildroot}%{_sysconfdir}/configd/layers/base/com.webos.surfacemanager.json
install -d %{buildroot}%{_sysconfdir}/configd/layers/overlay

%files
%license README.md
%dir %{_sysconfdir}/configd
%dir %{_sysconfdir}/configd/layers
%dir %{_sysconfdir}/configd/layers/base
%dir %{_sysconfdir}/configd/layers/overlay
%config(noreplace) %{_sysconfdir}/configd/layers.json
%config(noreplace) %{_sysconfdir}/configd/layers/base/com.webos.surfacemanager.json

%changelog
* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.0^20261009git50632e2-1
- Package the configd layer list and base layer from configd-data
