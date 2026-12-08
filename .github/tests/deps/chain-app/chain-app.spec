# Test fixture for .github/scripts/build-plan.py. Not a real package.
Name:           chain-app
Version:        1.0
Release:        1
Summary:        Build order test fixture
License:        MIT
BuildRequires:  pkgconfig(chain-lib) >= 1.0

%description
A fixture for the build order tests.

%files
%{_bindir}/chain-app
