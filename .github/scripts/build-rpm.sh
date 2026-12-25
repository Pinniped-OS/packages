#!/usr/bin/env bash
# Build a package's binary RPMs, install them, and lint them.
# Runs as root inside a fresh Fedora container, one package per container:
#   build-rpm.sh <package-dir> <output-dir>
#
# The container starts with only Fedora's base image, so the build sees the
# spec's BuildRequires plus the tools that drive it: rpm-build, rpmdevtools
# (for spectool) and dnf's builddep command.
# rpmlint is installed only after the build and the install test, so its
# Python dependencies can't hide a missing BuildRequires or Requires.
#
# If PINNIPED_LOCAL_REPO names a local repository (build-group.sh makes
# one), dnf builddep and the install test can also use the RPMs in it: the
# in-repo packages this one depends on, built earlier in the same job.
set -euo pipefail
shopt -s nullglob

if [[ $# -ne 2 ]]; then
    echo "usage: $0 <package-dir> <output-dir>" >&2
    exit 2
fi

pkg="${1%/}"
out="$2"
name="$(basename "${pkg}")"
spec="${pkg}/${name}.spec"
shared="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ ! -f "${spec}" ]]; then
    echo "::error file=${pkg}::missing ${spec}"
    exit 1
fi

echo "::group::Install build tools"
dnf -y install --setopt=install_weak_deps=False \
    rpm-build rpmdevtools 'dnf5-command(builddep)'
echo "::endgroup::"

top="$(mktemp -d)"
src="${top}/SOURCES"
mkdir -p "${src}"
cp -a "${pkg}/." "${src}/"
if [[ "${name}" == linux-* ]]; then
    # Kernel specs take the shared config scripts and rules as sources.
    # This list mirrors check-spec.sh; keep the two in step.
    cp "${shared}/scripts/configure-soc-kernel.sh" \
       "${shared}/scripts/kconfig-check.py" "${shared}/kconfig/"*.toml \
       "${shared}/kconfig/LICENSE.pmaports" "${src}/"
fi
defines=(--define "_topdir ${top}" --define "_sourcedir ${src}")

# Unsigned RPMs built in this job. metadata_expire=0 makes dnf reread the
# repository each time, since build-group.sh adds to it between packages.
local_repo=()
if [[ -n "${PINNIPED_LOCAL_REPO:-}" ]]; then
    local_repo=(--repofrompath="pinniped-local,file://${PINNIPED_LOCAL_REPO}"
        --setopt=pinniped-local.gpgcheck=0
        --setopt=pinniped-local.metadata_expire=0)
fi

echo "::group::Fetch sources and build the source RPM"
# spectool reports a failed download and still exits 0, and the hosts do
# refuse now and then (a 503 from raw.githubusercontent.com). Fetch until
# every remote source is there; spectool skips what it already has.
missing_sources() {
    local url
    while read -r _ url; do
        [[ "${url}" == *://* ]] || continue
        url="${url##*/}"
        [[ -s "${src}/${url##*#}" ]] || return 0
    done < <(spectool --list-files "${spec}")
    return 1
}
for attempt in 1 2 3 4; do
    spectool --get-files --directory "${src}" "${spec}" || true
    missing_sources || break
    if (( attempt == 4 )); then
        echo "::error file=${spec}::could not download every source"
        exit 1
    fi
    echo "A source did not download; trying again in $(( attempt * 20 )) s"
    sleep $(( attempt * 20 ))
done
rpmbuild -bs "${defines[@]}" "${spec}"
srpms=("${top}"/SRPMS/*.src.rpm)
if (( ${#srpms[@]} != 1 )); then
    echo "::error file=${spec}::expected one source RPM, got ${#srpms[@]}"
    exit 1
fi
echo "::endgroup::"

echo "::group::Install BuildRequires"
dnf -y "${local_repo[@]}" builddep --setopt=install_weak_deps=False "${srpms[0]}"
echo "::endgroup::"

echo "::group::Build the binary RPMs"
rpmbuild -bb "${defines[@]}" "${spec}"
echo "::endgroup::"

rpms=("${top}"/RPMS/*/*.rpm)
if (( ${#rpms[@]} == 0 )); then
    echo "::error file=${spec}::rpmbuild made no binary RPMs"
    exit 1
fi
mkdir -p "${out}"
cp "${srpms[@]}" "${rpms[@]}" "${out}/"
ls -l "${out}"

# Install everything but debug info, to catch file conflicts with Fedora's
# packages and Requires that Fedora 45 can't satisfy.
echo "::group::Install the built RPMs"
install=()
for rpm in "${rpms[@]}"; do
    case "$(basename "${rpm}")" in
        *-debuginfo-*|*-debugsource-*) continue ;;
    esac
    install+=("${rpm}")
done
dnf -y "${local_repo[@]}" install --setopt=install_weak_deps=False "${install[@]}"
echo "::endgroup::"

echo "::group::rpmlint"
dnf -y install --setopt=install_weak_deps=False rpmlint >/dev/null
lintrc=(-c "${shared}/rpmlint.toml")
if [[ -f "${pkg}/${name}.rpmlintrc" ]]; then
    lintrc+=(-r "${pkg}/${name}.rpmlintrc")
fi
rpmlint "${lintrc[@]}" "${srpms[@]}" "${rpms[@]}"
echo "::endgroup::"
