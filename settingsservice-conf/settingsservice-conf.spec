# settingsservice-conf, the defaults and setting descriptions that
# SettingsService loads, for the LuneOS card shell (Caspian, factory#101;
# packages#84).
#
# Source: LG's webosose/webos-settingsservice-conf at submissions/11, the tag
# meta-webos-ports (branch wrynose) builds (meta-luneos/recipes-webos-ose/
# settingsservice-conf, WEBOS_VERSION 1.0.0-11). The recipe names the tag
# object, 8e3694a; this pins the commit it points to.
#
# Built as meta-webos-ports builds it (webos_cmake), with one change: at
# configure time, upstream's CMakeLists.txt unpacks a bundled Python BSON
# module (files/scripts/bson.tar.gz) and runs convert.py with "python" to
# regenerate the description*.bson files from their JSON. This spec removes
# that step and the bundled module, and regenerates the files in %%build
# with Fedora's python3-bson instead, the same way convert.py does
# ({"BSON": <the JSON>}). The regeneration matters: the committed
# description.bson and description.categorykeysmap.bson are older than
# their JSON and lack keys, among them sound/soundOutputList and
# soundInputList. For description.map, whose BSON is current, the
# regenerated file is byte for byte the committed one.
#
# Added here: settingsservice.allow, from meta-webos-ports'
# settingsservice-conf.bbappend (meta-luneos, MIT). It lists the keys any
# client may read from SettingsService without the private API, such as
# localeInfo, which Luna Surface Manager reads, and the sound keys audiod
# needs. Without it every system service gets "Access denied".

%global commit 6e2772bf71d1c2f00f6bae4a1416c547a7d728eb
%global sha256 5a9aa35a6c873c116396e4a35a04db05679a9aac4ec532a08a3b5c9caaec3179
%global snapdate 20230508
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           settingsservice-conf
Version:        1.0.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Default settings for the webOS settings service
# Apache-2.0: everything from webos-settingsservice-conf.
# MIT: settingsservice.allow, from meta-webos-ports.
License:        Apache-2.0 AND MIT
URL:            https://github.com/webosose/webos-settingsservice-conf
Source0:        %{url}/archive/%{commit}/webos-settingsservice-conf-%{commit}.tar.gz
Source1:        settingsservice.allow
Source2:        COPYING.MIT
BuildArch:      noarch

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
# Nothing is compiled, but project() enables C and C++ and fails without a
# compiler.
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  python3
BuildRequires:  python3-bson

%description
The default system settings, the setting descriptions (as JSON and BSON),
the locale and country lists, and the file cache rules that SettingsService,
the webOS settings service, loads from /etc/palm, with the list of settings
any client may read.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n webos-settingsservice-conf-%{commit}
sed -i '/execute_process(COMMAND ${PROJECT_SOURCE_DIR}\/files\/scripts\/generates_ex.sh)/d' CMakeLists.txt
! grep -q generates_ex CMakeLists.txt
rm files/scripts/bson.tar.gz
cp -p %{SOURCE2} .

%build
pushd files/default-settings
for f in description description.map description.categorykeysmap; do
    python3 -c 'import bson, json, sys
with open(sys.argv[1] + ".json") as j, open(sys.argv[1] + ".bson", "wb") as b:
    b.write(bson.encode({"BSON": json.load(j)}))' "$f"
done
popd
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5
%cmake_build

%install
%cmake_install
install -pm0644 %{SOURCE1} %{buildroot}%{_sysconfdir}/palm/settingsservice.allow

# Nothing may land outside /etc.
test "$(ls %{buildroot})" = "etc"

%files
%license LICENSE COPYING.MIT
%doc README.md
%dir %{_sysconfdir}/palm
%config(noreplace) %{_sysconfdir}/palm/countryGroupList.json
%config(noreplace) %{_sysconfdir}/palm/countryList.json
%config(noreplace) %{_sysconfdir}/palm/countryRegionList.json
%config(noreplace) %{_sysconfdir}/palm/defaultSettings.json
%config(noreplace) %{_sysconfdir}/palm/defaultTimeZone.json
%config(noreplace) %{_sysconfdir}/palm/description.bson
%config(noreplace) %{_sysconfdir}/palm/description.categorykeysmap.bson
%config(noreplace) %{_sysconfdir}/palm/description.categorykeysmap.json
%config(noreplace) %{_sysconfdir}/palm/description.json
%config(noreplace) %{_sysconfdir}/palm/description.map.bson
%config(noreplace) %{_sysconfdir}/palm/description.map.json
%config(noreplace) %{_sysconfdir}/palm/dimensionFormat.json
%config(noreplace) %{_sysconfdir}/palm/languageStyle.json
%config(noreplace) %{_sysconfdir}/palm/locale.json
%config(noreplace) %{_sysconfdir}/palm/settingsservice.allow
%config(noreplace) %{_sysconfdir}/palm/settingsservice.conf
%dir %{_sysconfdir}/palm/settings
%config(noreplace) %{_sysconfdir}/palm/settings/fileCacheSchema.json
%config(noreplace) %{_sysconfdir}/palm/settings/prefsFileWriterRule.json

%changelog
* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.0^20230508git6e2772b-1
- Package the SettingsService defaults from webos-settingsservice-conf, with
  LuneOS's settingsservice.allow
