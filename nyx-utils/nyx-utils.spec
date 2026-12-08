# nyx-cmd, the command line front end to Nyx, for the LuneOS card shell
# (Caspian, factory#101). LuneOS ships it in its development packagegroup.
#
# Source: LG's webosose/nyx-utils at submissions/9, the commit
# meta-webos-ports (branch wrynose) builds. The webOS-ports fork is older
# (2019), has no LICENSE file, and meta-webos-ports doesn't use it.
#
# Changed from upstream's install:
#   - nyx-cmd is linked with --export-dynamic. Its plugins in
#     %%{_libdir}/nyx/nyxcmd resolve NyxCmd* symbols from the executable.
#     CMake only added -rdynamic while policy CMP0065 was OLD, and
#     CMAKE_POLICY_VERSION_MINIMUM=3.5 makes it NEW. meta-webos-ports does
#     the same (TARGET_LDFLAGS).
#   - nyx-utils.service goes to %%{_unitdir}, not /etc/systemd/system, and
#     writes to /run/nyx. The upstart job files are left out.
# The unit has no [Install] section, as upstream; something else has to
# start it.
#
# nyx-cmd keeps upstream's RUNPATH to %%{_libdir}/nyx/nyxcmd, a private
# plugin directory. "nyx-cmd -l" dlopens each plugin by its bare file name
# and finds it only through that RUNPATH.
#
# Every nyx-cmd device type needs a Nyx module for this machine, and none is
# packaged yet (see nyx-lib.spec). Without one, nyx-cmd lists its plugins
# but every query fails.

%global commit 67178dd556bc00c5c897c0ee921fd0cc9692b323
%global sha256 fd13fea61aff40a7b6177c9b9bdc86d21c39f31a13ad9e56881650f65d9a3bb1
%global snapdate 20230519
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           nyx-utils
Version:        1.5.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Command line utilities for the webOS hardware portability layer
License:        Apache-2.0
URL:            https://github.com/webosose/nyx-utils
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc-c++
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(nyx)
BuildRequires:  systemd-rpm-macros

%description
nyx-cmd queries and controls the devices that Nyx, the webOS hardware
portability layer, exposes: system, device and OS information, battery,
charger, LEDs, keys, touch panel and GPS. Each device type is a plugin.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
export libdir=%{_libdir}
export webos_pkgconfigdir=%{_libdir}/pkgconfig
export webos_runtimeinfodir=%{_rundir}
# See the top: the plugins need nyx-cmd's symbols. %%set_build_flags in
# %%cmake keeps an LDFLAGS that is already set.
export LDFLAGS="%{build_ldflags} -Wl,--export-dynamic"
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5
%cmake_build

%install
%cmake_install
install -d %{buildroot}%{_unitdir}
mv %{buildroot}%{_sysconfdir}/systemd/system/nyx-utils.service %{buildroot}%{_unitdir}/
rm -r %{buildroot}%{_sysconfdir}/systemd %{buildroot}%{_sysconfdir}/init %{buildroot}%{_sysconfdir}/event.d

%post
%systemd_post nyx-utils.service

%preun
%systemd_preun nyx-utils.service

%postun
%systemd_postun nyx-utils.service

%files
%license LICENSE
%doc README.md
%{_bindir}/nyx-cmd
%{_libdir}/nyx/nyxcmd/
%{_unitdir}/nyx-utils.service

%changelog
* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.5.0^20230519git67178dd-1
- Package nyx-utils 1.5.0 (submissions/9)
