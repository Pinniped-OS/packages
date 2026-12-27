# db8 (mojodb), the webOS JSON database, for the LuneOS card shell
# (Caspian, factory#101). It serves com.palm.db, com.palm.tempdb and
# com.webos.mediadb on the webOS system bus.
#
# Source: the webOS-ports fork at the commit meta-webos-ports (branch
# wrynose) builds (meta-luneos/recipes-webos-ose/db8, PV 3.2.0-33). The fork
# has no tags, so this pins the commit.
#
# Storage backend. meta-webos-ports, like LG's webOS OSE, builds the
# "leveldb;sandwich" backends, and db8 opens its databases with "sandwich"
# unless MOJODB_ENGINE says otherwise. This spec does the same, on Fedora's
# leveldb:
#   - LevelDB is in Fedora 45 (leveldb 1.23). Its library keeps RTTI
#     (it exports "typeinfo for leveldb::Iterator"), so LuneOS's leveldb
#     patch that turns RTTI back on is not needed.
#   - "sandwich" is LevelDB plus leveldb-tl, a header-only template library
#     that Fedora does not ship. Only db8 uses it, so its include/ directory
#     is bundled from Source1, at the gcc-4.7/v0.1.6 tag that
#     meta-webos-ports builds. Its headers are Apache-2.0 (each file says
#     so). LuneOS's four leveldb-tl patches only touch its tests and its
#     CMakeLists.txt, which are not used here.
#   - LMDB is in Fedora too, but not used: -DBUILD_LMDB switches about 30
#     code paths in the core library that LuneOS never runs, and
#     mojodb_migrate, which the maindb unit runs first, is the sandwich
#     migration tool.
#
# Built as meta-webos-ports builds it for the target: PmLogLib logging,
# the luna-service2 handler, no profiling. Unit tests are built and run in
# %%check but not shipped (LuneOS puts them in db8-tests).
#
# Units: meta-webos-ports' own (db8.service starts maindb, mediadb and
# tempdb), ported as Sources; each file's header says what changed. As the
# recipe does, the copies upstream installs to /etc/systemd/system are
# removed. db8.service is not enabled by default.
#
# Patch:
#   0001 keeps com.webos.mediadb's database in /var/db/mediadb, not LG's
#        /media/cryptofs mount. On a bootc image /media is a symlink to
#        run/media, which doesn't exist at boot, so the database never
#        opened (tried in a container). Pinniped OS specific.
#
# Upstream's error scripts go to /usr/lib/db8/bin, the path its
# configuration files and db8-maindb.sh name. They come from LG's TV
# builds: when a database fails to open they empty it (maindb first backs it
# up to /mnt/lg/cmn_data if there is room), and they call TV services that
# LuneOS doesn't have, which fail harmlessly. They are shipped as LuneOS
# ships them.
#
# Not here: loading the kinds and permissions in /etc/palm/db (the card
# shell ships some). db8 does not read that directory; configurator
# (com.palm.configurator) does, and calls db8's putKind. It is not packaged
# yet. In a container, with ls-hubd and mojodb-luna started by hand,
# luna-send as com.palm.configurator could put the card shell's two kinds
# and their permissions. The shell's appId could then put and find objects
# of them, and another appId was refused.

%global commit 2c062bb0656b5302c06b3deb16109495b51786b1
%global sha256 0a069ad2eaa50546bd6cecf1e397da827e9454ec86965927b9c2aa530853b955
%global snapdate 20261101
%global shortcommit %(c=%{commit}; echo ${c:0:7})

%global tl_commit b4f56ad18162c2e2f9acef93f0f42eac0f9f3163
%global tl_sha256 77e5c44007db61da88d407f020d330abffc16b324e7f21002c8ec70bbe86b4ee

Name:           db8
Version:        3.2.0^%{snapdate}git%{shortcommit}
Release:        2%{?dist}
Summary:        The webOS JSON database service
License:        Apache-2.0
URL:            https://github.com/webOS-ports/db8
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Source1:        https://github.com/ony/leveldb-tl/archive/%{tl_commit}/leveldb-tl-%{tl_commit}.tar.gz
Source2:        db8.service
Source3:        db8-maindb.service
Source4:        db8-mediadb.service
Source5:        db8-tempdb.service
Source6:        db8-pre-config.service
Source7:        db8-maindb.sh
Source8:        db8.conf
Patch:          0001-mediadb-keep-the-media-database-under-var-db.patch
# Under droidc the database runs as the guest's one unprivileged user, which
# owns the image's files too: trust that user's system files as root's.
Patch:          0002-db-trust-system-files-owned-by-the-database-s-own-user.patch

