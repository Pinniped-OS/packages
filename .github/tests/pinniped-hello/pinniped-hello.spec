# Test fixture for .github/scripts/check-spec.sh. Not a real package.
Name:           pinniped-hello
Version:        1.0
Release:        1%{?dist}
Summary:        Test fixture for the Pinniped OS spec checks
License:        MIT
URL:            https://github.com/Pinniped-OS/packages
Source0:        hello.sh
BuildArch:      noarch

%description
A one-file package used only to test the repo's spec checks.

%prep

%build

%install
install -Dm0755 %{SOURCE0} %{buildroot}%{_bindir}/pinniped-hello

%files
%{_bindir}/pinniped-hello

%changelog
* Sat Nov 28 2026 Pinniped OS <noreply@pinniped-os.invalid> - 1.0-1
- Test fixture
