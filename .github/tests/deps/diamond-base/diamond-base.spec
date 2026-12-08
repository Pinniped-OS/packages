# Test fixture for .github/scripts/build-plan.py. Not a real package.
Name:           diamond-base
Version:        1.0
Release:        1
Summary:        Build order test fixture
License:        MIT

%description
A fixture for the build order tests.

%package devel
Summary:        Development files

%description devel
Development files.

%files
%dir %{_datadir}/diamond-base
%{_datadir}/diamond-base/

%files devel
%{_libdir}/cmake/DiamondBase/
