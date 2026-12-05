#!/usr/bin/env python3
"""Check a kernel .config against selected, versioned TOML rule sets."""

import argparse
import json
import re
import sys
import tomllib
from pathlib import Path


VERSION = re.compile(r"^(\d+)(?:\.(\d+))?(?:\.(\d+))?(?:[-_]rc(\d+))?$")
CONSTRAINT = re.compile(r"^(>=|<=|>|<|=)(.+)$")
OPTION = re.compile(r"^[A-Za-z0-9_]+$")
ASSIGNMENT = re.compile(r"^CONFIG_([A-Za-z0-9_]+)=(.*)$")
UNSET = re.compile(r"^# CONFIG_([A-Za-z0-9_]+) is not set$")
ARCHITECTURES = ("aarch64", "armhf", "armv7", "loongarch64", "ppc64le",
                 "riscv64", "s390x", "x86", "x86_64")


def version(value):
    match = VERSION.fullmatch(value)
    if not match:
        raise ValueError(f"invalid kernel version: {value!r} (expected e.g. 6.12.3 or 6.12-rc1)")
    major, minor, patch, rc = match.groups()
    return (int(major), int(minor or 0), int(patch or 0),
            1 if rc is None else 0, int(rc or 0))


def applies(constraints, current):
    parts = constraints.split()
    if not parts:
        raise ValueError("empty version constraint")
    result = True
    for part in parts:
        match = CONSTRAINT.fullmatch(part)
        if not match:
            raise ValueError(f"invalid version constraint: {part!r}")
        op, target = match.groups()
        other = version(target)
        result &= {">=": current >= other, "<=": current <= other,
                   ">": current > other, "<": current < other, "=": current == other}[op]
    return result


def read_config(path):
    config = {}
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        match = ASSIGNMENT.fullmatch(line)
        unset = UNSET.fullmatch(line)
        if not match and not unset:
            if line.startswith("CONFIG_") or line.startswith("# CONFIG_"):
                raise ValueError(f"{path}:{number}: malformed config line")
            continue
        name = (match or unset).group(1)
        if name in config:
            raise ValueError(f"{path}:{number}: duplicate CONFIG_{name}")
        value = match.group(2) if match else "n"
        if value.startswith('"'):
            try:
                value = json.loads(value)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{number}: invalid quoted value") from exc
            if not isinstance(value, str):
                raise ValueError(f"{path}:{number}: invalid string value")
        elif not value or any(char.isspace() for char in value):
            raise ValueError(f"{path}:{number}: invalid config value")
        config[name] = value
    if not config:
        raise ValueError(f"{path}: no kernel config options found")
    return config


def load_rules(paths):
    aliases = {}
    categories = {}
    for path in paths:
        with path.open("rb") as stream:
            data = tomllib.load(stream)
        for key, value in data.items():
            if key == "aliases":
                if not isinstance(value, dict):
                    raise ValueError(f"{path}: aliases must be a table")
                for name, members in value.items():
                    if name in aliases or not isinstance(members, list) or not members or not all(
                        isinstance(member, str) for member in members
                    ):
                        raise ValueError(f"{path}: invalid or duplicate alias {name!r}")
                    aliases[name] = members
                continue
            names = key.split()
            if not names or any(not name.startswith("category:") or not name[9:] for name in names):
                raise ValueError(f"{path}: invalid category {key!r}")
            if not isinstance(value, dict) or not value:
                raise ValueError(f"{path}: invalid category {key!r}")
            for constraint, arches in value.items():
                applies(constraint, (0, 0, 0, 1, 0))
                if not isinstance(arches, dict) or not arches:
                    raise ValueError(f"{path}: invalid architectures in {key!r}")
                for arch, options in arches.items():
                    if not arch.split() or not isinstance(options, dict) or not options:
                        raise ValueError(f"{path}: invalid rules in {key!r}")
                    for option, expected in options.items():
                        if not OPTION.fullmatch(option) or not (
                            isinstance(expected, (str, bool))
                            or (isinstance(expected, list) and expected
                                and all(isinstance(item, str) and item for item in expected))
                        ):
                            raise ValueError(f"{path}: invalid rule CONFIG_{option}")
                    for name in names:
                        categories.setdefault(name[9:], []).append((path, constraint, arch, options))
    return aliases, categories


def expand(names, aliases, categories):
    selected = set()

    def add(name, stack):
        name = name.removeprefix("category:")
        if name in stack:
            raise ValueError(f"recursive rule alias: {' -> '.join((*stack, name))}")
        if name in aliases:
            for member in aliases[name]:
                add(member, (*stack, name))
        elif name in categories:
            selected.add(name)
        else:
            raise ValueError(f"unknown rule set: {name}")

    for name in names:
        add(name, ())
    return sorted(selected)


def matches(actual, expected):
    if isinstance(expected, bool):
        expected = "y" if expected else "n"
    if isinstance(expected, list):
        return all(item in actual.split(",") for item in expected)
    if expected in ("y", "m"):
        return actual in ("y", "m")
    if expected == "builtin":
        return actual == "y"
    return actual == expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path, help="kernel .config")
    parser.add_argument("--rules", type=Path, action="append", required=True, help="TOML rule file (repeatable)")
    parser.add_argument("--set", dest="sets", action="append", required=True, help="rule set or alias (repeatable)")
    parser.add_argument("--arch", required=True, choices=ARCHITECTURES, help="pmaports architecture")
    parser.add_argument("--kernel-version", required=True, help="upstream kernel version, e.g. 6.12.3")
    args = parser.parse_args()

    try:
        current = version(args.kernel_version)
        config = read_config(args.config)
        aliases, categories = load_rules(args.rules)
        selected = expand(args.sets, aliases, categories)
        failures = 0
        for name in selected:
            for path, constraint, arches, options in categories[name]:
                if not applies(constraint, current) or (arches != "all" and args.arch not in arches.split()):
                    continue
                for option, expected in options.items():
                    actual = config.get(option, "n")
                    if not matches(actual, expected):
                        print(f"{path}: {name} ({constraint}, {arches}): CONFIG_{option}: "
                              f"expected {expected!r}, got {actual!r}", file=sys.stderr)
                        failures += 1
        if failures:
            print(f"{failures} kernel config rule(s) failed", file=sys.stderr)
            return 1
        print(f"{args.config}: selected kernel config rules passed")
        return 0
    except (OSError, ValueError, tomllib.TOMLDecodeError) as exc:
        print(f"kconfig-check: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
