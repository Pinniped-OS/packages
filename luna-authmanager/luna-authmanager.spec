# luna-authmanager, the LuneOS authentication manager, for the LuneOS card
# shell (Caspian, factory#101; packages#91). It registers
# com.palm.systemmanager (the name the shell's lock screen and the Settings
# screen-lock page call), com.palm.systemmanager-keymanager and
# com.webos.service.auth. It holds the device lock mode, the passcode hash,
# the retry and lockout state, Exchange ActiveSync policy, and the unlock
# tokens luna-displaymanager checks before it unlocks.
#
# Source: webOS-ports/luna-authmanager at the commit meta-webos-ports
# (branch wrynose) builds (meta-luneos/recipes-luneos/luna-authmanager,
# PV 1.0.0+git). The repository has no tags, so this pins the commit.
#
# Built as meta-webos-ports builds it (webos_cmake_qt6, webos_system_bus,
# webos_systemd), against Qt 6 Core. It uses no private Qt API, so it does
# not pin the Qt version. sbindir is %%{_sbindir} (/usr/bin since Fedora
# merged sbin), so the role file's exeName matches where the daemon is;
# ls-hubd checks it. Upstream's unit tests run in %%check
# (the gtest binary, as ctest does not see it); they use stand-ins
# for the bus and need no hub.
#
# Also installed, as the recipe does: the com.palm.securitypolicy db8 kinds
# and permissions, in /etc/palm/db. configurator-db8.service loads them into
# db8; neither is needed to build. db8 is not required: without it the
# passcode, lockout and unlock tokens work (tried in a container), but no
# EAS policy is loaded or stored, and the policy state stays "pending".
# luna-displaymanager treats that as locked only when a policy requires a
# password, which none does without db8.
#
# State: the passcode hash goes in /var/luna/data/.passcode, which the
# daemon does not create the directory for, so a tmpfiles.d file does. The
# lockout state goes in /var/lib/authmanager, from the unit's
# StateDirectory=.
#
# Unit: upstream's files/systemd/luna-authmanager.service, with ExecStart
# moved from /usr/sbin to %%{_sbindir}. It is not enabled by default. The
# recipe's postinst (ls-control scan-services and a restart) is left out:
# %%systemd_postun_with_restart restarts a running daemon on upgrade, and
# ls-hubd rereads its files when it starts.
#
# Licence: Apache-2.0. Upstream has no licence file; the README and every
# source file grant Apache-2.0. The README is shipped as the licence text.

%global commit e630ad4ff1c9e025de18b4279196cb3b8772ac02
%global sha256 7f71c55eedea46b715aef99b31700504da4ac9db5c3afc99e99179bade8d3273
%global snapdate 20261126
%global shortcommit %(c=%{commit}; echo ${c:0:7})

Name:           luna-authmanager
Version:        1.0.0^%{snapdate}git%{shortcommit}
Release:        1%{?dist}
Summary:        Device lock, passcode and EAS policy service for webOS
License:        Apache-2.0
URL:            https://github.com/webOS-ports/luna-authmanager
Source0:        %{url}/archive/%{commit}/%{name}-%{commit}.tar.gz
Source1:        %{name}.conf

BuildRequires:  cmake
BuildRequires:  cmake-modules-webos
BuildRequires:  gcc-c++
BuildRequires:  gtest-devel
BuildRequires:  luna-service2-rpm-macros
BuildRequires:  qt6-qtbase-devel
BuildRequires:  systemd-rpm-macros
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(json-c)
BuildRequires:  pkgconfig(libxcrypt)
BuildRequires:  pkgconfig(luna-service2)

# The unit needs ls-hubd.
Requires:       luna-service2%{?_isa}
%{?systemd_requires}

%description
luna-authmanager is the LuneOS authentication manager. It keeps the device
lock mode and a yescrypt hash of the passcode, counts wrong tries and locks
matching out after too many, enforces Exchange ActiveSync password policy,
and issues the one-time unlock tokens the display manager checks. It is on
the webOS system bus as com.palm.systemmanager, which the card shell's lock
screen calls, and com.webos.service.auth.

%prep
echo "%{sha256}  %{SOURCE0}" | sha256sum -c
%autosetup -p1 -n %{name}-%{commit}

%build
# webOS.cmake takes its install paths from these environment variables.
export sbindir=%{_sbindir}
%cmake \
    -DWEBOS_INSTALL_ROOT:PATH=/ \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 \
    -DBUILD_TESTING:BOOL=ON
%cmake_build

%install
%cmake_install

# The recipe installs the security policy kinds and permissions by hand.
install -Dpm0644 -t %{buildroot}%{_sysconfdir}/palm/db/kinds \
    files/db/kinds/com.palm.securitypolicy \
    files/db/kinds/com.palm.securitypolicy.device
install -Dpm0644 -t %{buildroot}%{_sysconfdir}/palm/db/permissions \
    files/db/permissions/com.palm.securitypolicy

sed 's|^ExecStart=/usr/sbin/|ExecStart=%{_sbindir}/|' files/systemd/%{name}.service \
    > %{name}.service
install -Dpm0644 %{name}.service %{buildroot}%{_unitdir}/%{name}.service
install -Dpm0644 %{SOURCE1} %{buildroot}%{_tmpfilesdir}/%{name}.conf
install -d %{buildroot}%{_localstatedir}/luna/data

# ls-hubd only reads bus files that a manifest lists.
%luna_service2_manifest

%check
# Upstream adds the test with add_test() but never calls enable_testing(),
# so ctest finds nothing. Run the gtest binary itself.
# UnwritableDirectoryIsAnError makes its data directory 0500 and expects the
# write to fail. Root writes there anyway, so as root (a container build,
# as CI does) the test cannot pass and is skipped.
skip=
if [ "$(id -u)" = 0 ]; then
    skip=--gtest_filter=-AuthTest.UnwritableDirectoryIsAnError
fi
%{_vpath_builddir}/tests/authmanager-tests $skip

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun_with_restart %{name}.service

%files
%license README.md
%{_sbindir}/LunaAuthManager
# db8 loads these kinds and permissions too; the directories are shared.
%dir %{_sysconfdir}/palm
%dir %{_sysconfdir}/palm/db
%dir %{_sysconfdir}/palm/db/kinds
%dir %{_sysconfdir}/palm/db/permissions
%config(noreplace) %{_sysconfdir}/palm/db/kinds/com.palm.securitypolicy
%config(noreplace) %{_sysconfdir}/palm/db/kinds/com.palm.securitypolicy.device
%config(noreplace) %{_sysconfdir}/palm/db/permissions/com.palm.securitypolicy
%{_datadir}/luna-service2/api-permissions.d/%{name}.api.json
%{_datadir}/luna-service2/client-permissions.d/%{name}.perm.json
%{_datadir}/luna-service2/groups.d/%{name}.groups.json
%{_datadir}/luna-service2/manifests.d/%{name}.manifest.json
%{_datadir}/luna-service2/roles.d/%{name}.role.json
%{_datadir}/luna-service2/services.d/%{name}.service
%{_unitdir}/%{name}.service
%{_tmpfilesdir}/%{name}.conf
%ghost %dir %{_localstatedir}/luna
%ghost %dir %{_localstatedir}/luna/data

%changelog
* Sat Dec 12 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0.0^20261126gite630ad4-1
- Package luna-authmanager, which provides com.palm.systemmanager and
  com.webos.service.auth, with its system bus files, db8 kinds and an
  unenabled systemd unit
