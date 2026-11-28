# Pinniped OS packages

RPM spec files for what Pinniped OS images need and Fedora doesn't ship: device
kernels and firmware, the gamescope session for Leopard, and anything else the
[factory](https://github.com/Pinniped-OS/factory) can't get from Fedora.

Ask first whether a package belongs upstream in Fedora. If it does, it goes
there, not here.

## Layout

One folder per package, named for the package, holding its spec file and any
patches or sources that aren't downloaded:

```
<name>/
  <name>.spec
  *.patch
```

## Checks

On every pull request, CI runs in a `fedora:45` container for each package
that changed:

- `rpmlint` on the spec
- `spectool` to download its sources
- `rpmbuild -bs` to make the source RPM

Where the binary RPMs get built and published (COPR, or this repo's own CI) is
still open in #1. These checks work either way.

## Check a package locally

```bash
podman run --rm -it -v "$PWD:/src:z" -w /src registry.fedoraproject.org/fedora:45 \
  bash .github/scripts/check-spec.sh <name>
```

## License

The spec files and scripts here are [MIT](LICENSE). Each package keeps its own
upstream license, stated in its spec's `License:` tag.
