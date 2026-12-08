# Test fixture for .github/scripts/build-plan.py. Not a real package.
Name:           cycle-a
Version:        1.0
Release:        1
Summary:        Build order test fixture
License:        MIT
BuildRequires:  cycle-b

%description
A fixture for the build order tests.

%files
%{_bindir}/cycle-a
