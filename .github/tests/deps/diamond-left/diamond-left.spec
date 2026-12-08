# Test fixture for .github/scripts/build-plan.py. Not a real package.
Name:           diamond-left
Version:        1.0
Release:        1
Summary:        Build order test fixture
License:        MIT
BuildRequires:  cmake(DiamondBase)

%description
A fixture for the build order tests.

%package devel
Summary:        Development files

%description devel
Development files.

%files
%{_bindir}/diamond-left

%files devel
%{_includedir}/diamond-left.h
