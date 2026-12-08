#!/usr/bin/env python3
"""Plan the Build RPMs jobs: which packages, in what order, on which arches.

Runs from the repository root, inside a Fedora container with rpm-build:
    build-plan.py <package-dir> [...]

The arguments are the changed packages. The plan adds:
- every in-repo package that depends on a changed one, recursively, so a
  breaking change to a library shows up in its own pull request;
- every in-repo package those depend on, recursively, since nothing else
  provides them.

Dependencies come from the specs, through rpmspec: BuildRequires, and the
Requires of every subpackage (a package's install test pulls those in too).
A package provides its subpackage names and explicit Provides, as
"rpmspec -q --provides" reports them. pkgconfig(), cmake() and file provides
are made by rpm from the built files, so the plan reads them from the
literal paths in the %files sections instead. Paths it can't see (a
"%files -f" list, or a file inside a directory that %files names only by a
glob) give no provides.

Packages linked by in-repo dependencies form a group, which builds in one
job per arch, in dependency order. A package with no in-repo dependencies
in either direction is a group of one and builds as before. A dependency
cycle fails the plan.

Arches: a group whose RPMs are all noarch builds once. Any other group
builds on each arch at least one of its arch-specific packages builds on.
Each job builds every package of the group that builds on its arch, noarch
ones included, because each job starts from a fresh container.

Kernels (linux-*) are left out unless KERNELS=true: a full kernel build
takes hours. Their specs are still parsed, so a broken spec shows here.

Prints a JSON list of {packages, name, artifact, arch, runner, timeout} and,
under GitHub Actions, writes it to GITHUB_OUTPUT as "matrix". "packages" is
the space-separated build order.
"""

import fnmatch
import graphlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SUPPORTED = ("x86_64", "aarch64")
RUNNERS = {"x86_64": "ubuntu-24.04", "aarch64": "ubuntu-24.04-arm"}
TIMEOUT = 60
# The most a GitHub-hosted job may run.
MAX_TIMEOUT = 360

# "foo(x86-64)", as %{?_isa} makes it.
ISA = re.compile(r"\([a-z0-9_]+-(?:32|64)\)$")
# One word of a dependency: a name such as pkgconfig(glib-2.0), an operator
# or a version.
WORD = re.compile(r"[^\s()]+(?:\([^\s()]*\))?")
OPERATORS = {"<", "<=", "=", "==", ">=", ">"}
RICH_KEYWORDS = {"and", "or", "if", "else", "with", "without", "unless"}
# Spec sections; any of these ends a %files section.
SECTION = re.compile(
    r"^%(?:package|description|prep|build|install|check|clean|changelog|files"
    r"|pre|post|preun|postun|pretrans|posttrans|preuntrans|postuntrans"
    r"|trigger\w*|filetrigger\w*|transfiletrigger\w*|verifyscript"
    r"|generate_buildrequires|conf|sourcelist|patchlist)\b")
# Leading %files directives that come before a path.
DIRECTIVE = re.compile(
    r"^%(?:dir|doc|docdir|license|readme|ghost|config|attr|defattr|verify"
    r"|lang|caps|artifact|missingok)(?:\([^)]*\))?\s+")
PKGCONFIG = re.compile(r"/pkgconfig/([^/*?\[\]]+)\.pc$")
CMAKE = re.compile(r"^/usr/(?:lib|lib64|share)/cmake/([^/*?\[\]]+)(?:/|$)")


class PlanError(Exception):
    """A problem that should fail the plan with a clear message."""


def rpmspec(*args):
    """Run rpmspec and return its output lines."""
    result = subprocess.run(["rpmspec", *args], capture_output=True, text=True)
    if result.returncode != 0:
        sys.stderr.write(result.stderr)
        raise PlanError(f"::error::rpmspec {' '.join(args)} failed")
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def dep_names(dep):
    """The package names in one dependency, without versions or ISA."""
    words = WORD.findall(dep)
    names = []
    skip = False
    for word in words:
        if skip:
            skip = False
        elif word in OPERATORS:
            skip = True
        elif word not in RICH_KEYWORDS:
            names.append(ISA.sub("", word))
    return names