BuildRequires:  boost-devel
BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc-c++
BuildRequires:  gtest-devel
BuildRequires:  leveldb-devel
BuildRequires:  libicu-devel
BuildRequires:  luna-service2-rpm-macros
BuildRequires:  snappy-devel
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(PmLogLib)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gthread-2.0)
BuildRequires:  pkgconfig(luna-service2)

# leveldb-tl's headers, from Source1; see above.
Provides:       bundled(leveldb-tl) = 0.1.6
# The units need ls-hubd, and db8-maindb.sh needs stat.
Requires:       coreutils
Requires:       luna-service2%{?_isa}

%description
db8, also called mojodb, is the JSON object database of webOS. Services and
apps store objects of declared kinds in it and query them over the webOS
system bus. This package has the mojodb-luna service, which serves the
com.palm.db, com.palm.tempdb and com.webos.mediadb databases, its
libraries, configuration and systemd units. It stores data in LevelDB.

%package devel
Summary:        Development files for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Headers and pkg-config files (db8, mojodb) for building webOS services
against the db8 client and core libraries.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
echo "%{tl_sha256}  %{SOURCE1}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit} -a 1

%build
# webOS.cmake takes its install paths from these environment variables.
# The role's exeName must name the real path of mojodb-luna, which is in
# /usr/bin since Fedora merged sbin.
export libdir=%{_libdir}
export sbindir=%{_sbindir}
export webos_pkgconfigdir=%{_libdir}/pkgconfig
# The bundled leveldb-tl headers, and -fno-delete-null-pointer-checks.
# db8 passes NULL with a zero length to memcmp and memcpy (MojUtilTest's
# empty base64 case does), and GCC 16 then assumes the pointer is not NULL
# and drops the NULL check in MojRefCountRelease: test_core crashes on a
# write to address -16. The flag keeps such checks in the whole build.
export CXXFLAGS="%{build_cxxflags} -fno-delete-null-pointer-checks -isystem $PWD/leveldb-tl-%{tl_commit}/include"
# webos_use_gtest() builds gtest from its source in /usr/src/gtest, which
# Fedora doesn't ship. Give it a directory whose CMakeLists.txt makes the
# gtest and gtest_main targets from Fedora's built gtest instead.
mkdir -p gtest-shim
cat > gtest-shim/CMakeLists.txt <<'EOF'
find_package(GTest REQUIRED)
add_library(gtest INTERFACE)
target_link_libraries(gtest INTERFACE GTest::gtest)
add_library(gtest_main INTERFACE)
target_link_libraries(gtest_main INTERFACE GTest::gtest_main)
EOF
%cmake \
    -DWEBOS_GTEST_SRCDIR:PATH="$PWD/gtest-shim" \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
    -DCMAKE_SKIP_RPATH:BOOL=TRUE \
    -DWEBOS_DB8_BACKEND:STRING='leveldb;sandwich' \
    -DWEBOS_CONFIG_BUILD_TESTS:BOOL=TRUE \
    -DUSE_PMLOG:BOOL=TRUE \
    -DBUILD_LS2:BOOL=TRUE \
    -DWANT_PROFILING:BOOL=FALSE
%cmake_build

%install
%cmake_install

# Tests and test tools are run in %%check, not shipped, and so are the bus
# files of the test service.
rm -r %{buildroot}%{_libdir}/db8/tests
rm %{buildroot}%{_datadir}/luna-service2/roles.d/com.webos.db8.test.*.role.json
rm %{buildroot}%{_datadir}/luna-service2/services.d/com.webos.db8.test.*.service
rm %{buildroot}%{_datadir}/luna-service2/api-permissions.d/com.webos.service.db.test.api.json
rm %{buildroot}%{_datadir}/luna-service2/client-permissions.d/com.webos.service.db.test.perm.json

# The units are meta-webos-ports', from the Sources.
rm -r %{buildroot}%{_sysconfdir}/systemd
install -Dpm0644 -t %{buildroot}%{_unitdir} \
    %{SOURCE2} %{SOURCE3} %{SOURCE4} %{SOURCE5} %{SOURCE6}
install -Dpm0755 %{SOURCE7} %{buildroot}%{_libexecdir}/db8/db8-maindb.sh
install -Dpm0644 %{SOURCE8} %{buildroot}%{_tmpfilesdir}/db8.conf

