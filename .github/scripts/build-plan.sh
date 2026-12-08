#!/usr/bin/env bash
# Install what build-plan.py needs, then run it.
# Runs inside a Fedora container: build-plan.sh <package-dir> [...]
set -euo pipefail

dnf -y install --setopt=install_weak_deps=False python3 rpm-build >/dev/null
exec python3 "$(dirname "${BASH_SOURCE[0]}")/build-plan.py" "$@"
