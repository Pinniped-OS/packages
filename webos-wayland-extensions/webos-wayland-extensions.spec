# The webOS Wayland protocol extensions (webos-shell, surface groups, input
# manager, foreign surfaces, tablet and friends) for the LuneOS card shell
# (Caspian, factory#101). Ships the protocol XML and two small libraries of
# wayland-scanner output, one for clients and one for compositors.
# qtwayland-webos and luna-surfacemanager generate their Qt bindings from the
# XML.
#
# Source: LG's webosose/webos-wayland-extensions at submissions/48, the tag
# meta-webos-ports (branch wrynose) builds
# (meta-luneos/recipes-webos-ose/webos-wayland-extensions). webOS-ports has
# no fork of it. The recipe pins the tag object (07b0ddf); this pins the
# commit it points to.
#
# Patches, from meta-webos-ports:
#   0001 adds the client_size_changed event to wl_webos_shell_surface.
#        luna-surfacemanager sends it. Upstream-Status: Pending, so it should
#        go to webosose eventually.
#
# %%install carries one more fix from meta-webos-ports: the .pc templates
# paste a CMake list straight after -l, so Fedora's wayland gives
# "Libs: ... -lwayland-client;m" and every consumer fails to link. The sed
# turns the list separator back into " -l".

%global commit 4b243378b451bd139466c242ae1e58753fea0fbf
%global sha256 f348d91e20d730d888ad1338cc1bf9a963516fa539c9c9a7451bf8af4fbc70ab
%global snapdate 20241212
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           webos-wayland-extensions
Version:        1.0.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Wayland protocol extensions for webOS
License:        Apache-2.0
URL:            https://github.com/webosose/webos-wayland-extensions
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Patch:          0001-Add-client-size-event.patch

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(wayland-server)
BuildRequires:  wayland-devel

%description
The Wayland protocol extensions of webOS: webos-shell, surface groups, the
input manager, foreign surfaces, tablet input, system UX, and the text input
and input method protocols webOS uses. This package holds the client and
server protocol libraries generated from them.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       wayland-devel%{?_isa}

%description devel
The webOS Wayland protocol XML files, the generated client and server protocol
headers, and the pkg-config files (wayland-webos-client, wayland-webos-server)
for building against them.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
export libdir=%{_libdir}
export webos_pkgconfigdir=%{_libdir}/pkgconfig
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5
%cmake_build

%install
%cmake_install
sed -i '/^Libs:/s/;/ -l/g' %{buildroot}%{_libdir}/pkgconfig/wayland-webos-*.pc

%files
%license LICENSE
%doc README.md
%{_libdir}/libwayland-webos-client.so.1{,.*}
%{_libdir}/libwayland-webos-server.so.1{,.*}

%files devel
%{_datadir}/wayland-webos/
# Upstream installs the generated headers flat into %%{_includedir}. No
# Fedora 45 package ships files with these names.
%{_includedir}/wayland-input-method-client-protocol.h
%{_includedir}/wayland-input-method-server-protocol.h
%{_includedir}/wayland-text-client-protocol.h
%{_includedir}/wayland-text-server-protocol.h
%{_includedir}/wayland-webos-*-client-protocol.h
%{_includedir}/wayland-webos-*-server-protocol.h
%{_libdir}/libwayland-webos-client.so
%{_libdir}/libwayland-webos-server.so
%{_libdir}/pkgconfig/wayland-webos-client.pc
%{_libdir}/pkgconfig/wayland-webos-server.pc

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.0^20241212git4b24337-1
- Package webos-wayland-extensions (submissions/48) with the client size
  event patch from meta-webos-ports
