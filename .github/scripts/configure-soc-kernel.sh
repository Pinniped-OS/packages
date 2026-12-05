#!/usr/bin/env bash
# Run from the unpacked kernel tree; all input paths must be absolute.
set -euo pipefail

base_config=$1
fragment=$2
checker=$3
pmaports_rules=$4
bootc_rules=$5
kernel_version=$6
soc_rules=$7

cp "$base_config" .config
scripts/kconfig/merge_config.sh -m .config "$fragment"
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- olddefconfig

# Fedora intentionally differs from community's default (xz modules, BTF,
# DWARF5 and UEVENT_HELPER), hardening (SCS, CFI and LSM order), debug,
# accessibility, usb_gadgets (RNDIS), and waydroid (binder) policies.
python3 "$checker" .config \
    --rules "$pmaports_rules" --rules "$bootc_rules" --rules "$soc_rules" \
    --set uefi --set bootc --set community_various --set containers \
    --set filesystems --set immutable --set input --set iwd --set netboot \
    --set netmount --set nftables --set usb --set wireguard --set zram \
    --set selinux --set wine --set soc --arch aarch64 --kernel-version "$kernel_version"
