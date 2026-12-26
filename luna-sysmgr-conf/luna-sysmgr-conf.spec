# The platform settings that LunaSysMgrCommon reads, for the LuneOS card
# shell (Caspian, factory#101; packages#99). The one that matters most is
# [Hardware] Type=device in /etc/palm/luna-platform.conf. Without it the
# library reports a desktop, and luna-displaymanager never blanks, locks or
# suspends on idle and ignores the light sensor.
#
# Source: the files meta-webos-ports (branch wrynose, commit bc662a2) installs
# with meta-luneos/recipes-webos-owo/luna-sysmgr-conf (PV 3.1). The recipe
# was last changed in commit 01fb90e. It installs three files, all here:
# - luna-platform.conf, the generic template, changed as its header says:
#   DPI=0 and GridUnit=0 are left out. LuneOS's luneos-device-config
#   rewrites them at boot, which nothing does here, and LunaSysMgrCommon
#   would use the 0s as they are;
# - lunaAnimations-platform.conf, unchanged. LunaSysMgrCommon's
#   AnimationSettings reads it, and the shell's reticle and luna-appmanager
#   use those;
# - defaultPreferences-platform.txt, unchanged and empty. luna-sysservice
#   reads it after luna-init's defaultPreferences.txt.
# Also here: localization.schema, the JSON schema LunaSysMgrCommon's
# Localization reads from /etc/palm/schemas to check a locale's strings file.
# It is conf/localization.schema in webOS-ports/luna-sysmgr (master, commit
# 60c7056), unchanged. LuneOS gets it from luna-sysmgr, the old system manager
# this repository does not package; nothing else here installs it, and
# without it no translated string of the library's loads (packages#85).
# Left out: luna-platform-not-in-use.conf, which the recipe does not
# install, and the per-machine images directory, which no generic machine
# has.
#
# Generic and per-device: this package ships what is right for any
# touchscreen phone. Display size is 0, so the shell uses the screen it
# has. DPI and GridUnit stay at the library's defaults. The light sensor is
# off. A device package sets the per-device values in
# /etc/palm/luna-<hardware>.conf, which LunaSysMgrCommon loads after this
# file; luna-platform.conf's header lists them and how <hardware> is found.
#
# Conflicts: none. luna-displaymanager owns /etc/palm/luna.conf and
# luna-init owns defaultPreferences.txt; no other package installs these
# three files or the schema. /etc/palm is shared, as in the other webOS packages.
#
# Licence: Apache-2.0, the recipe's LICENSE. Only lunaAnimations-platform.conf
# carries a licence header (LG's). Upstream ships no licence text with the
# files.

Name:           luna-sysmgr-conf
Version:        3.1
Release:        2%{?dist}
Summary:        Platform settings for the webOS system manager
License:        Apache-2.0
URL:            https://github.com/webOS-ports/meta-webos-ports
Source0:        luna-platform.conf
Source1:        lunaAnimations-platform.conf
Source2:        defaultPreferences-platform.txt
Source3:        localization.schema
BuildArch:      noarch

%description
The platform settings that LunaSysMgrCommon and luna-sysservice read in
/etc/palm: luna-platform.conf, which marks the system as a device rather
than a desktop and holds the generic display and hardware defaults, the
animation timings in lunaAnimations-platform.conf, and the empty platform
preferences in defaultPreferences-platform.txt. Also the JSON schema the
library checks a locale's strings file against. Device packages add their
own values in /etc/palm/luna-<hardware>.conf.

%prep

%build

%install
install -Dpm0644 -t %{buildroot}%{_sysconfdir}/palm \
    %{SOURCE0} %{SOURCE1} %{SOURCE2}
install -Dpm0644 -t %{buildroot}%{_sysconfdir}/palm/schemas %{SOURCE3}

%files
%dir %{_sysconfdir}/palm
%config(noreplace) %{_sysconfdir}/palm/defaultPreferences-platform.txt
%config(noreplace) %{_sysconfdir}/palm/luna-platform.conf
%config(noreplace) %{_sysconfdir}/palm/lunaAnimations-platform.conf
%dir %{_sysconfdir}/palm/schemas
%{_sysconfdir}/palm/schemas/localization.schema

%changelog
* Sat Dec 26 2026 Pinniped OS <noreply@pinniped-os.invalid> - 3.1-2
- Add localization.schema, which LunaSysMgrCommon needs to load translated
  strings

* Sat Dec 12 2026 Pinniped OS <noreply@pinniped-os.invalid> - 3.1-1
- Package the generic luna-sysmgr platform settings from meta-webos-ports,
  with [Hardware] Type=device and without the DPI and GridUnit placeholders
