#!/usr/bin/env bash
# Decide which architectures to build each package on, from its spec.
# Runs inside a Fedora container: build-plan.sh <package-dir> [...]
#
# - A package whose RPMs are all noarch builds once.
# - Any other package builds on x86_64 and aarch64, less what the spec's
#   ExclusiveArch or ExcludeArch rule out.
# - Kernels (linux-*) are left out unless KERNELS=true: a full kernel build
#   takes hours. Their specs are still parsed, so a broken spec shows here.
#
# Prints a JSON list of {package, name, arch, runner, timeout} and, under
# GitHub Actions, writes it to GITHUB_OUTPUT as "matrix".
set -euo pipefail

if [[ $# -eq 0 ]]; then
    echo "usage: $0 <package-dir> [...]" >&2
    exit 2
fi

dnf -y install --setopt=install_weak_deps=False rpm-build jq >/dev/null

declare -A runners=([x86_64]=ubuntu-24.04 [aarch64]=ubuntu-24.04-arm)
supported=(x86_64 aarch64)
entries=()

contains() {
    local want="$1" item
    shift
    for item in "$@"; do
        [[ "${item}" == "${want}" ]] && return 0
    done
    return 1
}

for pkg in "$@"; do
    pkg="${pkg%/}"
    name="$(basename "${pkg}")"
    spec="${pkg}/${name}.spec"
    if [[ ! -f "${spec}" ]]; then
        echo "::error file=${pkg}::missing ${spec}"
        exit 1
    fi

    # Captured first so that a spec rpmspec can't parse fails the job.
    query="$(rpmspec -q --qf '%{arch}\n' "${spec}")"
    mapfile -t arches < <(sort -u <<< "${query}")
    query="$(rpmspec -q --srpm --qf '[%{exclusivearch}\n]' "${spec}")"
    mapfile -t exclusive < <(grep -v -e '^$' -e '^(none)$' <<< "${query}" || true)
    query="$(rpmspec -q --srpm --qf '[%{excludearch}\n]' "${spec}")"
    mapfile -t excluded < <(grep -v -e '^$' -e '^(none)$' <<< "${query}" || true)

    allowed=()
    for arch in "${supported[@]}"; do
        if (( ${#exclusive[@]} > 0 )) && ! contains "${arch}" "${exclusive[@]}"; then
            continue
        fi
        if (( ${#excluded[@]} > 0 )) && contains "${arch}" "${excluded[@]}"; then
            continue
        fi
        allowed+=("${arch}")
    done
    if [[ "${arches[*]}" == noarch ]] && (( ${#allowed[@]} > 0 )); then
        allowed=("${allowed[0]}")
    fi

    echo "::notice file=${spec}::${name}: RPM arches '${arches[*]}', ExclusiveArch '${exclusive[*]:-}', ExcludeArch '${excluded[*]:-}', builds on '${allowed[*]:-nothing}'"
    if (( ${#allowed[@]} == 0 )); then
        echo "::warning file=${spec}::${name} builds on none of ${supported[*]}; not building it"
        continue
    fi

    timeout=60
    if [[ "${name}" == linux-* ]]; then
        if [[ "${KERNELS:-false}" != true ]]; then
            echo "::notice file=${spec}::${name} is a kernel and is not built by default. Add the build-kernels label or run the workflow by hand with kernels set to build it."
            continue
        fi
        # The most a GitHub-hosted job may run.
        timeout=360
    fi

    for arch in "${allowed[@]}"; do
        entries+=("$(jq -cn --arg package "${pkg}" --arg name "${name}" \
            --arg arch "${arch}" --arg runner "${runners[${arch}]}" \
            --argjson timeout "${timeout}" \
            '{package: $package, name: $name, arch: $arch, runner: $runner, timeout: $timeout}')")
    done
done

if (( ${#entries[@]} == 0 )); then
    matrix='[]'
else
    matrix="$(printf '%s\n' "${entries[@]}" | jq -cs .)"
fi
echo "${matrix}"
if [[ -n "${GITHUB_OUTPUT:-}" ]]; then
    echo "matrix=${matrix}" >> "${GITHUB_OUTPUT}"
fi
