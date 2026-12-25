# The systemd units and environment file that start Luna Surface Manager,
# the webOS compositor, for the LuneOS card shell (Caspian, factory#101).
#
# Ported from meta-webos-ports (branch wrynose): the units LuneOS installs
# with luna-surfacemanager and the default surface-manager.env from
# luna-surfacemanager-conf. Each unit's header says what changed. Left out:
# - the per-machine environment files. Device settings go in
#   device-<codename> packages;
# - lsm-ready.path, .service and .target. They restart webapp-mgr and
#   maliit-server once the compositor is up, which needs webos-initscripts'
#   fake initctl, and none of the three is packaged;
# - the drop-in ordering the compositor after LuneOS's dbus-session.service,
#   which Fedora does not have.
#
# The units come from LG's Apache-2.0 meta-webos files.

Name:           luna-surfacemanager-conf
Version:        1.0
Release:        2%{?dist}
Summary:        Configuration and systemd units for Luna Surface Manager
License:        Apache-2.0
URL:            https://github.com/webOS-ports/meta-webos-ports
Source0:        surface-manager.service
Source1:        surface-manager-daemon.service
Source2:        surface-manager.env
Source3:        luna-surfacemanager-conf.sysusers
BuildArch:      noarch

BuildRequires:  systemd-rpm-macros
# No Requires on luna-surfacemanager-base: it requires this package, as in
# LuneOS, and the loop would leave neither installable on its own.

%description
The surface-manager and surface-manager-daemon systemd units that start Luna
Surface Manager, the webOS Wayland compositor, its default environment file,
and the compositor group that owns its Wayland socket directory.

%prep

%build

%install
install -Dpm 0644 %{SOURCE0} %{buildroot}%{_unitdir}/surface-manager.service
install -Dpm 0644 %{SOURCE1} %{buildroot}%{_unitdir}/surface-manager-daemon.service
install -Dpm 0644 %{SOURCE2} %{buildroot}%{_sysconfdir}/surface-manager.d/surface-manager.env
install -Dpm 0644 %{SOURCE3} %{buildroot}%{_sysusersdir}/luna-surfacemanager-conf.conf

%post
%systemd_post surface-manager.service surface-manager-daemon.service

%preun
%systemd_preun surface-manager.service surface-manager-daemon.service

# No %%postun: %%systemd_postun is empty in Fedora 45, and restarting the
# compositor on an update (%%systemd_postun_with_restart) would end the
# session.

%files
%dir %{_sysconfdir}/surface-manager.d
%config(noreplace) %{_sysconfdir}/surface-manager.d/surface-manager.env
%{_sysusersdir}/luna-surfacemanager-conf.conf
%{_unitdir}/surface-manager.service
%{_unitdir}/surface-manager-daemon.service

%changelog
* Fri Dec 25 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0-2
- Document WEBOS_COMPOSITOR_ALPHA_BUFFER in surface-manager.env

* Mon Dec 07 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0-1
- Package the Luna Surface Manager systemd units and environment file from
  meta-webos-ports
