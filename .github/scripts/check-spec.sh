#!/usr/bin/env bash
# Lint a package's spec, fetch its sources and build its source RPM.
# Runs inside a Fedora container: check-spec.sh <package-dir> [...]
set -euo pipefail

if [[ $# -eq 0 ]]; then
    echo "usage: $0 <package-dir> [...]" >&2
    exit 2
fi

dnf -y install --setopt=install_weak_deps=False \
    python3 rpm-build rpmdevtools rpmlint >/dev/null

top="$(mktemp -d)"
status=0
shared="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

for pkg in "$@"; do
    pkg="${pkg%/}"
    spec="${pkg}/$(basename "${pkg}").spec"
    echo "::group::${pkg}"
    if [[ ! -f "${spec}" ]]; then
        echo "::error file=${pkg}::missing ${spec}"
        status=1
        echo "::endgroup::"
        continue
    fi

    # rpmlint picks up <name>.rpmlintrc next to the spec. Its filters are
    # for the built RPMs (build-rpm.sh), so they match nothing here and
    # would each be reported as an unused-rpmlintrc-filter error.
    rpmlint --ignore-unused-rpmlintrc "${spec}" || status=1

    src="${top}/${pkg}/SOURCES"
    mkdir -p "${src}"
    cp -a "${pkg}/." "${src}/"
    if [[ "$(basename "${pkg}")" == linux-* ]]; then
        cp "${shared}/scripts/configure-soc-kernel.sh" \
           "${shared}/scripts/kconfig-check.py" "${shared}/kconfig/"*.toml \
           "${shared}/kconfig/LICENSE.pmaports" "${src}/"
        if ! cat "${pkg}/kernel-soc.defines" "${shared}/kernel/kernel-soc.spec.in" | cmp -s - "${spec}"; then
            echo "::error file=${spec}::spec is not generated from the shared template"
            status=1
        fi
        python3 "${shared}/scripts/check-patches.py" "${pkg}" || status=1
    fi
    spectool --get-files --directory "${src}" "${spec}" || status=1
    rpmbuild -bs \
        --define "_topdir ${top}/${pkg}" \
        --define "_sourcedir ${src}" \
        "${spec}" || status=1
    echo "::endgroup::"
done

exit "${status}"