def expand_braces(text):
    """Expand shell-style {a,b} alternatives, as %files does."""
    match = re.search(r"\{([^{}]*)\}", text)
    if not match:
        return [text]
    head, tail = text[:match.start()], text[match.end():]
    return [out for alt in match.group(1).split(",")
            for out in expand_braces(head + alt + tail)]


def files_paths(parsed):
    """The absolute paths, or path globs, in a parsed spec's %files."""
    paths = []
    in_files = False
    for line in parsed:
        if SECTION.match(line):
            in_files = line.startswith("%files")
            continue
        if not in_files:
            continue
        while DIRECTIVE.match(line):
            line = DIRECTIVE.sub("", line, count=1)
        if line.startswith("%exclude") or not line.startswith("/"):
            continue
        paths.extend(expand_braces(line))
    return paths


class Spec:
    """What the plan needs to know about one package's spec."""

    def __init__(self, pkg):
        self.pkg = pkg
        self.name = Path(pkg).name
        self.spec = f"{pkg}/{self.name}.spec"
        if not os.path.isfile(self.spec):
            raise PlanError(f"::error file={pkg}::missing {self.spec}")

        self.provides = set()
        for line in rpmspec("-q", "--provides", self.spec):
            self.provides.update(dep_names(line))
        self.paths = files_paths(rpmspec("-P", self.spec))
        for path in self.paths:
            if match := PKGCONFIG.search(path):
                self.provides.add(f"pkgconfig({match.group(1)})")
            if (match := CMAKE.match(path)) and match.group(1) != "Modules":
                self.provides.add(f"cmake({match.group(1)})")
                self.provides.add(f"cmake({match.group(1).lower()})")

        self.needs = set()
        for line in rpmspec("-q", "--buildrequires", self.spec):
            self.needs.update(dep_names(line))
        for line in rpmspec("-q", "--requires", self.spec):
            self.needs.update(dep_names(line))

        self.arches = sorted(set(rpmspec("-q", "--qf", "%{arch}\\n", self.spec)))
        self.exclusive = [a for a in rpmspec("-q", "--srpm", "--qf",
                                             "[%{exclusivearch}\\n]", self.spec)
                          if a != "(none)"]
        self.excluded = [a for a in rpmspec("-q", "--srpm", "--qf",
                                            "[%{excludearch}\\n]", self.spec)
                         if a != "(none)"]
        self.allowed = [a for a in SUPPORTED
                        if (not self.exclusive or a in self.exclusive)
                        and a not in self.excluded]
        self.noarch = self.arches == ["noarch"]
        self.kernel = self.name.startswith("linux-")

    def provides_dep(self, dep):
        """Whether this spec's RPMs provide dep."""
        if dep in self.provides:
            return True
        if not dep.startswith("/"):
            return False
        return any(fnmatch.fnmatchcase(dep, path)
                   or dep.startswith(path.rstrip("/") + "/")
                   for path in self.paths)


def discover():
    """Every top-level folder with a spec file of its own name."""
    return sorted(d.name for d in Path(".").iterdir()
                  if d.is_dir() and (d / f"{d.name}.spec").is_file())


def dependency_graph(specs):
    """For each package, the other in-repo packages it depends on."""
    graph = {}
    for pkg, spec in specs.items():
        graph[pkg] = {other for other, candidate in specs.items()
                      if other != pkg
                      and any(candidate.provides_dep(dep) for dep in spec.needs)}
    return graph


def closure(start, edges):
    """start plus everything reachable from it along edges."""
    seen = set(start)
    stack = list(start)
    while stack:
        for nxt in edges.get(stack.pop(), ()):
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return seen


def components(nodes, graph):
    """Split nodes into groups linked by dependencies either way."""
    undirected = {n: set() for n in nodes}
    for node in nodes:
        for dep in graph[node] & nodes:
            undirected[node].add(dep)
            undirected[dep].add(node)
    groups = []
    left = set(nodes)
    while left:
        group = closure([min(left)], undirected)
        groups.append(group)
        left -= group
    return sorted(groups, key=min)


