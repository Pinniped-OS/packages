# luna-init, the default locale, region, timezone and preference files
# that luna-sysservice (com.webos.service.systemservice) reads at start,
# for the LuneOS card shell (Caspian, factory#101).
#
# Source: webOS-ports/luna-init at the commit meta-webos-ports (branch
# wrynose) builds (meta-luneos/recipes-webos-ose/luna-init, PV 2.0.1-12).
# The fork has no tags, so this pins the commit.
#
# Built as meta-webos-ports builds it (webos_cmake): the build generates
# ext-timezones.json from tzdata through Python's pytz and checks every
# shipped file with upstream's validator.
#
# Paths: the files go where luna-sysservice looks for them, which is the
# webOS layout, not the FHS one: /etc/palm, /usr/palm/ext-timezones.json and
# /usr/lib/luna/customization. The last one is set by hand: webOS.cmake
# derives it from the library directory, which is lib64 on Fedora, and
# LuneOS uses /usr/lib/luna on every architecture. luna-sysservice's spec
# sets the same path.
#
# Left out: the fonts in files/conf/fonts/fonts.tgz, which the recipe
# unpacks into luna-init-fonts. CMake does not install them, and the
# tarball's fonts and their licences are not reviewed here. The two font
# list XML files that CMake does install are kept.

%global commit 24eb8b39876af44f642c0d85abca7fd1b4f09b4c
%global sha256 cff17b37b89918de910d53f554bb188d3e651dc93cbaf32ec6824a87dc21ff64
%global snapdate 20261105
%global shortcommit %(c=%{commit}; echo ${c:0:7})

%global sysmgr_datadir %{_prefix}/lib/luna

Name:           luna-init
Version:        2.0.1^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Default locale, timezone and preference files for webOS
License:        Apache-2.0
URL:            https://github.com/webOS-ports/luna-init
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
BuildArch:      noarch

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  python3
BuildRequires:  python3-pytz

%description
The default locale and region lists, the extended timezone list, the
mobile country code table, the default system preferences, the command
and resource handler table and the default launcher layout that webOS
system services read, from LuneOS.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
export webos_sysmgr_datadir=%{sysmgr_datadir}
export PYTHON=%{python3}
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5
%cmake_build

%install
%cmake_install

%check
%ctest

%files
%license LICENSE
%doc README.md
%dir %{_sysconfdir}/palm
%config(noreplace) %{_sysconfdir}/palm/CustomerCareNumber.txt
%config(noreplace) %{_sysconfdir}/palm/command-resource-handlers.json
%config(noreplace) %{_sysconfdir}/palm/default-dock-positions.json
%config(noreplace) %{_sysconfdir}/palm/default-launcher-page-layout.json
%config(noreplace) %{_sysconfdir}/palm/defaultPreferences.txt
%config(noreplace) %{_sysconfdir}/palm/locale.txt
%config(noreplace) %{_sysconfdir}/palm/mccInfo.json
%config(noreplace) %{_sysconfdir}/palm/region.json
%dir %{_prefix}/palm
%{_prefix}/palm/ext-timezones.json
%dir %{sysmgr_datadir}
%dir %{sysmgr_datadir}/customization
%{sysmgr_datadir}/customization/cust-preferences.txt
%{_datadir}/fonts/webos-fallback-fonts.xml
%{_datadir}/fonts/webos-system-fonts.xml

%changelog
* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 2.0.1^20261105git24eb8b3-1
- Package luna-init 2.0.1, without the fonts tarball
