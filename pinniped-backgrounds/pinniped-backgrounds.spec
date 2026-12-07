# The kelp forest wallpapers, from a tagged release of
# https://github.com/Pinniped-OS/branding. Install only: this package sets no
# default background. The factory does that per image.
#
# The release has the wallpapers only as SVG, so they are installed as SVG.
# GNOME reads SVG backgrounds (gnome-backgrounds ships some), and Plasma reads
# any format Qt's image plugins support. Rasterising here would need librsvg
# at build time and would make the pixels depend on the builder's librsvg;
# rendered wallpapers belong in the branding release, like the icons.
#
# The GNOME list (pinniped-backgrounds.xml) and the Plasma metadata files are
# written in this repository, so they are MIT; the artwork is CC-BY-SA-4.0.
%global branding_url https://github.com/Pinniped-OS/branding
%global branding_dir pinniped-branding-v%{version}
%global tarball_sha256 148b0d1fa98f0eb7f89ca79278094848deea5b9c57cfeb7f158ffd7d3d3573d7

Name:           pinniped-backgrounds
Version:        0.1.0
Release:        1%{?dist}
Summary:        Pinniped OS kelp forest wallpapers
License:        CC-BY-SA-4.0 AND MIT
URL:            %{branding_url}
Source0:        %{url}/releases/download/v%{version}/%{branding_dir}.tar.gz
Source1:        pinniped-backgrounds.xml
Source2:        Pinniped-Kelp-Forest.metadata.json
Source3:        Pinniped-Kelp-Forest-Ringed.metadata.json
Source4:        Pinniped-Kelp-Forest-Hooded.metadata.json
Source5:        Pinniped-Kelp-Forest-Leopard.metadata.json
BuildArch:      noarch

%description
The Pinniped OS kelp forest wallpapers: day and night, portrait versions
for phones, and the Ringed, Hooded and Leopard tints. Includes a GNOME
background list, with day and night as light and dark pairs, and Plasma
wallpaper packages.

%prep
echo "%{tarball_sha256}  %{SOURCE0}" | sha256sum -c
%setup -q -n %{branding_dir}

%build

%install
bg=%{buildroot}%{_datadir}/backgrounds/pinniped
install -d "${bg}"
install -pm0644 wallpapers/kelp-forest-*.svg "${bg}/"

install -Dpm0644 %{SOURCE1} \
    %{buildroot}%{_datadir}/gnome-background-properties/pinniped-backgrounds.xml

# Plasma wallpaper packages link to the files above. Plasma names images by
# their size and picks the one closest to the screen's aspect ratio, so the
# portrait file is used on phones. images_dark holds the night versions.
wp=%{buildroot}%{_datadir}/wallpapers
target=../../../../backgrounds/pinniped
kelp=${wp}/Pinniped-Kelp-Forest
install -Dpm0644 %{SOURCE2} "${kelp}/metadata.json"
install -d "${kelp}/contents/images" "${kelp}/contents/images_dark"
ln -s ${target}/kelp-forest-day.svg "${kelp}/contents/images/2880x1800.svg"
ln -s ${target}/kelp-forest-day-portrait.svg "${kelp}/contents/images/1080x2340.svg"
ln -s ${target}/kelp-forest-night.svg "${kelp}/contents/images_dark/2880x1800.svg"
ln -s ${target}/kelp-forest-night-portrait.svg "${kelp}/contents/images_dark/1080x2340.svg"

tint() {
    install -Dpm0644 "$2" "${wp}/Pinniped-Kelp-Forest-$1/metadata.json"
    install -d "${wp}/Pinniped-Kelp-Forest-$1/contents/images"
    ln -s ${target}/kelp-forest-$3.svg \
        "${wp}/Pinniped-Kelp-Forest-$1/contents/images/2880x1800.svg"
}
tint Ringed %{SOURCE3} ringed
tint Hooded %{SOURCE4} hooded
tint Leopard %{SOURCE5} leopard

%files
%license LICENSE.md LICENSES/MIT.txt
%{_datadir}/backgrounds/pinniped/
# Shared with other background packages, so as not to pull in their owners.
%dir %{_datadir}/gnome-background-properties
%{_datadir}/gnome-background-properties/pinniped-backgrounds.xml
%dir %{_datadir}/wallpapers
%{_datadir}/wallpapers/Pinniped-Kelp-Forest/
%{_datadir}/wallpapers/Pinniped-Kelp-Forest-Ringed/
%{_datadir}/wallpapers/Pinniped-Kelp-Forest-Hooded/
%{_datadir}/wallpapers/Pinniped-Kelp-Forest-Leopard/

%changelog
* Sun Dec 06 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0.1.0-1
- Package the kelp forest wallpapers from branding v0.1.0
