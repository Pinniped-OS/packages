# Audio configuration for x86_64 Chromebooks running UEFI firmware
# (MrChromebox's Full ROM), from WeirdTreeThing's chromebook-linux-audio
# and the UCM overlay that its setup-audio script clones,
# alsa-ucm-conf-cros. Files only: nothing from setup-audio runs, at build
# time or on the installed system, and there are no scriptlets.
#
# What is packaged, and what is left out
# --------------------------------------
# Both repositories are BSD-3-Clause. chromebook-linux-audio is
# "Copyright (c) 2023, WeirdTreeThing"; alsa-ucm-conf-cros keeps upstream
# alsa-ucm-conf's "Copyright (c) 2019, Advanced Linux Sound Architecture
# (ALSA) project". Both licence texts ship, renamed apart.
#
# Left out:
#   - blobs/: the "fixed" SOF topologies (ADL, MTL) and the AMD Mendocino
#     SOF firmware and topology. The repository says nothing about where they
#     were built from or under what licence; WeirdTreeThing's copyright on
#     the repository does not cover SOF or AMD binaries. The Intel ones
#     would also replace files owned by alsa-sof-firmware: setup-audio only
#     writes them where a file of that name exists, as
#     intel/sof-tplg/sof-adl-rt1019-rt5682.tplg.xz and, through Fedora's
#     intel/sof-ace-tplg entry (a single path, not a directory of files, in
#     the package's file list), intel/sof-ipc4-tplg/sof-mtl-rt5650.tplg.xz
#     and sof-mtl-rt1019-rt5682.tplg.xz.
#   - conf.d/sof-glkda7219ma (the override for Geminilake with DA7219):
#     alsa-ucm owns conf.d/sof-glkda7219ma/sof-glkda7219ma.conf, a symlink to
#     ../../Intel/sof-glkda7219max/sof-glkda7219max.conf. setup-audio's
#     "cp -r" writes through that symlink and overwrites alsa-ucm's file.
#     A package can't do that, and the override's HiFi.conf alone would never
#     load, because alsa-lib follows the symlink and reads HiFi.conf from
#     Intel/sof-glkda7219max/.
#   - snd-sof.conf (snd-intel-dspcfg dsp_driver=3): setup-audio installs it
#     only when sys_vendor is not "Google" (some HP boards on stock firmware)
#     and on Meteor Lake. MrChromebox firmware reports "Google", and the
#     kernel's intel-dsp-config table already picks SOF for Google machines
#     on Geminilake, Comet Lake, Jasper Lake, Tiger Lake, Alder Lake,
#     Raptor Lake and Meteor Lake.
#   - The Bay Trail, Braswell and Broadwell choice between SST and SOF
#     (snd-sst.conf, hifi2-sof.conf): setup-audio asks the user, and the SOF
#     variant turns on sof_debug=1.
#   - AMD: setup-audio only installs the Mendocino blobs (left out above)
#     and prints a kernel warning for Stoney Ridge. The UCM for AMD
#     Chromebooks (acp3x*, acpd7219m98357) is upstream in alsa-ucm already.
#     So there is no AMD subpackage.
#
# Changed from upstream:
#   - snd-avs.conf without "options snd-intel-dspcfg dsp_driver=4". That
#     option applies to every Intel HDA controller, not only Chromebooks,
#     and AVS drives only some of them (Skylake, Kaby Lake, Apollo Lake and
#     the few others intel-dsp-config gives to SST). On Linux 7.3 it isn't
#     needed: intel-dsp-config returns SST for Google machines on Skylake,
#     Kaby Lake and Apollo Lake, the old SST "skylake" driver is gone, and
#     snd-soc-avs probes on SST as well as AVS.
#
# Generic image or hardware tag
# -----------------------------
# Harmless on other machines (chromebook-audio-intel-sof,
# chromebook-audio-intel-avs):
#   - ALSA loads conf.d/<card driver>/... only for a sound card with that
#     driver name. Every conf.d directory added here (sof-rt5682,
#     sof-da7219, sof-nau8825, sof-cs42l42, sof-ssp_amp, ...) is new to
#     Fedora's alsa-ucm 1.2.16.1, so without this package those cards have no
#     UCM at all. The names come from SOF's I2S machine drivers, which are
#     used by Chromebooks and Intel reference boards.
#   - platforms/intel-sof/platform.conf sets its variables only when
#     product_family is Google_Octopus, Hatch, Puff, Volteer, Brya, Brask,
#     Brox, Nissa, Trulo or Rex. The exception is Jasper Lake, which has no
#     product_family and is matched on the PCI ID of 00:00.0 (0x4e22,
#     0x4e12, 0x4e26), so a non-Chromebook Jasper Lake with one of the cards
#     above would pick up the Chromebook layout.
#   - codecs/... files are only read when one of those conf.d files
#     includes them.
#   - The conf.d/avs_*/avs_*.conf overrides sit beside Fedora's per-board
#     files in the same directories. alsa-lib looks for
#     conf.d/<driver>/<long name>.conf before conf.d/<driver>/<driver>.conf
#     (ucm2/ucm.conf), so on the boards alsa-ucm names (Atlas, Coral, Eve,
#     Soraka, Cave, Lars, Chell) Fedora's file still wins, as it does with
#     setup-audio. The avs_* card names only exist with
#     snd-soc-avs obsolete_card_names=1, which Fedora's kernel doesn't set
#     (CONFIG_SND_SOC_INTEL_AVS_CARDNAME_OBSOLETE is off), so these files
#     are inert without chromebook-audio-intel-avs-options.
#   - The Raptor Lake topology symlinks add firmware names Fedora lacks
#     (sof-rpl-<codecs>.tplg.xz pointing at the identical sof-adl file). The
#     kernel only asks for them on Raptor Lake boards with those I2S codecs.
#     Alder Lake and Raptor Lake default to IPC3 in Linux 7.3
#     (sound/soc/sof/intel/pci-tgl.c), so it reads them from intel/sof-tplg/.
#
# Not harmless: these are module-wide, and modprobe.d can't match on DMI or
# PCI IDs, so they apply to every machine that loads the module.
#   - chromebook-audio-intel-sof-options: snd_sof_intel_hda_generic
#     dmic_num=4 replaces the DMIC count read from the NHLT table on every
#     Intel laptop that uses SOF. setup-audio sets it on Alder Lake,
#     Raptor Lake and Twin Lake Chromebooks only.
#   - chromebook-audio-intel-avs-options: snd-soc-avs ignore_fw_version=1 and
#     obsolete_card_names=1 change any machine on the AVS driver, and the
#     blacklist turns off the MAX98357A speaker amplifier on any AVS
#     machine that has one. On Chromebooks that blacklist is the point: AVS
#     has no volume limiter for that amplifier, and setup-audio blacklists it
#     by default to protect the speakers.
#   - chromebook-audio-wireplumber: one rule raises api.alsa.headroom to 2048
#     on every ALSA output; the other turns off the Pro Audio profile on
#     every card whose name starts with sof, avs or acp, which includes most
#     current Intel and AMD laptops.

