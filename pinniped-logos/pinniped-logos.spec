# The Pinniped OS mark and logos, from a tagged release of
# https://github.com/Pinniped-OS/branding. Install only: this package sets no
# defaults. The factory chooses which icon, logo and theme an image uses.
#
# By default this package sits beside fedora-logos. Every file it ships is
# named for Pinniped OS, and it owns no path that fedora-logos or
# generic-logos own, so both can be installed together.
#
# Whether Pinniped OS images replace fedora-logos is open (packages#59). To
# build the replacement, run rpmbuild with "--with system_logos". That build:
#   - provides system-logos and redhat-logos, as generic-logos does, so the
#     packages that require system-logos (gdm, plymouth-graphics-libs) accept
#     it in place of fedora-logos;
#   - conflicts with fedora-logos and generic-logos, because it also installs
#     the start-here icons they own;
#   - has no Obsoletes. An Obsoletes would replace fedora-logos on every
#     system with this repository enabled. With only a Conflicts, an image
#     opts in explicitly: dnf swap fedora-logos pinniped-logos.
# Branding v0.1.1 has no artwork for the PNG paths fedora-logos owns that
# other packages read (system-logo-white.png, fedora-gdm-logo.png, the
# spinner theme's watermark.png), so the replacement build leaves those out.
%bcond system_logos 0

%global branding_url https://github.com/Pinniped-OS/branding
%global branding_dir pinniped-branding-v%{version}
%global tarball_sha256 a7956508ed3cfca32d3e972932048be6b667d1166f1c65306231c2d07b773e83
%global raster_sha256 15f0f925ed4fdfd3c846a880a03a5aa8012043c17a789d999344f8c5fe509601
%global icon_sizes 16 24 32 48 64 128 256 512

Name:           pinniped-logos
Version:        0.1.1
Release:        1%{?dist}
Summary:        Pinniped OS mark, logos, favicon and terminal art
License:        CC-BY-SA-4.0
URL:            %{branding_url}
Source0:        %{url}/releases/download/v%{version}/%{branding_dir}.tar.gz
Source1:        %{url}/releases/download/v%{version}/%{branding_dir}-raster.zip
BuildArch:      noarch
BuildRequires:  unzip
# Owns the hicolor directories and updates the icon cache with file triggers.
Requires:       hicolor-icon-theme

%if %{with system_logos}
Provides:       system-logos = %{version}-%{release}
Provides:       redhat-logos = %{version}-%{release}
Conflicts:      fedora-logos
Conflicts:      generic-logos
%endif

%description
The Pinniped OS mark as the pinniped-os icon in the hicolor theme, with a
symbolic version, the logos and lockups in /usr/share/pixmaps, the favicon,
and the mark as terminal art for fastfetch. The artwork comes from the
Pinniped OS branding release. The name and the mark also carry the
trademark note in TRADEMARKS.md.

%prep
echo "%{tarball_sha256}  %{SOURCE0}" | sha256sum -c
echo "%{raster_sha256}  %{SOURCE1}" | sha256sum -c
%setup -q -n %{branding_dir}
# The zip has no top-level folder; keep it apart from the tarball's files.
mkdir raster
unzip -q %{SOURCE1} -d raster

%build

%install
# The app icon. raster.py renders 16 and 24 from the small cut of the mark.
for size in %{icon_sizes}; do
    install -Dpm0644 raster/icons/pinniped-os-${size}.png \
        %{buildroot}%{_datadir}/icons/hicolor/${size}x${size}/apps/pinniped-os.png
done
install -Dpm0644 logo/app-icon.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/pinniped-os.svg
install -Dpm0644 logo/pinniped-os-symbolic.svg \
    %{buildroot}%{_datadir}/icons/hicolor/symbolic/apps/pinniped-os-symbolic.svg

# The mark, its small and one-colour cuts, the lockups and the app icon
# variants, prefixed so they can't collide with another package's pixmaps.
for svg in logo/*.svg; do
    name=$(basename "${svg}")
    case "${name}" in favicon.svg|pinniped-os-symbolic.svg) continue ;; esac
    install -Dpm0644 "${svg}" %{buildroot}%{_datadir}/pixmaps/pinniped-os-${name}
done

install -Dpm0644 raster/favicon.ico %{buildroot}%{_datadir}/%{name}/favicon.ico
install -Dpm0644 logo/favicon.svg %{buildroot}%{_datadir}/%{name}/favicon.svg

# The mark as terminal art. fastfetch.txt uses fastfetch's colour
# placeholders ($1 Foam, $2 Sea Green); pinniped.txt is plain. No fastfetch
# config is installed: the factory points one at these files.
install -pm0644 terminal/fastfetch.txt terminal/pinniped.txt \
    %{buildroot}%{_datadir}/%{name}/

%if %{with system_logos}
# The generic names that fedora-logos and generic-logos install.
for context in apps places; do
    install -Dpm0644 logo/app-icon.svg \
        %{buildroot}%{_datadir}/icons/hicolor/scalable/${context}/start-here.svg
done
for size in %{icon_sizes}; do
    install -Dpm0644 raster/icons/pinniped-os-${size}.png \
        %{buildroot}%{_datadir}/icons/hicolor/${size}x${size}/places/start-here.png
done
%endif

%files
%license LICENSE.md LICENSES/CC-BY-SA-4.0.txt
%doc README.md GUIDELINES.md TRADEMARKS.md
%{_datadir}/icons/hicolor/*/apps/pinniped-os.png
%{_datadir}/icons/hicolor/scalable/apps/pinniped-os.svg
%{_datadir}/icons/hicolor/symbolic/apps/pinniped-os-symbolic.svg
%{_datadir}/pixmaps/pinniped-os-*.svg
%{_datadir}/%{name}/
%if %{with system_logos}
%{_datadir}/icons/hicolor/scalable/apps/start-here.svg
%{_datadir}/icons/hicolor/scalable/places/start-here.svg
%{_datadir}/icons/hicolor/*/places/start-here.png
%endif

%changelog
* Sun Dec 06 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0.1.1-1
- Update to branding v0.1.1
- Add the symbolic icon and the terminal art
- Add the CC BY-SA 4.0 licence text

* Sun Dec 06 2026 Pinniped OS <noreply@pinniped-os.invalid> - 0.1.0-1
- Package the mark, logos and favicon from branding v0.1.0