# The error scripts, where the configuration files and db8-maindb.sh look
# for them.
# Upstream installs them 0500; mojodb-luna runs them as root either way.
install -d %{buildroot}%{_prefix}/lib/db8
mv %{buildroot}%{_libdir}/db8/bin %{buildroot}%{_prefix}/lib/db8/bin
chmod 0755 %{buildroot}%{_prefix}/lib/db8/bin/*.bash

# ls-hubd only reads bus files that a manifest lists.
%luna_service2_manifest

# Nothing may land outside /usr and /etc.
test "$(ls %{buildroot})" = "$(printf 'etc\nusr')"

%check
# Built without an RPATH, as LuneOS builds it, so the tests find the
# libraries in the buildroot.
export LD_LIBRARY_PATH=%{buildroot}%{_libdir}
# Left out:
# - The plain "leveldb" engine's MojDbSearch, MojDbDistinct, MojDbNewId and
#   gtest_db_core: its cursors return "Function not implemented" for
#   search, distinct and shard queries. db8 uses the sandwich engine, whose
#   runs of the same tests pass.
# - SystemLoadSuite.refusesOtherOwners: db8 always trusts files owned by
#   root, and the build runs as root (as in CI's containers), so the test's
#   "other owner" is the trusted one.
# One test at a time: some tests use fixed paths, such as test_core's
# /tmp/foo.
export GTEST_FILTER=-SystemLoadSuite.refusesOtherOwners
%ctest -j1 -E '^leveldb/(MojDbSearch|MojDbDistinct|MojDbNewId|gtest_db_core)$'

%post
%systemd_post db8.service db8-maindb.service db8-mediadb.service db8-tempdb.service db8-pre-config.service

%preun
%systemd_preun db8.service db8-maindb.service db8-mediadb.service db8-tempdb.service db8-pre-config.service

%postun
%systemd_postun_with_restart db8-maindb.service db8-mediadb.service db8-tempdb.service

%files
%license LICENSE
%license leveldb-tl-%{tl_commit}/LICENSE.txt
%doc README.md
%{_bindir}/mojodb-luna
%{_bindir}/mojodb_migrate
%{_libdir}/libmojocore.so.*
%{_libdir}/libmojodb.so.*
%{_libdir}/libmojoluna.so.*
%dir %{_prefix}/lib/db8
%{_prefix}/lib/db8/bin/
%{_libexecdir}/db8/
%dir %{_sysconfdir}/palm/db8
%config(noreplace) %{_sysconfdir}/palm/db8/*.conf
%dir %{_sysconfdir}/palm/backup
%config(noreplace) %{_sysconfdir}/palm/backup/backup-com.palm.db
%dir %{_sysconfdir}/palm/activities
%dir %{_sysconfdir}/palm/activities/com.palm.db
%dir %{_sysconfdir}/palm/activities/com.palm.tempdb
%dir %{_sysconfdir}/palm/activities/com.webos.mediadb
%config(noreplace) %{_sysconfdir}/palm/activities/*/*.json
%{_datadir}/luna-service2/api-permissions.d/com.webos.service.db.api.json
%{_datadir}/luna-service2/client-permissions.d/com.webos.service.db.perm.json
%{_datadir}/luna-service2/groups.d/db8.groups.json
%{_datadir}/luna-service2/manifests.d/%{name}.manifest.json
%{_datadir}/luna-service2/roles.d/com.palm.db.role.json
%{_datadir}/luna-service2/services.d/com.palm.db.service
%{_datadir}/luna-service2/services.d/com.palm.tempdb.service
%{_datadir}/luna-service2/services.d/com.webos.mediadb.service
%{_tmpfilesdir}/db8.conf
%{_unitdir}/db8.service
%{_unitdir}/db8-maindb.service
%{_unitdir}/db8-mediadb.service
%{_unitdir}/db8-pre-config.service
%{_unitdir}/db8-tempdb.service

%files devel
%{_includedir}/mojodb/
%{_libdir}/libmojocore.so
%{_libdir}/libmojodb.so
%{_libdir}/libmojoluna.so
%{_libdir}/pkgconfig/db8.pc
%{_libdir}/pkgconfig/mojodb.pc

%changelog
* Sun Dec 27 2026 Pinniped OS <noreply@pinniped-os.invalid> - 3.2.0^20261101git2c062bb-2
- Load system configuration files owned by the user the database runs as,
  so SettingsService starts where the services are not root (droidc)

* Fri Dec 11 2026 Pinniped OS <noreply@pinniped-os.invalid> - 3.2.0^20261101git2c062bb-1
- Package db8 from the webOS-ports fork at 2c062bb, on Fedora's leveldb with
  leveldb-tl's headers bundled, and the media database under /var/db