%global cla_commit 84b700e271145df82ae71d0497af11705a2bb166
%global cla_sha256 2617540e84539820d942adf1cd3c3fb72c2b1e182e2162be940a5468f608492c
%global ucm_commit 109a49349d5a9cd1a3a3e42c88da67453bc35ce9
%global ucm_sha256 d83d7553a0763b002c814015d31a786c653e46a143bfe28d7c2c201f8a5345c6
%global snapdate 20261005
%global shortcommit %(c=%{cla_commit}; echo ${c:0:7})

%global ucm2 %{_datadir}/alsa/ucm2
%global modprobedir %{_prefix}/lib/modprobe.d
%global sof_tplg %{_prefix}/lib/firmware/intel/sof-tplg

# Raptor Lake Chromebooks load sof-rpl-<x>.tplg, the same file as
# sof-adl-<x>.tplg, and alsa-sof-firmware ships only the ADL name. From
# adl_sof_config in setup-audio, less rt711, which Fedora already has under
# both names.
%global rpl_tplgs cs35l41 max98357a-rt5682-4ch max98357a-rt5682 max98360a-da7219 max98360a-nau8825 max98360a-rt5682-2way max98360a-rt5682-4ch max98360a-rt5682 max98373-nau8825 max98390-rt5682 max98390-ssp2-rt5682-ssp0 nau8825 rt1019-nau8825 rt1019-rt5682 rt5682 sdw-max98373-rt5682

