# Copilot instructions for Pinniped OS packages

This repository holds RPM spec files for what Pinniped OS images need and
Fedora doesn't ship: device kernels, firmware, bootloaders, device
metapackages and a few userspace packages. The images that use them are
built in `pinniped-os/factory`. Read `README.md` and `docs/devices.md` first.

## Layout and naming

- One folder per package, named for the package, holding `<name>.spec` and
  any patches or local sources. Downloaded sources are fetched by
  `spectool`, never committed.
- Device enablement follows Nura's naming: `linux-<soc>/`,
  `firmware-<device>/`, `u-boot-<device>/`, `device-<codename>/`.
- Prefer Fedora, then an existing Fedora COPR (Pocketblue, the Mobility SIG,
  Fedora Asahi Remix), and only then a spec here. Record each device's
  sources in `docs/devices.md`.
- Binary RPMs build in this repository's CI. From `main`, `publish.yml`
  publishes them to GitHub Packages as a dnf repository in the
  `ghcr.io/pinniped-os/packages` image, which the factory pins by digest
  (`docs/ci.md`). There is no COPR.

## Checks

- Every changed package runs `.github/scripts/check-spec.sh` in a
  `fedora:45` container: `rpmlint`, `spectool` and `rpmbuild -bs`. Run it
  locally with
  `podman run --rm -v "$PWD:/src:z" -w /src registry.fedoraproject.org/fedora:45 bash .github/scripts/check-spec.sh <name>`.
- Kernel specs must run `.github/scripts/kconfig-check.py` on the final
  `.config` in `%build`, as the README describes, and must not ignore its
  exit status.
- Checker self-tests: `python3 -B -m unittest discover -s .github/tests/kconfig -p 'test_*.py' -v`.
- Any new check must run in `.github/workflows/check.yml` and feed the
  `Specs checked` job.

## Rules

- Pull request titles follow Conventional Commits (`feat(linux-sdm845):`,
  `fix:`, `ci:`, `docs:`).
- Link the issue in the body: `Fixes #N` when the pull request finishes it,
  `Part of #N` for one slice.
- Pin third-party actions to a full commit SHA with the version in a
  trailing comment, and keep workflow permissions minimal.
- Record each package's license correctly, including upstream licenses of
  ported files (see `.github/kconfig/LICENSE.pmaports`).
- Don't change secrets, signing keys or repository settings.
- Keep changes small and focused on the linked issue. If the issue is bigger
  than one pull request, do the first slice and say what's left.
