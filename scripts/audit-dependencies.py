#!/usr/bin/env python3
"""List every piece of outside code in a repo that is not on the approved list, or does not match it.

    python3 scripts/audit-dependencies.py ../marin-magic          # report
    python3 scripts/audit-dependencies.py ../marin-magic --fail   # exit 1 when anything is listed
    python3 scripts/audit-dependencies.py --check-list            # check the approved list itself

The list is marin-digital-standards/security/approved-dependencies.json, next to this repo unless --list names another.
It is never read from the repo being checked, so an app cannot approve itself. When the list is missing or cannot be
read the audit exits 2, with or without --fail: no list is never a pass. The policy is
marin-digital-standards/security/dependencies.md.

It looks at library files and fonts, packages (package.json, lock files, requirements files, imports), install commands,
GitHub Actions, containers, the Node and Python versions in workflows, other repos a workflow checks out, and the outside
hosts a page or security.json names. It cannot recognize a short piece of copied code, or what a data job downloads.

A line that starts with "Note:" is not a problem. No dependencies.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LIST = ROOT.parent / "marin-digital-standards/security/approved-dependencies.json"
REQUEST = "file a request (marin-digital-standards/security/dependencies.md)"
OWN_ORG = "marincountygov/"
OWN_HOST = "marincountygov.github.io"
KINDS = {"file", "npm", "pypi", "action", "container", "repository", "runtime", "system", "host", "service"}
TYPES = {"visitor", "build", "test"}
SKIP_DIRS = {".git", "node_modules", "__pycache__"}
LIBRARY_DIRS = {"vendor", "lib", "libs", "third-party", "third_party"}
CODE = {".js", ".mjs", ".cjs", ".css"}
BINARY = {".woff", ".woff2", ".ttf", ".otf", ".eot", ".wasm", ".jar", ".whl", ".tgz", ".exe", ".dll", ".so", ".dylib", ".node"}
# Package managers this audit does not read. One turning up means a new way in, so the file itself is listed.
OTHER_MANIFESTS = {"yarn.lock", "pnpm-lock.yaml", "bun.lockb", "bun.lock", "deno.json", "deno.lock", "Pipfile", "Pipfile.lock", "poetry.lock",
                   "uv.lock", "pyproject.toml", "setup.py", "setup.cfg", "Gemfile", "Gemfile.lock", "go.mod", "Cargo.toml", "composer.json", "bower.json", ".gitmodules"}
LONG_LINE = 2000
LARGE = 400_000
COMMIT = re.compile(r"[0-9a-f]{40}")
SHA256 = re.compile(r"[0-9a-f]{64}")
DATE = re.compile(r"\d{4}-\d\d-\d\d")
BANNER = re.compile(r"/\*!|@license|@preserve")
# The start of a command: the start of a line, or after && ; | ( and then sudo.
COMMAND = r"(?:^|&&|;|\||\(|\brun:)\s*-?\s*(?:sudo\s+)?"
NODE_BUILTINS = set("""assert async_hooks buffer child_process cluster console constants crypto dgram diagnostics_channel dns domain events fs http
http2 https inspector module net os path perf_hooks process punycode querystring readline repl stream string_decoder sys timers tls trace_events tty url
util v8 vm wasi worker_threads zlib""".split())


class ListError(Exception):
    """The approved list is missing or cannot be read."""


def load_list(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ListError(f"cannot read the approved list at {path}: {error}") from error
    if not isinstance(data, dict) or not isinstance(data.get("dependencies"), list) or not data["dependencies"]:
        raise ListError(f"the approved list at {path} has no dependencies")
    return data


def check_list(data: dict) -> list[str]:
    """Problems in the approved list itself: a missing answer, a range for a version, one library at two versions."""
    found = []
    versions: dict[tuple[str, str], set[str]] = {}
    for index, entry in enumerate(data["dependencies"]):
        name = f"{entry.get('name') or f'entry {index + 1}'} ({entry.get('kind')})"
        for field in ("name", "version", "kind", "type", "repos", "use", "source", "license", "owner", "reason", "approved", "review"):
            if not entry.get(field):
                found.append(f"{name}: no {field}")
        kind, version = entry.get("kind"), str(entry.get("version", ""))
        if kind not in KINDS:
            found.append(f"{name}: kind is not one of {', '.join(sorted(KINDS))}")
        if entry.get("type") not in TYPES:
            found.append(f"{name}: type is not visitor, build or test")
        repos = entry.get("repos")
        if not isinstance(repos, list) or ("*" in repos and len(repos) > 1):
            found.append(f"{name}: repos is a list of repo names, or [\"*\"] alone")
        for field in ("approved", "review", "ends"):
            if entry.get(field) and not is_date(entry[field]):
                found.append(f"{name}: {field} is not a date (YYYY-MM-DD)")
        # A file's checksum names it exactly, so its version can be words (a font has no release number).
        if (kind in {"npm", "pypi", "container"} and not re.match(r"v?\d", version)) or re.search(r"[\^~*<>=]|\blatest\b", version):
            found.append(f"{name}: version is not exact")
        if kind in {"action", "repository"} and not COMMIT.fullmatch(entry.get("commit", "")):
            found.append(f"{name}: no commit (40 characters)")
        if kind == "file" and not (entry.get("sha256") and all(SHA256.fullmatch(s) for s in entry["sha256"].values())):
            found.append(f"{name}: no sha256 for its files")
        if kind == "npm" and not entry.get("integrity"):
            found.append(f"{name}: no integrity value")
        if kind == "host" and not entry.get("directives"):
            found.append(f"{name}: no directives")
        advisories = entry.get("advisories")
        if advisories is not None and (kind != "file" or not isinstance(advisories, dict) or advisories.get("ecosystem") not in {"npm", "pip"} or not advisories.get("package")):
            found.append(f"{name}: advisories is for a library file, and names its ecosystem (npm or pip) and package")
        for accepted in entry.get("acceptedAdvisories", []):
            if not (isinstance(accepted, dict) and str(accepted.get("id", "")).startswith("GHSA-") and accepted.get("reason") and is_date(str(accepted.get("until", "")))):
                found.append(f"{name}: an accepted advisory needs id (GHSA-...), reason and until (YYYY-MM-DD)")
        for part in entry.get("brings", []):
            if not (part.get("name") and part.get("version")):
                found.append(f"{name}: a package it brings has no name or version")
        if not entry.get("ends"):
            versions.setdefault((str(kind), str(entry.get("name"))), set()).add(version)
    for (kind, name), known in sorted(versions.items()):
        if len(known) > 1 and kind not in {"host", "runtime"}:
            found.append(f"{name} ({kind}): {len(known)} versions are approved ({', '.join(sorted(known))}); use one, or give the old one an end date")
    for item in data.get("firstParty", []):
        if not (item.get("repo") and item.get("path") and item.get("reason")):
            found.append(f"firstParty: {item} needs repo, path and reason")
    return found


def is_date(text: str) -> bool:
    try:
        return bool(DATE.fullmatch(str(text))) and bool(datetime.date.fromisoformat(text))
    except ValueError:
        return False


def package_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def repo_files(root: Path) -> list[Path]:
    """The files git tracks or would add, so an ignored build folder is not listed. Without git, every file."""
    listed = subprocess.run(["git", "-C", str(root), "ls-files", "-coz", "--exclude-standard"], capture_output=True)
    if listed.returncode == 0 and (root / ".git").exists():
        names = [os.fsdecode(name) for name in listed.stdout.split(b"\0") if name]
        paths = [root / name for name in names]
    else:
        paths = [path for path in root.rglob("*")]
    return sorted({p for p in paths if p.is_file() and not SKIP_DIRS & set(p.relative_to(root).parts[:-1])})


class Audit:
    def __init__(self, root: Path, name: str, data: dict, today: str):
        self.root, self.name, self.today = root, name, today
        self.entries = data["dependencies"]
        self.first_party = [item["path"] for item in data.get("firstParty", []) if item.get("repo") in (name, "*")]
        self.problems: list[str] = []
        self.notes: list[str] = []
        self.used: set[int] = set()
        self.files = repo_files(root)
        self.own_modules = {p.stem for p in self.files if p.suffix == ".py"} | {part for p in self.files if p.suffix == ".py" for part in p.relative_to(root).parts[:-1]}

    def add(self, where: str, message: str) -> None:
        line = f"{where}: {message}"
        if line not in self.problems:
            self.problems.append(line)

    def allowed(self, entry: dict) -> bool:
        return entry["repos"] == ["*"] or self.name in entry["repos"]

    def use(self, entry: dict, where: str) -> None:
        """Record that an approved entry is used here. One for another repo, or past its end date, is a problem."""
        self.used.add(id(entry))
        if not self.allowed(entry):
            self.add(where, f"{entry['name']} is approved for {', '.join(entry['repos'])}, not for {self.name}; {REQUEST}")
        ends = entry.get("ends")
        if ends and ends < self.today:
            self.add(where, f"the approval for {entry['name']} ended {ends}; remove it, or {REQUEST}")
        elif ends and (datetime.date.fromisoformat(ends) - datetime.date.fromisoformat(self.today)).days <= 30:
            note = f"the approval for {entry['name']} ends {ends}"
            if note not in self.notes:
                self.notes.append(note)

    def find(self, kind: str, name: str) -> list[dict]:
        """The entries with this name, those for this repo first."""
        key = package_name if kind in {"npm", "pypi"} else str
        return sorted((e for e in self.entries if e["kind"] == kind and key(e["name"]) == key(name)), key=lambda e: not self.allowed(e))

    def need(self, kind: str, name: str, version: str | None, where: str, what: str) -> None:
        entries = self.find(kind, name)
        if not entries:
            self.add(where, f"{what} {name} is not on the approved list; {REQUEST}")
            return
        match = next((e for e in entries if version is None or str(e["version"]) == str(version)), None)
        if match is None:
            self.add(where, f"{what} {name} is {version}, but {entries[0]['version']} is approved")
            return
        self.use(match, where)

    # Library files ------------------------------------------------------------------------------------------------

    def library_files(self) -> None:
        known = {sha: entry for entry in self.entries if entry["kind"] == "file" for sha in entry["sha256"].values()}
        manifest = self.root / "vendor/marinos/manifest.json"
        shell = shell_hashes(manifest)
        for path in self.files:
            rel = path.relative_to(self.root).as_posix()
            suffix = path.suffix.lower()
            if path.is_symlink() or suffix not in CODE | BINARY:
                continue
            data = path.read_bytes()
            sha = hashlib.sha256(data).hexdigest()
            if sha in known:
                self.use(known[sha], rel)
                continue
            if rel.startswith("vendor/marinos/"):
                # The shell is our own code, but only the files its manifest lists.
                if shell.get(rel.removeprefix("vendor/marinos/")) != sha:
                    self.add(rel, "is not a file of the installed App Shell (vendor/marinos/manifest.json)")
                continue
            if any(rel == own or (own.endswith("/") and rel.startswith(own)) for own in self.first_party):
                continue
            why = library_reason(rel, suffix, data)
            if not why:
                continue
            by_name = next((e for e in self.entries if e["kind"] == "file" and path.name in e["sha256"]), None)
            if by_name:
                self.add(rel, f"does not match the approved {by_name['name']} {by_name['version']} (its checksum is different)")
            else:
                self.add(rel, f"{why}, and is not on the approved list; {REQUEST}")

    # Packages -----------------------------------------------------------------------------------------------------

    def packages(self) -> None:
        for path in self.files:
            rel = path.relative_to(self.root).as_posix()
            if path.name in OTHER_MANIFESTS:
                self.add(rel, f"is a package manager this repo has no approval for; {REQUEST}")
            elif path.name == "package.json":
                self.package_json(path, rel)
            elif path.name in {"package-lock.json", "npm-shrinkwrap.json"}:
                self.package_lock(path, rel)
            elif re.fullmatch(r".*requirements.*\.(txt|in)", path.name):
                for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                    line = line.split("#")[0].strip()
                    if line and not line.startswith(("-r ", "--")):
                        self.pip_package(line, rel)

    def package_json(self, path: Path, rel: str) -> None:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            self.add(rel, "cannot be read as JSON")
            return
        for group in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
            for name, version in (data.get(group) or {}).items():
                if not re.fullmatch(r"\d+\.\d+\.\d+[\w.-]*", version):
                    self.add(rel, f"package {name} is \"{version}\"; name one exact version")
                    self.need("npm", name, None, rel, "package")
                else:
                    self.need("npm", name, version, rel, "package")
        node = (data.get("engines") or {}).get("node")
        if node and re.search(r"\d+", node):
            self.need("runtime", "Node.js", re.search(r"\d+", node).group(), rel, "the version of")

    def package_lock(self, path: Path, rel: str) -> None:
        try:
            packages = json.loads(path.read_text(encoding="utf-8")).get("packages")
        except ValueError:
            packages = None
        if packages is None:
            self.add(rel, "cannot be read as a lock file; write it again with a current npm")
            return
        for key, package in packages.items():
            if not key:
                continue
            name = key.rsplit("node_modules/", 1)[-1]
            version, integrity = package.get("version"), package.get("integrity")
            entry, part = next(((e, e) for e in self.find("npm", name) if e["version"] == version), (None, None))
            if not entry:
                entry, part = next(((e, p) for e in self.entries if e["kind"] == "npm" and self.allowed(e) for p in e.get("brings", [])
                                    if p["name"] == name and p["version"] == version), (None, None))
            if not entry:
                self.add(rel, f"package {name} {version} is not on the approved list, as itself or as part of another package; {REQUEST}")
            elif integrity != part.get("integrity"):
                self.add(rel, f"package {name} {version} does not match the approved checksum")
            else:
                self.use(entry, rel)

    def pip_package(self, text: str, where: str) -> None:
        match = re.match(r"([A-Za-z0-9][\w.-]*)(?:\[[^\]]*\])?\s*(.*)$", text.split(";")[0].strip())
        if not match or "://" in text:
            self.add(where, f"package {text} is not from the Python package index; {REQUEST}")
            return
        name, version = match.group(1), re.fullmatch(r"==\s*(\d[\w.]*)", match.group(2).strip())
        if not version:
            self.add(where, f"package {name} has no exact version (write {name}==1.2.3)")
        self.need("pypi", name, version.group(1) if version else None, where, "package")

    def imports(self) -> None:
        """Packages the code imports. A package can be used without being written down in a requirements file."""
        modules = {m: e["name"] for e in self.entries if e["kind"] == "pypi" for m in e.get("modules", [e["name"].lower()])}
        for path in self.files:
            rel = path.relative_to(self.root).as_posix()
            if path.suffix == ".py":
                for match in re.finditer(r"(?m)^[ \t]*(?:from[ \t]+([A-Za-z_]\w*)[\w.]*[ \t]+import\b|import[ \t]+([A-Za-z_][\w., \t]*))", path.read_text(encoding="utf-8", errors="replace")):
                    for name in [match.group(1)] if match.group(1) else [part.split(" as ")[0].strip() for part in match.group(2).split(",")]:
                        name = name.split(".")[0].split(" ")[0]
                        if name and name not in sys.stdlib_module_names and name not in self.own_modules:
                            self.need("pypi", modules.get(name, name), None, rel, "package")
            elif path.suffix in {".js", ".mjs", ".cjs"} and path.stat().st_size < LARGE and not library_reason(rel, path.suffix, path.read_bytes()):
                for match in re.finditer(r"""(?m)^\s*(?:import\s+|(?:import|export)\b[^'"\n;=]*\bfrom\s*)['"]([^'"\s]+)['"]|\brequire\(\s*['"]([^'"\s]+)['"]\s*\)|\bimport\(\s*['"]([^'"\s]+)['"]""", path.read_text(encoding="utf-8", errors="replace")):
                    name = match.group(1) or match.group(2) or match.group(3)
                    if name.startswith((".", "/", "node:")) or name.split("/")[0] in NODE_BUILTINS or name.startswith(("http:", "https:")):
                        continue
                    name = "/".join(name.split("/")[:2]) if name.startswith("@") else name.split("/")[0]
                    self.need("npm", name, None, rel, "package")

    # Workflows and install commands -------------------------------------------------------------------------------

    def workflows(self) -> None:
        for path in self.files:
            rel = path.relative_to(self.root).as_posix()
            is_workflow = rel.startswith(".github/") and path.suffix in {".yml", ".yaml"}
            if not is_workflow and path.suffix not in {".sh", ".bash"} and not path.name.startswith("Dockerfile"):
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            text = re.sub(r"\\\n\s*", " ", re.sub(r"(?m)(^|\s)#(?!!).*$", r"\1", text))
            if is_workflow:
                self.workflow(text, rel)
            for image in re.findall(r"(?mi)^\s*FROM\s+(\S+)", text) if path.name.startswith("Dockerfile") else []:
                self.image(image, rel)
            self.commands(text, rel)

    def workflow(self, text: str, rel: str) -> None:
        for name in re.findall(r"(?m)^\s*-?\s*uses:\s*['\"]?([^\s'\"]+)", text):
            if name.startswith(("./", OWN_ORG)):
                continue
            if name.startswith("docker://"):
                self.image(name.removeprefix("docker://"), rel)
                continue
            action, _, ref = name.partition("@")
            if not COMMIT.fullmatch(ref):
                self.add(rel, f"{name} is not pinned; name the exact commit")
                self.need("action", action, None, rel, "action")
                continue
            self.commit("action", action, ref, rel)
        for block in re.split(r"(?m)^\s*-\s", text):
            other = re.search(r"(?m)^\s*repository:\s*['\"]?([^\s'\"]+)", block)
            if other and not other.group(1).startswith((OWN_ORG, "${{")):
                ref = re.search(r"(?m)^\s*ref:\s*['\"]?([^\s'\"]+)", block)
                self.commit("repository", other.group(1), ref.group(1) if ref else "", rel)
        for image in re.findall(r"(?m)^\s*(?:container|image):\s*['\"]?([^\s'\"{]+)", text):
            self.image(image, rel)
        for tool, name in (("node", "Node.js"), ("python", "Python")):
            for version in re.findall(rf"(?m)^\s*{tool}-version:\s*['\"]?([^\s'\"]+)", text):
                self.need("runtime", name, version, rel, "the version of")

    def commit(self, kind: str, name: str, ref: str, rel: str) -> None:
        entries = self.find(kind, name)
        match = next((e for e in entries if e["commit"] == ref), None)
        if match:
            self.use(match, rel)
        elif entries:
            self.add(rel, f"{name} is at {ref or 'no commit'}, but {entries[0]['commit']} ({entries[0]['version']}) is approved")
        else:
            self.add(rel, f"{kind} {name} is not on the approved list; {REQUEST}")

    def image(self, image: str, rel: str) -> None:
        name, _, tag = image.partition("@")[0].rpartition(":")
        if not name or not re.search(r"\d", tag):
            self.add(rel, f"container {image} has no exact version")
            return
        self.need("container", name, tag, rel, "container")

    def commands(self, text: str, rel: str) -> None:
        for match in re.finditer(rf"(?m){COMMAND}((?:python3?\s+-m\s+)?pip3?\s+install|npm\s+(?:install|i|add|pack|exec)|npx|yarn|pnpm|bunx?|brew\s+install|gem\s+install|cargo\s+install|go\s+install|apt(?:-get)?\s+install|curl|wget)\b([^\n;|&)]*)", text):
            command, rest = re.sub(r"\s+", " ", match.group(1)), match.group(2)
            try:
                words = shlex.split(rest)
            except ValueError:
                words = rest.split()
            if command in {"curl", "wget"}:
                for host in re.findall(r"https?://([^/\s'\"$]+)", rest):
                    if host not in {OWN_HOST, "localhost", "127.0.0.1"} and not re.match(r"(localhost|127\.0\.0\.1):", host):
                        if not any(host == h for e in self.entries if e["kind"] in {"host", "service"} and self.allowed(e) for h in e.get("hosts", [])):
                            self.add(rel, f"downloads from {host}, which is not on the approved list; {REQUEST}")
                continue
            names, skip = [], False
            for word in words:
                if skip:
                    skip = False
                elif word in {"-r", "--requirement", "-c", "--constraint", "--pack-destination", "--target", "-t", "--prefix"}:
                    skip = True
                elif not word.startswith("-"):
                    names.append(word)
            for name in names:
                if "pip" in command:
                    self.pip_package(name, rel)
                elif command.startswith("apt"):
                    self.need("system", name, None, rel, "system package")
                elif command.startswith("npm") or command == "npx":
                    package, _, version = name.rpartition("@")
                    if not package:
                        self.add(rel, f"package {name} has no exact version (write {name}@1.2.3)")
                    self.need("npm", package or name, version if package else None, rel, "package")
                    if command == "npx":
                        break
                else:
                    self.add(rel, f"runs `{command}`; {REQUEST}")
                    break

    # Outside hosts ------------------------------------------------------------------------------------------------

    def hosts(self) -> None:
        security = self.root / "security.json"
        if security.is_file():
            try:
                directives = (json.loads(security.read_text(encoding="utf-8")).get("csp") or {}).get("directives") or {}
            except ValueError:
                directives = {}
                self.add("security.json", "cannot be read as JSON")
            for directive, sources in directives.items():
                for source in sources if isinstance(sources, list) else []:
                    if source.startswith("'") or source in {"data:", "blob:"}:
                        continue
                    self.host(source, directive, "security.json")
        tag = re.compile(r"<(script|link|img|iframe|video|audio|source|embed|object|track)\b[^>]*?\b(?:src|href|data)\s*=\s*[\"'](?:https?:)?//([^/\"']+)[^>]*>", re.I)
        directive = {"script": "script-src", "img": "img-src", "iframe": "frame-src", "video": "media-src", "audio": "media-src", "source": "media-src", "track": "media-src",
                     "embed": "object-src", "object": "object-src"}
        for path in self.files:
            rel = path.relative_to(self.root).as_posix()
            if {"vendor", "tests", "plans"} & set(path.relative_to(self.root).parts[:-1]):
                continue
            if path.suffix == ".html":
                text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8", errors="replace"), flags=re.S)
                for match in tag.finditer(text):
                    kind = match.group(1).lower()
                    if kind == "link":
                        rel_value = (re.search(r"\brel\s*=\s*[\"']([^\"']+)", match.group()) or [None, ""])[1].lower()
                        if not set(rel_value.split()) & {"stylesheet", "preconnect", "dns-prefetch", "preload", "modulepreload", "prefetch", "icon", "manifest"}:
                            continue
                        if set(rel_value.split()) & {"preconnect", "dns-prefetch"}:
                            self.host(match.group(2), None, rel)
                            continue
                        self.host(match.group(2), "style-src" if "stylesheet" in rel_value else "default-src", rel)
                    else:
                        self.host(match.group(2), directive[kind], rel)
            elif path.suffix == ".css":
                for host in re.findall(r"(?:url\(|@import)\s*['\"]?(?:https?:)?//([^/'\")]+)", path.read_text(encoding="utf-8", errors="replace")):
                    self.host(host, "style-src", rel)
            elif path.suffix in {".js", ".mjs"}:
                for host in re.findall(r"(?:\bimport\s*\(|\bfrom|\bimportScripts\s*\()\s*['\"`]https?://([^/'\"`]+)", path.read_text(encoding="utf-8", errors="replace")):
                    self.host(host, "script-src", rel)

    def host(self, source: str, directive: str | None, where: str) -> None:
        name = re.sub(r"^[a-z]+://", "", source).split("/")[0]
        if name == OWN_HOST:
            return
        entries = [e for e in self.entries if e["kind"] == "host" and name in e.get("hosts", [])]
        match = next((e for e in entries if self.allowed(e) and (directive is None or directive in e["directives"])), None)
        if match:
            self.use(match, where)
        else:
            self.add(where, f"outside host {name}{f' ({directive})' if directive else ''} is not approved for {self.name}; {REQUEST}")

    def run(self) -> "Audit":
        self.library_files()
        self.packages()
        self.imports()
        self.workflows()
        self.hosts()
        for entry in self.entries:
            if self.name in entry["repos"] and id(entry) not in self.used and entry["kind"] != "service":
                self.notes.append(f"{entry['name']} is approved for {self.name} but not found; take it off the list if it is gone")
            if id(entry) in self.used and entry["review"] < self.today:
                self.notes.append(f"the yearly review of {entry['name']} was due {entry['review']}")
        return self


def shell_hashes(manifest: Path) -> dict[str, str]:
    """Each file of the installed shell and its checksum, from the manifest the installer writes."""
    try:
        files = json.loads(manifest.read_text(encoding="utf-8")).get("files", {})
    except (OSError, ValueError):
        return {}
    pairs = files.items() if isinstance(files, dict) else ((f.get("path"), f) for f in files)
    return {str(name): (value.get("sha256") if isinstance(value, dict) else str(value)) for name, value in pairs}


def library_reason(rel: str, suffix: str, data: bytes) -> str | None:
    """Why a file looks like outside code, or None."""
    if suffix in BINARY:
        return "is a font or a compiled file"
    if ".min." in rel.rsplit("/", 1)[-1]:
        return "is a minified file"
    if LIBRARY_DIRS & set(rel.split("/")[:-1]):
        return "is in a folder for libraries"
    if len(data) > LARGE:
        return "is a large file"
    text = data.decode("utf-8", errors="replace")
    if any(len(line) > LONG_LINE for line in text.split("\n")):
        return "has minified code in it"
    if BANNER.search(text):
        return "has a library's license comment in it"
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repo", nargs="?", default=".", help="the repo's folder")
    parser.add_argument("--name", help="the repo's name on GitHub, when its folder has another name")
    parser.add_argument("--list", type=Path, default=DEFAULT_LIST, help="the approved list")
    parser.add_argument("--check-list", action="store_true", help="check the approved list itself, not a repo")
    parser.add_argument("--today", default=datetime.date.today().isoformat(), help="the date to compare end dates with")
    parser.add_argument("--fail", action="store_true", help="exit 1 when anything is found")
    args = parser.parse_args()
    try:
        data = load_list(args.list)
    except ListError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    problems = check_list(data)
    if args.check_list or problems:
        for problem in problems:
            print(f"  {problem}")
        print(f"Approved list: {len(data['dependencies'])} entries, {len(problems)} problem(s).")
        return 1 if problems else 0
    root = Path(args.repo).resolve()
    if not root.is_dir():
        print(f"ERROR: {root} is not a folder", file=sys.stderr)
        return 2
    audit = Audit(root, args.name or root.name, data, args.today).run()
    for problem in audit.problems:
        print(f"  {problem}")
    for note in audit.notes:
        print(f"Note: {note}.")
    print(f"Dependencies: {audit.name}: {len(audit.problems)} problem(s).")
    return 1 if audit.problems and args.fail else 0


if __name__ == "__main__":
    sys.exit(main())