Name:           chromebook-audio
Version:        0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Audio configuration for x86_64 Chromebooks
License:        BSD-3-Clause
URL:            https://github.com/WeirdTreeThing/chromebook-linux-audio
Source0:        %{url}/archive/%{cla_commit}/chromebook-linux-audio-%{cla_commit}.tar.gz
Source1:        https://github.com/WeirdTreeThing/alsa-ucm-conf-cros/archive/%{ucm_commit}/alsa-ucm-conf-cros-%{ucm_commit}.tar.gz
BuildArch:      noarch
# Only to check that the topology symlinks point at files Fedora ships.
BuildRequires:  alsa-sof-firmware

Requires:       %{name}-intel-sof = %{version}-%{release}
Requires:       %{name}-intel-avs = %{version}-%{release}

%description
UCM configuration for the sound cards of x86_64 Intel Chromebooks, from
WeirdTreeThing's chromebook-linux-audio. This package pulls in the parts
that only act on Chromebook sound cards. The module options and the
WirePlumber rules, which apply to every machine, are in separate packages.

%package intel-sof
Summary:        UCM configuration for Intel SOF Chromebooks
# Includes /common/pcm/split.conf, /codecs/da7219/init.conf and
# /codecs/hda/hdmi.conf from alsa-ucm, and owns no directory alsa-ucm owns.
Requires:       alsa-ucm
Requires:       alsa-sof-firmware

%description intel-sof
UCM configuration for the I2S sound cards of Intel Chromebooks on the
Sound Open Firmware driver (Geminilake, Comet Lake, Jasper Lake, Tiger Lake,
Alder Lake, Raptor Lake, Twin Lake and Meteor Lake), and the Raptor Lake
topology names that point at the matching Alder Lake topologies.

%package intel-avs
Summary:        UCM configuration for Intel AVS Chromebooks
Requires:       alsa-ucm

%description intel-avs
UCM configuration for the sound cards of Skylake, Kaby Lake and Apollo
Lake Chromebooks on the AVS driver, for boards that alsa-ucm has no
configuration for. The cards only get these names with the AVS module
options in chromebook-audio-intel-avs-options.

%package intel-sof-options
Summary:        SOF module options for Alder Lake Chromebooks
Requires:       kmod

%description intel-sof-options
Sets the SOF HDA driver's digital microphone count to 4, as ChromeOS does
on Alder Lake, Raptor Lake and Twin Lake Chromebooks. The option applies to
every machine on the SOF driver.

%package intel-avs-options
Summary:        AVS module options for Skylake to Apollo Lake Chromebooks
Requires:       kmod
Requires:       %{name}-intel-avs = %{version}-%{release}

%description intel-avs-options
Module options for the AVS driver on Skylake, Kaby Lake and Apollo Lake
Chromebooks: the card names the UCM configuration expects, no firmware
version check, and the MAX98357A speaker amplifier turned off, because the
AVS driver has no volume limiter for it. The options apply to every machine
on the AVS driver.

%package wireplumber
Summary:        WirePlumber rules from chromebook-linux-audio
Requires:       wireplumber

%description wireplumber
WirePlumber rules from chromebook-linux-audio: a larger ALSA headroom on
every output, against overruns, and no Pro Audio profile on SOF, AVS and
ACP cards. Both apply to every machine.

%prep
echo "%{cla_sha256}  %{SOURCE0}" | sha256sum -c
echo "%{ucm_sha256}  %{SOURCE1}" | sha256sum -c
%setup -q -c -n %{name}-%{version} -a 1
mv chromebook-linux-audio-%{cla_commit} cla
mv alsa-ucm-conf-cros-%{ucm_commit} ucm
cp -p cla/LICENSE LICENSE.chromebook-linux-audio
cp -p ucm/LICENSE LICENSE.alsa-ucm-conf-cros
cp -p cla/README.md README.chromebook-linux-audio.md
cp -p ucm/README.md README.alsa-ucm-conf-cros.md

%build

%install
# SOF: the ucm2/ tree, which adds files only (see the comment at the top).
install -d %{buildroot}%{ucm2}
cp -pr ucm/ucm2/. %{buildroot}%{ucm2}/