def build_order(group, graph, specs):
    """The group's packages, dependencies first. Ties break by name."""
    sorter = graphlib.TopologicalSorter({n: graph[n] & group for n in group})
    try:
        sorter.prepare()
    except graphlib.CycleError as error:
        cycle = " -> ".join(specs[n].name for n in error.args[1])
        raise PlanError(f"::error::in-repo dependency cycle: {cycle}. "
                        "Packages in a cycle can't be built in order.") from error
    order = []
    while sorter.is_active():
        ready = sorted(sorter.get_ready())
        order.extend(ready)
        sorter.done(*ready)
    return order


def plan(changed, kernels):
    """The matrix entries for the changed packages."""
    changed = [pkg.rstrip("/") for pkg in changed]
    pkgs = sorted(set(discover()) | set(changed))
    specs = {pkg: Spec(pkg) for pkg in pkgs}
    graph = dependency_graph(specs)
    reverse = {pkg: set() for pkg in pkgs}
    for pkg, deps in graph.items():
        for dep in deps:
            reverse[dep].add(pkg)

    selected = closure(closure(changed, reverse), graph)
    for pkg in sorted(selected - set(changed)):
        deps = sorted(specs[p].name for p in graph[pkg] & selected)
        users = sorted(specs[p].name for p in reverse[pkg] & selected)
        print(f"::notice file={specs[pkg].spec}::{specs[pkg].name} is built too. "
              f"It needs: {' '.join(deps) or 'none'}. "
              f"Needed by: {' '.join(users) or 'none'}.", file=sys.stderr)

    built = set()
    for pkg in sorted(selected):
        spec = specs[pkg]
        print(f"::notice file={spec.spec}::{spec.name}: RPM arches '{' '.join(spec.arches)}', "
              f"ExclusiveArch '{' '.join(spec.exclusive)}', "
              f"ExcludeArch '{' '.join(spec.excluded)}', "
              f"builds on '{' '.join(spec.allowed) or 'nothing'}'", file=sys.stderr)
        if not spec.allowed:
            print(f"::warning file={spec.spec}::{spec.name} builds on none of "
                  f"{' '.join(SUPPORTED)}; not building it", file=sys.stderr)
            continue
        if spec.kernel and not kernels:
            print(f"::notice file={spec.spec}::{spec.name} is a kernel and is not built "
                  "by default. Add the build-kernels label or run the workflow by hand "
                  "with kernels set to build it.", file=sys.stderr)
            continue
        built.add(pkg)

    entries = []
    for group in components(built, graph):
        order = build_order(group, graph, specs)
        archful = [p for p in order if not specs[p].noarch]
        if archful:
            arches = [a for a in SUPPORTED if any(a in specs[p].allowed for p in archful)]
        else:
            arches = [a for a in SUPPORTED if any(a in specs[p].allowed for p in order)][:1]
        if len(order) > 1:
            print("::notice::Built together, in this order: "
                  + " ".join(specs[p].name for p in order), file=sys.stderr)
        for arch in arches:
            members = [p for p in order if arch in specs[p].allowed]
            first = specs[members[0]].name
            more = len(members) - 1
            timeout = sum(MAX_TIMEOUT if specs[p].kernel else TIMEOUT for p in members)
            entries.append({
                "packages": " ".join(members),
                "name": f"{first} and {more} more" if more else first,
                "artifact": f"{first}-and-{more}-more" if more else first,
                "arch": arch,
                "runner": RUNNERS[arch],
                "timeout": min(timeout, MAX_TIMEOUT),
            })
    return entries


def main(argv):
    if not argv:
        print(f"usage: {sys.argv[0]} <package-dir> [...]", file=sys.stderr)
        return 2
    try:
        entries = plan(argv, os.environ.get("KERNELS", "false") == "true")
    except PlanError as error:
        print(error, file=sys.stderr)
        return 1
    matrix = json.dumps(entries, separators=(",", ":"))
    print(matrix)
    if output := os.environ.get("GITHUB_OUTPUT"):
        with open(output, "a", encoding="utf-8") as out:
            out.write(f"matrix={matrix}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
