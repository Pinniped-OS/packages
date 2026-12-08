#!/usr/bin/env bash
# Build a group of packages in order, in one fresh Fedora container:
#   build-group.sh <output-dir> <package-dir> [...]
# build-plan.py makes the groups and puts dependencies first.
#
# One package builds exactly as build-rpm.sh does on its own, into
# <output-dir>. With more than one, each package's RPMs go into
# <output-dir>/<name>/, and its binary RPMs into a local repository that
# build-rpm.sh passes to dnf for the later packages (PINNIPED_LOCAL_REPO).
# Between packages, everything installed since the build tools is removed,
# so each package still builds in a root with only the build tools and its
# own BuildRequires.
#
# A package that fails doesn't stop the others; the ones that need it will
# fail at dnf builddep. The script fails at the end if any package failed.
set -euo pipefail
shopt -s nullglob

if [[ $# -lt 2 ]]; then
    echo "usage: $0 <output-dir> <package-dir> [...]" >&2
    exit 2
fi

out="$1"
shift
scripts="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $# -eq 1 ]]; then
    exec bash "${scripts}/build-rpm.sh" "$1" "${out}"
fi

echo "::group::Install build tools and createrepo_c"
dnf -y install --setopt=install_weak_deps=False \
    rpm-build rpmdevtools 'dnf5-command(builddep)' createrepo_c
echo "::endgroup::"

work="$(mktemp -d)"
repo="${work}/repo"
mkdir -p "${repo}"
createrepo_c --quiet "${repo}"
export PINNIPED_LOCAL_REPO="${repo}"

installed() {
    rpm -qa --qf '%{NAME}\n' | grep -v '^gpg-pubkey$' | sort -u
}
installed > "${work}/baseline"

echo "Build order: $*"
failed=()
for pkg in "$@"; do
    name="$(basename "${pkg%/}")"
    echo "::notice::Building ${name}"
    if bash "${scripts}/build-rpm.sh" "${pkg}" "${out}/${name}"; then
        for rpm in "${out}/${name}"/*.rpm; do
            [[ "${rpm}" == *.src.rpm ]] || cp "${rpm}" "${repo}/"
        done
        createrepo_c --quiet "${repo}"
    else
        echo "::error::${name} did not build. Packages after it that need it will fail too."
        failed+=("${name}")
    fi

    echo "::group::Remove what ${name} installed"
    mapfile -t added < <(installed | comm -13 "${work}/baseline" -)
    # systemd and other protected packages can come in as a dependency (the
    # fedora container doesn't have them); this container is thrown away,
    # so let dnf remove them. If the removal still fails, carry on: the next
    # package builds with a few extra packages installed, which is less
    # clean but not wrong.
    if (( ${#added[@]} > 0 )) &&
        ! dnf -y remove --setopt=clean_requirements_on_remove=False \
            --setopt=protected_packages= "${added[@]}"; then
        echo "::warning::Could not remove what ${name} installed; the next packages build with it installed."
    fi
    echo "::endgroup::"
done

if (( ${#failed[@]} > 0 )); then
    echo "::error::Did not build: ${failed[*]}"
    exit 1
fi
