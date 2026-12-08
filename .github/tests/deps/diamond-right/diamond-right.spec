# Test fixture for .github/scripts/build-plan.py. Not a real package.
Name:           diamond-right
Version:        1.0
Release:        1
Summary:        Build order test fixture
License:        MIT
BuildRequires:  /usr/share/diamond-base/schema.json

%description
A fixture for the build order tests.

%files
%{_bindir}/diamond-right
