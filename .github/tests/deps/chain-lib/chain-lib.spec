# Test fixture for .github/scripts/build-plan.py. Not a real package.
Name:           chain-lib
Version:        1.0
Release:        1
Summary:        Build order test fixture
License:        MIT
BuildRequires:  chain-macros

%description
A fixture for the build order tests.

%package devel
Summary:        Development files
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Development files.

%files
%{_libdir}/libchain.so.1{,.*}

%files devel
%{_libdir}/libchain.so
%{_libdir}/pkgconfig/chain-lib.pc
