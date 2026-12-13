# Shared layer for Qualcomm phones: the dependencies and configuration that
# every Qualcomm overlay would otherwise repeat. A port of Nura's soc-qcom
# (postmarketOS pmaports, device/community/soc-qcom, pkgver 17), with
# soc-qcom's own split into -modem, -qbootctl and -vulkan.
#
# Provenance and licence
# ----------------------
# Every file below is byte for byte what pmaports commit
# 3d8964053247445c8e67910664266d9421c533ca ships in
# device/community/soc-qcom, and matches the sha512sums in its APKBUILD:
#   Source0  51-qcom.conf
#   Source1  UPower.conf
#   Source2  call_audio_idle_suspend_workaround.sh
#   Source3  call-audio-idle-suspend-workaround.service
#   Source4  modem-gnss.service
#   Source5  LICENSE.pmaports (the repository's LICENSE)
# The built script differs from Source2 only in its first line: rpm's
# brp-mangle-shebangs rewrites #!/bin/sh to #!/usr/bin/sh.
# pmaports is GPL-3.0: its LICENSE is the GPL version 3 text, and these files
# carry no licence header of their own. The soc-qcom APKBUILD declares
# license="BSD-3-Clause". The two don't agree, so the tag follows the
# repository's licence, the more restrictive of the two. If pmaports confirms
# BSD-3-Clause for these files, change the tag and ship that text instead.
#
# What is packaged
# ----------------
#   qcom-common          UPower: power off at a critical battery instead of
#                        sleeping (soc-qcom's UPower.conf, installed as a
#                        UPower.conf.d fragment); WirePlumber: ALSA node
#                        properties for Qualcomm sound cards (51-qcom.conf).
#   qcom-common-modem    modem-gnss.service, and the modem packages.
#   qcom-common-qbootctl The qbootctl package, which ships the unit that marks
#                        a boot as successful.
#   qcom-common-vulkan   Mesa's freedreno Vulkan driver.
#   qcom-common-call-audio  The call-audio idle suspend workaround. soc-qcom
#                        calls it "pulseaudio" and installs it when PulseAudio
#                        is present. Fedora uses PipeWire, so it is named for
#                        what it does and installed when PipeWire is present.
#
# No unit is enabled and no preset is shipped, as in chromebook-audio and
# connman. An image enables, from this package:
#   systemctl enable modem-gnss.service
#   systemctl --global enable call-audio-idle-suspend-workaround.service
# and, from the packages these require, the units they ship (tqftpserv,
# qbootctl, q6voiced, msm-modem-uim-selection and bootmac).
#
# Dependencies soc-qcom has that this package does not
# ----------------------------------------------------
# Checked on 2026-12-13 against Fedora 45 (fedora and updates) and the Copr
# repositories pocketblue/common, pocketblue/sdm845, pocketblue/sc7280,
# pocketblue/sm8250, pocketblue/sm8150, pocketblue/extra,
# pocketblue/droid-juicer, @mobility/common, @mobility/sdm845,
# @mobility/sc7280, @mobility/msm8916, @mobility/gnome-mobile and
# @mobility/pinephones, for aarch64:
#   - swclock-offset  (soc-qcom requires it): in none of them. Needs a package
#     (#21).
#   - 81voltd         (soc-qcom-modem requires it): in none of them. Needs a
#     package (#21).
#   - msm-modem       (soc-qcom-modem requires it): in none of them. The issue
#     doesn't list it as missing. Needs a package, or a check that Fedora's
#     ModemManager and libqmi make it unnecessary.
# Add each to Requires, in the package soc-qcom has it in, once it exists.
# Until then an overlay that needs the missing behaviour still has to ship it
# itself.
#
# Where the real dependencies come from
# --------------------------------------
#   Fedora:                 tqftpserv, qbootctl, mesa-vulkan-drivers (which
#                           carries libvulkan_freedreno.so; Fedora has no
#                           mesa-vulkan-freedreno), ModemManager,
#                           libqmi-utils, upower, wireplumber, and the call
#                           audio tools below.
#   Copr pocketblue/common: bootmac, q6voiced, msm-modem-uim-selection.
# A plain Fedora container can't install the Copr ones, so CI's install step
# for this package needs pocketblue/common enabled.
#
# Left out
# --------
#   - soc-qcom's gstreamer subpackages (V4L2 decoder ranks in
#     GST_PLUGIN_FEATURE_RANK). The issue doesn't ask for them, and the ranks
#     are untested on Fedora's GStreamer.
#   - soc-qcom's OpenRC files and install scripts.
#   - soc-qcom's replaces for soc-qcom-sdm845, which Fedora doesn't have.
#   - qrtr, rmtfs and pd-mapper: soc-qcom doesn't require them either.
#   - Uncommenting "session.suspend-timeout-seconds = 0" in 51-qcom.conf.
#     pmaports ships it commented out, so WirePlumber's idle suspend still
#     runs and the call-audio workaround is not covered by this file.