# AVS: the overrides, less sof-glkda7219ma.
for dir in ucm/overrides/avs_*; do
    name=$(basename "${dir}")
    install -d %{buildroot}%{ucm2}/conf.d/${name}
    install -pm0644 "${dir}"/*.conf %{buildroot}%{ucm2}/conf.d/${name}/
done

install -d %{buildroot}%{sof_tplg}
for tplg in %{rpl_tplgs}; do
    test -e %{sof_tplg}/sof-adl-${tplg}.tplg.xz
    test ! -e %{sof_tplg}/sof-rpl-${tplg}.tplg.xz
    ln -s sof-adl-${tplg}.tplg.xz %{buildroot}%{sof_tplg}/sof-rpl-${tplg}.tplg.xz
done
# ChromeOS points the ADL MAX98360A and CS42L42 topology at the RT5682 one.
test -e %{sof_tplg}/sof-adl-max98360a-rt5682.tplg.xz
test ! -e %{sof_tplg}/sof-adl-max98360a-cs42l42.tplg.xz
ln -s sof-adl-max98360a-rt5682.tplg.xz \
    %{buildroot}%{sof_tplg}/sof-adl-max98360a-cs42l42.tplg.xz

install -d %{buildroot}%{modprobedir}
install -pm0644 cla/conf/sof/adl-sof.conf \
    %{buildroot}%{modprobedir}/chromebook-audio-sof.conf
# Without dsp_driver=4; see the comment at the top.
grep -v 'dsp_driver' cla/conf/avs/snd-avs.conf \
    > %{buildroot}%{modprobedir}/chromebook-audio-avs.conf
chmod 0644 %{buildroot}%{modprobedir}/chromebook-audio-avs.conf
install -pm0644 cla/conf/avs/avs-max98357a.conf \
    %{buildroot}%{modprobedir}/chromebook-audio-avs-max98357a.conf

install -d %{buildroot}%{_datadir}/wireplumber/wireplumber.conf.d
install -pm0644 cla/conf/common/51-*.conf \
    %{buildroot}%{_datadir}/wireplumber/wireplumber.conf.d/

%files
%license LICENSE.chromebook-linux-audio LICENSE.alsa-ucm-conf-cros
%doc README.chromebook-linux-audio.md README.alsa-ucm-conf-cros.md

%files intel-sof
%license LICENSE.alsa-ucm-conf-cros
%{ucm2}/codecs/cs42l42/
%{ucm2}/codecs/max98357a/
%{ucm2}/codecs/max98373/
%{ucm2}/codecs/max98390/
%{ucm2}/codecs/nau8825/
%{ucm2}/codecs/rt1011/
%{ucm2}/codecs/rt1015/
%{ucm2}/codecs/rt1015p/
%{ucm2}/codecs/rt1019/
%{ucm2}/codecs/rt1019p/
%{ucm2}/codecs/rt5682s/
%{ucm2}/codecs/hda/hdmi234.conf
%{ucm2}/codecs/hda/hdmi2345.conf
%{ucm2}/codecs/hda/hdmi345.conf
%{ucm2}/codecs/hda/hdmi567.conf
%{ucm2}/conf.d/sof-*/
%{ucm2}/platforms/intel-sof/
%{sof_tplg}/sof-rpl-*.tplg.xz
%{sof_tplg}/sof-adl-max98360a-cs42l42.tplg.xz

%files intel-avs
%license LICENSE.alsa-ucm-conf-cros
%{ucm2}/conf.d/avs_*/avs_*.conf
%{ucm2}/conf.d/avs_*/HiFi.conf

%files intel-sof-options
%license LICENSE.chromebook-linux-audio
%{modprobedir}/chromebook-audio-sof.conf

%files intel-avs-options
%license LICENSE.chromebook-linux-audio
%{modprobedir}/chromebook-audio-avs.conf
%{modprobedir}/chromebook-audio-avs-max98357a.conf

%files wireplumber
%license LICENSE.chromebook-linux-audio
%{_datadir}/wireplumber/wireplumber.conf.d/51-disable-pro-audio.conf
%{_datadir}/wireplumber/wireplumber.conf.d/51-increase-headroom.conf

%changelog
* Sun Dec 06 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0^20261005git84b700e-1
- Package the UCM, topology names, module options and WirePlumber rules
  from chromebook-linux-audio 84b700e and alsa-ucm-conf-cros 109a493
