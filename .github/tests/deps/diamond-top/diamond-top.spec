# Test fixture for .github/scripts/build-plan.py. Not a real package.
Name:           diamond-top
Version:        1.0
Release:        1
Summary:        Build order test fixture
License:        MIT
BuildRequires:  diamond-left-devel
Requires:       diamond-right%{?_isa}

%description
A fixture for the build order tests.

%files
%{_bindir}/diamond-top
