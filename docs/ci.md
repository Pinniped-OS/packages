# Binary RPM builds in CI

The `Build RPMs` workflow (`.github/workflows/build.yml`) builds the binary
RPMs of each package a pull request changes. It runs on pull requests and in
the merge queue. Its last job, `RPMs built`, passes when every build passed.
It is not a required check yet.

## What it does

For each changed package, and for each architecture it builds on:

1. Start a fresh `registry.fedoraproject.org/fedora:45` container.
2. Download the sources with `spectool` and make the source RPM.
3. Install the spec's `BuildRequires` with `dnf builddep`.
4. Build the binary RPMs with `rpmbuild -bb`.
5. Install them with `dnf`. This catches file conflicts with Fedora's
   packages and `Requires` that Fedora 45 can't meet.
6. Run `rpmlint` on the source and binary RPMs. A package can add
   `<name>/<name>.rpmlintrc` to filter findings.
7. Keep the RPMs as a workflow artifact for 7 days.

Packages whose RPMs are all `noarch` build once, on x86_64. Other packages
build on x86_64 and aarch64, less what the spec's `ExclusiveArch` or
`ExcludeArch` rule out. The workflow reads these from the spec with
`rpmspec`. The plan job's log shows what it found for each package.

A change to the workflow or its scripts builds every package except kernels,
plus the `.github/tests/pinniped-hello` fixture.

## What it doesn't do

- **Kernels are not built by default.** A `linux-*` package takes hours to
  build, close to the 6-hour limit of a GitHub-hosted runner. The `Check
  specs` workflow still checks their configuration on every pull request.
- **Nothing is published.** Where RPMs get published (COPR, or a repository
  of our own) is still open in #1. The artifact is for testing only.
- The `--with system_logos` build of `pinniped-logos` is not built.

## Building a kernel

Either:

- add the `build-kernels` label to the pull request, then push. Adding the
  label alone starts nothing. Every push then rebuilds the kernel until you
  remove the label; or
- run the workflow by hand: Actions, `Build RPMs`, `Run workflow`. Pick the
  branch, tick `kernels`, and name the package, for example `linux-sdm845`.

With `gh`:

```bash
gh workflow run build.yml --ref <branch> -f packages=linux-sdm845 -f kernels=true
```

The merge queue never builds kernels.

## Cancelled runs

A new push cancels the run for the older commit, which saves runner time.
Label events don't start runs: a second run on the same commit would cancel
the first, and the merge order treats a cancelled check as still waiting, so
the pull request would never move.

## Why not mock

Fedora builds with `mock`, which makes a fresh chroot for each build. Inside
a GitHub-hosted runner's container, mock needs extra privileges. A fresh
`fedora:45` container per package gives the same clean start without them:
only the base image, the build tools and the spec's `BuildRequires`. The one
difference is that the build tools (`rpm-build`, `rpmdevtools` and dnf's
`builddep`) sit in the same root as the build. `rpmlint` is installed only
after the build, so it can't hide a missing `BuildRequires`.
