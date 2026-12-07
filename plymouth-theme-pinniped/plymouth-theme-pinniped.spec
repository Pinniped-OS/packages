# The Pinniped OS boot splash, from a tagged release of
# https://github.com/Pinniped-OS/branding. Install only: there is no
# plymouth-set-default-theme scriptlet. The factory picks the theme and
# rebuilds the initramfs.
#
# The raster zip carries the complete theme: the .plymouth file and script
# from the tag, and the images rendered from them. The script and .plymouth
# file are MIT; the images are artwork, under CC-BY-SA-4.0.
%global branding_url https://github.com/Pinniped-OS/branding
%global branding_dir pinniped-branding-v%{version}
%global tarball_sha256 a7956508ed3cfca32d3e972932048be6b667d1166f1c65306231c2d07b773e83
%global raster_sha256 15f0f925ed4fdfd3c846a880a03a5aa8012043c17a789d999344f8c5fe509601

Name:           plymouth-theme-pinniped
Version:        0.1.1
Release:        1%{?dist}
Summary:        Pinniped OS boot splash for Plymouth
License:        MIT AND CC-BY-SA-4.0
URL:            %{branding_url}
Source0:        %{url}/releases/download/v%{version}/%{branding_dir}.tar.gz
Source1:        %{url}/releases/download/v%{version}/%{branding_dir}-raster.zip
BuildArch:      noarch
BuildRequires:  unzip
# ModuleName=script
Requires:       plymouth-plugin-script
# The script's status and prompt text use Image.Text, drawn by the label plugin.
Requires:       plymouth-plugin-label

%description
The Pinniped OS boot splash: the mark on Abyss over an indeterminate swell,
with a passphrase prompt. Installing it doesn't make it the default theme.

%prep
echo "%{tarball_sha256}  %{SOURCE0}" | sha256sum -c
echo "%{raster_sha256}  %{SOURCE1}" | sha256sum -c
%setup -q -n %{branding_dir}
mkdir raster
unzip -q %{SOURCE1} -d raster

%build

%install
install -d %{buildroot}%{_datadir}/plymouth/themes/pinniped
install -pm0644 raster/plymouth/pinniped/* \
    %{buildroot}%{_datadir}/plymouth/themes/pinniped/

%files
%license LICENSE.md LICENSES/CC-BY-SA-4.0.txt LICENSES/MIT.txt
%{_datadir}/plymouth/themes/pinniped/

%changelog
* Sun Dec 06 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0.1.1-1
- Update to branding v0.1.1; the theme files are unchanged
- Add the CC BY-SA 4.0 licence text

* Sun Dec 06 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0.1.0-1
- Package the Plymouth theme from branding v0.1.0
