#!/usr/bin/env bash
# Turn the Build RPMs artifacts into one dnf repository per architecture:
#   publish-repo.sh <artifacts-dir> <output-dir>
#
# <artifacts-dir> holds one folder per artifact, named rpms-<name>-<arch>,
# as actions/download-artifact leaves them. A job that builds one package
# puts its RPMs at the top of its folder; a group's job puts each package's
# in a folder of its own.
#
# Writes, in <output-dir>:
#   <arch>/repo/    the RPMs and their repodata, for x86_64 and aarch64
#   packages.txt    what each repository holds
#
# Each repository has that architecture's RPMs and every noarch RPM. A group
# whose RPMs are all noarch builds once, on x86_64, so its RPMs are copied
# into every repository. Source RPMs, debuginfo and debugsource packages,
# and CI's test fixture are left out.
set -euo pipefail
shopt -s nullglob globstar

if [[ $# -ne 2 ]]; then
    echo "usage: $0 <artifacts-dir> <output-dir>" >&2
    exit 2
fi

artifacts="$1"
out="$2"
arches=(x86_64 aarch64)

mkdir -p "${out}"
out="$(cd "${out}" && pwd)"
: > "${out}/packages.txt"

skip() {
    case "$(basename "$1")" in
        *.src.rpm | *-debuginfo-* | *-debugsource-* | pinniped-hello-*) return 0 ;;
    esac
    return 1
}

for arch in "${arches[@]}"; do
    repo="${out}/${arch}/repo"
    mkdir -p "${repo}"
    # This architecture's own builds first, so a noarch RPM that a group
    # built on both comes from this architecture's job.
    for rpm in "${artifacts}"/rpms-*-"${arch}"/**/*.rpm; do
        skip "${rpm}" && continue
        case "${rpm}" in
            *."${arch}".rpm | *.noarch.rpm) cp -n "${rpm}" "${repo}/" ;;
        esac
    done
    for rpm in "${artifacts}"/rpms-*/**/*.noarch.rpm; do
        skip "${rpm}" && continue
        cp -n "${rpm}" "${repo}/"
    done
    count="$(find "${repo}" -name '*.rpm' | wc -l)"
    if (( count == 0 )); then
        echo "::error::No RPMs for ${arch} in ${artifacts}"
        exit 1
    fi
    createrepo_c --quiet "${repo}"
    {
        echo "${arch} (${count}):"
        find "${repo}" -name '*.rpm' -printf '  %f\n' | sort
    } >> "${out}/packages.txt"
done
