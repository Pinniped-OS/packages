# Test fixture for .github/scripts/build-plan.py. Not a real package.
Name:           chain-tools
Version:        1.0
Release:        1
Summary:        Build order test fixture
License:        MIT
BuildArch:      noarch
Provides:       chain-macros = 1.0

%description
A fixture for the build order tests.

%files
%{_datadir}/chain-tools/macros