Name:           qcom-common
Version:        0.1
Release:        1%{?dist}
Summary:        Shared dependencies and configuration for Qualcomm phones
License:        GPL-3.0-only
URL:            https://gitlab.postmarketos.org/postmarketOS/pmaports/-/tree/3d8964053247445c8e67910664266d9421c533ca/device/community/soc-qcom
Source0:        51-qcom.conf
Source1:        UPower.conf
Source2:        call_audio_idle_suspend_workaround.sh
Source3:        call-audio-idle-suspend-workaround.service
Source4:        modem-gnss.service
Source5:        LICENSE.pmaports
BuildArch:      noarch
BuildRequires:  systemd-rpm-macros

# bootmac is only in the pocketblue/common Copr, so it is a weak dependency:
# a hard Requires would make this package uninstallable (and its CI install
# step fail) wherever that Copr is off. Overlays enable the Copr.
Recommends:     bootmac
Requires:       tqftpserv
# upower owns /etc/UPower; wireplumber owns the conf.d directory below.
Requires:       upower
Requires:       wireplumber

%description
Dependencies and configuration that every Qualcomm phone shares, from Nura's
soc-qcom in postmarketOS. It makes UPower power the phone off at a critical
battery instead of sleeping, and gives WirePlumber the ALSA settings that
Qualcomm sound cards need. A device or SoC package requires it, and the
subpackages below, instead of repeating the list.

%package modem
Summary:        Modem services and configuration for Qualcomm phones
Requires:       %{name} = %{version}-%{release}
Requires:       ModemManager
Requires:       libqmi-utils
# Both only in the pocketblue/common Copr; weak for the reason given above.
Recommends:     msm-modem-uim-selection
Recommends:     q6voiced

%description modem
Pulls in the packages a Qualcomm modem needs (voice calls through q6voiced and
SIM slot selection through msm-modem-uim-selection) and ships
modem-gnss.service, which turns on the modem's GNSS engine and NMEA output
through qmicli once ModemManager is up. 81voltd and msm-modem, which
soc-qcom also requires, are not packaged yet.

%package qbootctl
Summary:        Mark the boot as successful on Qualcomm phones
Requires:       %{name} = %{version}-%{release}
Requires:       qbootctl

%description qbootctl
Pulls in qbootctl, which marks the running slot as booted successfully so the
bootloader doesn't fall back to the other slot. The unit that does it,
qbootctl.service, comes from qbootctl and is not enabled here.

%package vulkan
Summary:        Vulkan support for Qualcomm's Adreno GPU
Requires:       %{name} = %{version}-%{release}
Requires:       mesa-vulkan-drivers
Supplements:    (%{name} = %{version}-%{release} and vulkan-loader)

%description vulkan
Pulls in Mesa's freedreno Vulkan driver (turnip), which is part of
mesa-vulkan-drivers in Fedora. It installs itself on a system that has
%{name} and the Vulkan loader.

%package call-audio
Summary:        Keep call audio running on Qualcomm phones
Requires:       %{name} = %{version}-%{release}
Requires:       dbus-tools
Requires:       gawk
Requires:       pipewire-utils
Requires:       procps-ng
Requires:       psmisc
Supplements:    (%{name} = %{version}-%{release} and pipewire)

%description call-audio
A user service, call-audio-idle-suspend-workaround.service, that watches
ModemManager's call state on the system bus. When a call starts it adds
pw-loopback sinks and sources so the audio nodes stay running, and when the
call ends it removes them. soc-qcom ships it for PulseAudio and with a branch
for WirePlumber; the script is unchanged, and its PulseAudio branch does
nothing where PulseAudio isn't running. The service is not enabled here. It
has only been read, not run on a phone.

%prep
cp -p %{SOURCE5} LICENSE.pmaports

%build

%install
install -Dpm0644 %{SOURCE0} \
    %{buildroot}%{_datadir}/wireplumber/wireplumber.conf.d/51-qcom.conf
install -Dpm0644 %{SOURCE1} \
    %{buildroot}%{_sysconfdir}/UPower/UPower.conf.d/50-qcom-common.conf
install -Dpm0755 %{SOURCE2} \
    %{buildroot}%{_bindir}/call_audio_idle_suspend_workaround
install -Dpm0644 %{SOURCE3} \
    %{buildroot}%{_userunitdir}/call-audio-idle-suspend-workaround.service
install -Dpm0644 %{SOURCE4} \
    %{buildroot}%{_unitdir}/modem-gnss.service

%files
%license LICENSE.pmaports
%dir %{_sysconfdir}/UPower/UPower.conf.d
%config(noreplace) %{_sysconfdir}/UPower/UPower.conf.d/50-qcom-common.conf
%{_datadir}/wireplumber/wireplumber.conf.d/51-qcom.conf

%files modem
%license LICENSE.pmaports
%{_unitdir}/modem-gnss.service

%files qbootctl
%license LICENSE.pmaports

%files vulkan
%license LICENSE.pmaports

%files call-audio
%license LICENSE.pmaports
%{_bindir}/call_audio_idle_suspend_workaround
%{_userunitdir}/call-audio-idle-suspend-workaround.service

%changelog
* Sun Dec 13 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0.1-1
- Package soc-qcom 17 from pmaports 3d89640: UPower and WirePlumber
  configuration, the modem GNSS unit and the call-audio workaround, with
  -modem, -qbootctl and -vulkan subpackages
