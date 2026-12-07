# The kelp forest wallpapers, from a tagged release of
# https://github.com/Pinniped-OS/branding. Install only: this package sets no
# default background. The factory does that per image.
#
# The release has each wallpaper as SVG (source tarball) and as a full-size
# PNG (raster zip). The GNOME list and the Plasma packages use the PNGs, so
# what the desktop shows doesn't depend on each shell's SVG renderer; they
# are 50 to 90 KB each. The SVGs are installed too, at the same paths as in
# 0.1.0.
#
# The GNOME list (pinniped-backgrounds.xml) and the Plasma metadata files are
# written in this repository, so they are MIT; the artwork is CC-BY-SA-4.0.
%global branding_url https://github.com/Pinniped-OS/branding
%global branding_dir pinniped-branding-v%{version}
%global tarball_sha256 a7956508ed3cfca32d3e972932048be6b667d1166f1c65306231c2d07b773e83
%global raster_sha256 15f0f925ed4fdfd3c846a880a03a5aa8012043c17a789d999344f8c5fe509601

Name:           pinniped-backgrounds
Version:        0.1.1
Release:        1%{?dist}
Summary:        Pinniped OS kelp forest wallpapers
License:        CC-BY-SA-4.0 AND MIT
URL:            %{branding_url}
Source0:        %{url}/releases/download/v%{version}/%{branding_dir}.tar.gz
Source1:        %{url}/releases/download/v%{version}/%{branding_dir}-raster.zip
Source2:        pinniped-backgrounds.xml
Source3:        Pinniped-Kelp-Forest.metadata.json
Source4:        Pinniped-Kelp-Forest-Ringed.metadata.json
Source5:        Pinniped-Kelp-Forest-Hooded.metadata.json
Source6:        Pinniped-Kelp-Forest-Leopard.metadata.json
BuildArch:      noarch
BuildRequires:  unzip

%description
The Pinniped OS kelp forest wallpapers in Sea Green and the Ringed, Hooded
and Leopard tints, each in day and night, landscape and portrait for phones.
Includes a GNOME background list, with day and night as light and dark
pairs, and Plasma wallpaper packages.

%prep
echo "%{tarball_sha256}  %{SOURCE0}" | sha256sum -c
echo "%{raster_sha256}  %{SOURCE1}" | sha256sum -c
%setup -q -n %{branding_dir}
# The zip has no top-level folder; keep it apart from the tarball's files.
mkdir raster
unzip -q %{SOURCE1} -d raster

%build

%install
bg=%{buildroot}%{_datadir}/backgrounds/pinniped
install -d "${bg}"
install -pm0644 wallpapers/kelp-forest-*.svg raster/wallpapers/kelp-forest-*.png "${bg}/"

install -Dpm0644 %{SOURCE2} \
    %{buildroot}%{_datadir}/gnome-background-properties/pinniped-backgrounds.xml

# Plasma wallpaper packages link to the PNGs above. Plasma names images by
# their size and picks the one closest to the screen's aspect ratio, so the
# portrait file is used on phones. images_dark holds the night versions.
# plasma <id> <metadata> <day landscape> <day portrait> <night landscape> <night portrait>
target=../../../../backgrounds/pinniped
plasma() {
    pkg=%{buildroot}%{_datadir}/wallpapers/$1
    install -Dpm0644 "$2" "${pkg}/metadata.json"
    install -d "${pkg}/contents/images" "${pkg}/contents/images_dark"
    ln -s ${target}/$3.png "${pkg}/contents/images/2880x1800.png"
    ln -s ${target}/$4.png "${pkg}/contents/images/1080x2340.png"
    ln -s ${target}/$5.png "${pkg}/contents/images_dark/2880x1800.png"
    ln -s ${target}/$6.png "${pkg}/contents/images_dark/1080x2340.png"
}
plasma Pinniped-Kelp-Forest %{SOURCE3} \
    kelp-forest-day kelp-forest-day-portrait kelp-forest-night kelp-forest-night-portrait
# A tint's night files keep their 0.1.0 names, kelp-forest-<tint>.
for t in ringed hooded leopard; do
    case ${t} in
        ringed) id=Ringed; metadata=%{SOURCE4} ;;
        hooded) id=Hooded; metadata=%{SOURCE5} ;;
        leopard) id=Leopard; metadata=%{SOURCE6} ;;
    esac
    plasma Pinniped-Kelp-Forest-${id} "${metadata}" kelp-forest-${t}-day \
        kelp-forest-${t}-day-portrait kelp-forest-${t} kelp-forest-${t}-portrait
done

%files
%license LICENSE.md LICENSES/CC-BY-SA-4.0.txt LICENSES/MIT.txt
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
* Sun Dec 06 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0.1.1-1
- Update to branding v0.1.1
- Point the GNOME list and Plasma packages at the release PNGs
- Add day, night and portrait versions of the Ringed, Hooded and Leopard tints
- Add the CC BY-SA 4.0 licence text

* Sun Dec 06 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0.1.0-1
- Package the kelp forest wallpapers from branding v0.1.0
