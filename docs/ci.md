# Binary RPM builds in CI

The `Build RPMs` workflow (`.github/workflows/build.yml`) builds the binary
RPMs of each package a pull request changes. It runs on pull requests and in
the merge queue, and `Publish RPMs` calls it to build every package. Its
last job, `RPMs built`, passes when every build passed. It is not a
required check yet.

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

## Packages that depend on each other

Some packages need another package from this repository to build or
install. For example, every webOS library needs `cmake-modules-webos`. No
Fedora repository has those, so the plan job
(`.github/scripts/build-plan.py`) works out the in-repo dependencies from
the specs:

- What a package needs: its `BuildRequires`, plus the `Requires` of all its
  subpackages, since the install step pulls those in too.
- What a package provides: its subpackage names and explicit `Provides`
  (from `rpmspec -q --provides`). rpm makes `pkgconfig(...)`, `cmake(...)`
  and file provides only when it builds, so the plan reads those from the
  literal paths in the spec's `%files` sections: a `.../pkgconfig/X.pc`
  gives `pkgconfig(X)`, a `.../cmake/X/` path gives `cmake(X)`, and a file
  `BuildRequires` matches a listed file or a file inside a listed folder.
  A `%files -f` list, or a file only matched by a glob it can't see, gives
  no provides. If a dependency is missed, the build fails at
  `dnf builddep` with "No match for argument".

From the changed packages, the plan adds:

1. every in-repo package that depends on one of them, recursively, so a
   breaking change to a library fails in its own pull request; then
2. every in-repo package those need, recursively.

Packages linked by these dependencies form a group. A group builds in one
job per architecture, in dependency order:

1. `build-group.sh` installs the build tools and `createrepo_c`, and makes
   an empty local repository.
2. Each package builds with `build-rpm.sh` as above. `dnf builddep` and the
   install step also see the local repository, through
   `--repofrompath=pinniped-local,...`.
3. Its binary RPMs go into the local repository, and `createrepo_c`
   updates it.
4. Everything installed since step 1 is removed, so the next package also
   starts with only the build tools.

If a package fails, the rest of the group still builds. Those that need it
fail at `dnf builddep`. The job fails at the end and names what failed.

A dependency cycle between in-repo packages fails the plan job and names
the packages.

A group whose RPMs are all `noarch` builds once. Any other group builds on
every architecture one of its arch-specific packages builds on. Each of
those jobs also builds the group's `noarch` packages, since every job
starts from a fresh container. A group's job is named after its first
package, for example `cmake-modules-webos and 4 more (x86_64)`, and its
time limit is 60 minutes per package, up to 6 hours.

A package with no in-repo dependencies, either way, is a group of one. It
builds exactly as before: its own job, no local repository, no
`createrepo_c`.

The fixture specs in `.github/tests/deps` (a chain, a diamond and a cycle)
test the plan. `Check specs` runs those tests in Fedora, without network.

## What it doesn't do

- **Kernels are not built by default.** A `linux-*` package takes hours to
  build, close to the 6-hour limit of a GitHub-hosted runner. The `Check
  specs` workflow still checks their configuration on every pull request.
- **It publishes nothing.** Publishing is the `Publish RPMs` workflow,
  below. A pull request's artifact is for testing only.
- The `--with system_logos` build of `pinniped-logos` is not built.
- **No in-repo package comes from an earlier run.** A group rebuilds every
  in-repo package it needs, each time.

## Publishing

The `Publish RPMs` workflow (`.github/workflows/publish.yml`) runs when a
push to `main` changes a package or the build scripts, and by hand. It:

1. calls `Build RPMs` for every package except kernels, on x86_64 and
   aarch64. If any package fails, nothing is published;
2. makes one dnf repository per architecture from the artifacts
   (`.github/scripts/publish-repo.sh`): that architecture's RPMs and every
   `noarch` RPM, without source RPMs, debuginfo, debugsource or the test
   fixture;
3. pushes each repository to GitHub Packages. GitHub has no RPM registry,
   so each goes to ghcr.io as a container image that holds only the
   repository, in `/repo`. The two images share one multi-arch tag:
   - `ghcr.io/pinniped-os/packages:f45`, which moves with every run;
   - `ghcr.io/pinniped-os/packages:f45-<date>.<run>`, which doesn't.

The factory mounts the image while it builds and installs from `/repo` with
dnf. It pins the image by digest in its `Containerfile`, and Renovate opens
a pull request there when `f45` moves, so a new package reaches an image
only through the factory's own CI. To look inside:

```bash
podman create --name pkgs ghcr.io/pinniped-os/packages:f45 /
podman cp pkgs:/repo ./repo && podman rm pkgs
```

Not done:

- **The RPMs are not signed.** The factory trusts them through the pinned
  digest. A repository that a running system could add to dnf needs signed
  RPMs and signed metadata first.
- **Kernels are not published.** They are not built by default (below).
- **Every run rebuilds everything.** Two runs of the same commit give
  RPMs with the same names and different contents, which is why the
  factory pins a digest and not a tag.

The package starts private on ghcr.io. It has to be made public once, in
its settings on GitHub, before the factory or anyone else can pull it.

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

## When Fedora updates Qt

`qtwayland-webos`, `luna-surfacemanager`, `luneos-components`,
`qml-webos-components` and `qml-webos-framework` use private Qt API, so each
requires the exact Qt version it was built against. `qtwayland-webos` also
carries four private headers from that qtbase tag. When Fedora 45 moves to a
new Qt, the Caspian image can't install them until they are rebuilt.

`Rebuild for Fedora's Qt` (`qt-rebuild.yml`) runs every day. It asks Fedora 45
for the version of `qt6-qtbase`, `qt6-qtwayland` and `qt6-qtdeclarative` and
compares it with `qtegl_version` in `qtwayland-webos.spec`. When Fedora is
ahead, `bump-qt.py` moves `qtegl_version` and the four header sums to the new
tag, bumps Release in every spec that pins Qt, and the workflow opens a pull
request. While the three Fedora packages disagree, it waits.

That pull request's `Build RPMs` run is the test. If it fails, a private API
changed and the package needs a patch first. After it merges, `Publish RPMs`
publishes the rebuilt packages, and the factory's digest pin for the packages
image moves to them.

Like the kernel bump, it needs the `KERNEL_BUMP_TOKEN` secret to open the pull
request and start its CI. To run it by hand: Actions, `Rebuild for Fedora's
Qt`, `Run workflow`.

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

A group shares one container, so `build-group.sh` removes what each
package installed before the next one starts. Two things remain: the
group adds `createrepo_c` to the build tools, and a Fedora package that
an earlier `dnf builddep` upgraded stays upgraded.
