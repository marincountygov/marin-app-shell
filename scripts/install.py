#!/usr/bin/env python3
"""Install the pinned shell, companion assets, and marin.yml platform.shell together."""
from __future__ import annotations

import argparse
import contextlib
from dataclasses import dataclass
import json
import os
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from typing import Callable
from urllib.parse import urlsplit
from assets import (ROOT, FONT_PATHS, ICON_NAMES, AssetError, require, require_plain_path,
                    resolve_fonts, verify_file)
from build import verify_distribution
from marin_manifest import parse_manifest, read_pwa
import marin_pwa


@dataclass(frozen=True)
class GeneratedFile:
    """A prepared file staged with the original destination's permission bits."""
    data: bytes
    mode: int


@dataclass(frozen=True)
class FileState:
    data: bytes
    identity: tuple[int, ...]
    mode: int


class InstallInterrupted(AssetError):
    def __init__(self, signum: int) -> None:
        self.signum = signum
        super().__init__(f"Installation interrupted by signal {signum}")


Source = Path | GeneratedFile


def read_file_state(path: Path, boundary: Path) -> FileState:
    """Detect replacement, permission changes, or edits during preparation."""
    require_plain_path(path, boundary)
    def identity(st: os.stat_result) -> tuple[int, ...]:
        return (st.st_dev, st.st_ino, st.st_mode, st.st_size, st.st_mtime_ns, st.st_ctime_ns)
    before = path.lstat()
    require(stat.S_ISREG(before.st_mode), f"Expected a regular file: {path}")
    data = path.read_bytes()
    after = path.lstat()
    require(identity(before) == identity(after), f"File changed while reading: {path}; retry after review")
    return FileState(data, identity(after), stat.S_IMODE(after.st_mode))


@contextlib.contextmanager
def interruption_guard():
    """Convert normal termination signals into exceptions the transaction can undo.

    SIGKILL and power loss cannot be handled. Recovery remains on disk in that case.
    Only the main thread may install process signal handlers.
    """
    saved = {}
    if threading.current_thread() is threading.main_thread():
        def interrupted(signum, _frame):
            # Do not let repeated Ctrl+C/TERM interrupt rollback itself.
            for number in saved:
                signal.signal(number, signal.SIG_IGN)
            raise InstallInterrupted(signum)
        for name in ("SIGINT", "SIGTERM", "SIGHUP"):
            number = getattr(signal, name, None)
            if number is not None:
                saved[number] = signal.getsignal(number)
                signal.signal(number, interrupted)
    try:
        yield
    except BaseException:
        for number in saved:
            signal.signal(number, signal.SIG_IGN)
        raise
    finally:
        for number, handler in saved.items():
            signal.signal(number, handler)


def remove(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    elif path.exists() or path.is_symlink():
        path.unlink()


def preflight_destinations(base: Path, sources: dict[str, Source]) -> None:
    for relative, source in sources.items():
        target = base / relative
        require_plain_path(target, base)
        parent = target.parent
        while parent != base:
            require(not parent.exists() or parent.is_dir(), f"Expected a directory: {parent}")
            parent = parent.parent
        if target.exists():
            want_directory = isinstance(source, Path) and source.is_dir()
            require(target.is_dir() if want_directory else target.is_file(),
                    f"Destination has wrong type: {target}")


def replace_many(base: Path, sources: dict[str, Source], validate: Callable | None = None,
                 expected_files: dict[str, FileState] | None = None) -> None:
    """Stage and validate inputs, then roll back handled failures as one operation.

    This is NOT a filesystem-wide atomic transaction: concurrent readers can see
    intermediate states. Power loss/SIGKILL can leave a recovery directory and
    lock, retained rather than guessed away. Shared callers (font/UI sync) may
    still pass ordinary Path sources and omit expected_files/validate.
    """
    expected_files = expected_files or {}
    def unchanged(relative: str) -> None:
        if relative in expected_files:
            require(read_file_state(base / relative, base) == expected_files[relative],
                    f"{relative} changed while installation was being prepared; "
                    "refusing to overwrite it. Review changes and retry")
    preflight_destinations(base, sources)
    lock = base / ".marinos-install.lock"
    try:
        lock.mkdir()
    except FileExistsError as exc:
        raise AssetError(f"Install lock exists: {lock}. Check for another process or unfinished recovery.") from exc
    work: Path | None = None
    # Record intent before each rename; rollback inspects backup/stage presence.
    # This also handles an interrupt immediately after os.replace succeeds.
    attempted: list[tuple[str, bool]] = []
    created: list[Path] = []
    preserve_recovery = False
    with interruption_guard():
        try:
            for relative in expected_files:
                unchanged(relative)
            work = Path(tempfile.mkdtemp(prefix=".marinos-install.", dir=base))
            (lock / "transaction.txt").write_text(str(work) + "\n", encoding="utf-8")
            for relative, source in sources.items():
                stage = work / "new" / relative
                stage.parent.mkdir(parents=True, exist_ok=True)
                if isinstance(source, GeneratedFile):
                    stage.write_bytes(source.data)
                    stage.chmod(source.mode)
                elif source.is_dir():
                    shutil.copytree(source, stage)
                else:
                    shutil.copy2(source, stage)
            if validate is not None:
                validate(work / "new")
            # All inputs (including updated YAML) have now passed validation.
            # Check again before changing ANY managed destination.
            for relative in expected_files:
                unchanged(relative)
            preflight_destinations(base, sources)
            for relative in sources:
                unchanged(relative)
                target = base / relative
                parent = target.parent
                missing = []
                while not parent.exists():
                    missing.append(parent)
                    parent = parent.parent
                for path in reversed(missing):
                    path.mkdir()
                    created.append(path)
                had_original = target.exists()
                attempted.append((relative, had_original))
                if had_original:
                    backup = work / "old" / relative
                    backup.parent.mkdir(parents=True, exist_ok=True)
                    os.replace(target, backup)
                os.replace(work / "new" / relative, target)
            if validate is not None:
                validate(base)
        except BaseException:
            # Ignore repeat signals while restoring backups.
            if threading.current_thread() is threading.main_thread():
                for name in ("SIGINT", "SIGTERM", "SIGHUP"):
                    number = getattr(signal, name, None)
                    if number is not None:
                        signal.signal(number, signal.SIG_IGN)
            try:
                for relative, had_original in reversed(attempted):
                    backup = work / "old" / relative
                    stage = work / "new" / relative
                    target = base / relative
                    if backup.exists():
                        remove(target)
                        os.replace(backup, target)
                    elif not had_original and not stage.exists():
                        remove(target)
                for path in reversed(created):
                    if path.exists():
                        path.rmdir()
            except BaseException as recovery_error:
                preserve_recovery = True
                print(f"ERROR: Recovery needs inspection: {work}; lock retained. {recovery_error}", file=sys.stderr)
            raise
        finally:
            # Once validation/rollback has finished, do not interrupt removal of
            # the recovery data and lock. The guard restores handlers on exit.
            if threading.current_thread() is threading.main_thread():
                for name in ("SIGINT", "SIGTERM", "SIGHUP"):
                    number = getattr(signal, name, None)
                    if number is not None:
                        signal.signal(number, signal.SIG_IGN)
            if not preserve_recovery:
                if work is not None:
                    shutil.rmtree(work)
                shutil.rmtree(lock)


def app_root(value: str | Path, root: Path) -> Path:
    app = Path(value).expanduser().absolute()
    require(app.is_dir() and not app.is_symlink(), f"Application directory missing or a symlink: {app}")
    require_plain_path(app / "marin.yml", app)
    require((app / "marin.yml").is_file(), f"Expected {app}/marin.yml; refusing unknown directory")
    actual, shell = app.resolve(), root.resolve()
    require(not actual.is_relative_to(shell) and not shell.is_relative_to(actual),
            "Install target must be an independent app directory, not the shell or its ancestor")
    return app


def verify_installed_files(app: Path, manifest: dict, expected_manifest: bytes | None) -> None:
    """The installed shell, fonts and icons are exactly what `manifest` lists, byte for byte."""
    shell = app / "vendor/marinos"
    require_plain_path(shell, app)
    require(shell.is_dir(), f"Installed shell missing: {shell}")
    required = set(manifest["files"]) | {"manifest.json"}
    actual = {p.relative_to(shell).as_posix() for p in shell.rglob("*") if p.is_file() or p.is_symlink()}
    require(actual == required, "Installed shell file inventory differs from the pinned release")
    if expected_manifest is not None:
        require((shell / "manifest.json").read_bytes() == expected_manifest,
                "Installed shell manifest differs from this release")
    for relative, meta in manifest["files"].items():
        require_plain_path(shell / relative, app)
        verify_file(shell / relative, meta, relative)
    for relative, meta in {**manifest.get("fontAssets", {}), **manifest.get("companionIcons", {})}.items():
        require_plain_path(app / relative, app)
        verify_file(app / relative, meta, relative)


def check_app(app: Path, root: Path = ROOT) -> None:
    """Strict: the app has exactly the release in `root` installed. Used by the installer's own final validation."""
    manifest = verify_distribution(root)
    state = read_file_state(app / "marin.yml", app)
    declared = parse_manifest(state.data).version
    require(declared == manifest["shellVersion"],
            f"marin.yml platform.shell is {declared}; this release requires {manifest['shellVersion']}")
    verify_installed_files(app, manifest, (root / "dist/manifest.json").read_bytes())


def version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def check_installed(app: Path, root: Path = ROOT) -> str | None:
    """What `--check` does. An app on the release in `root` gets the strict check. An app on an older release passes when its own
    installed shell is intact, byte for byte against the manifest it was installed with, and gets a note that a newer shell is
    available: an app may lag the shell without its checks failing. A damaged install, a marin.yml that names a different shell
    than the one installed, or an app newer than the shell checkout still fails."""
    manifest = verify_distribution(root)
    state = read_file_state(app / "marin.yml", app)
    declared = parse_manifest(state.data).version
    current = manifest["shellVersion"]
    if declared == current:
        check_app(app, root)
        return None
    require(version_key(declared) < version_key(current),
            f"marin.yml platform.shell is {declared}, newer than this shell checkout ({current}); update the shell checkout")
    installed_path = app / "vendor/marinos/manifest.json"
    require_plain_path(installed_path, app)
    require(installed_path.is_file(), f"Installed shell manifest missing: {installed_path}")
    installed = json.loads(installed_path.read_bytes())
    require(installed.get("shellVersion") == declared and isinstance(installed.get("files"), dict),
            f"marin.yml platform.shell is {declared}, but the installed shell manifest says {installed.get('shellVersion')}")
    verify_installed_files(app, installed, None)
    return f"the installed shell is {declared} and the shell checkout has {current}; install it when you are ready: bash {root / 'scripts/install.sh'} {app}"


OLD_HOST = "marincountygov.github.io"  # audit-hosts: allow (the first MarinOS host: its addresses are moved to the catalog's)


def security_with_sites(text: str, sites: list[dict]) -> str:
    """An app's security.json with every MarinOS address taken from the catalog (the shell's sites.json).

    In the content policy and the list of outside data, an address in a site's folder (https://<host>/<catalog id>/<rest>)
    becomes that site's catalog address plus <rest>, and a bare MarinOS domain becomes every domain the catalog uses.
    Addresses outside MarinOS are left alone. The text is changed in place, so the file keeps its layout. A file that is not
    JSON is left as it is, for the app's own security checks to report."""
    try:
        data = json.loads(text)
    except ValueError:
        return text
    if not isinstance(data, dict):
        return text
    urls = {site["id"]: site["url"] for site in sites}
    origins = list(dict.fromkeys(f"https://{urlsplit(url).netloc}" for url in urls.values()))
    hosts = {urlsplit(url).hostname for url in urls.values()} | {OLD_HOST}
    lists = [v for v in (data.get("csp", {}).get("directives", {}) or {}).values() if isinstance(v, list)]
    lists += [v for v in (data.get("transport", {}).get("directives", {}) or {}).values() if isinstance(v, list)]
    lists.append((data.get("data") or {}).get("externalDataSources") or [])
    changes: dict[str, list[str]] = {}
    for value in {v for values in lists for v in values if isinstance(v, str)}:
        parts = urlsplit(value)
        if parts.scheme != "https" or parts.hostname not in hosts:
            continue
        first, _, rest = parts.path.lstrip("/").partition("/")
        if first in urls:
            new = [urls[first] + rest]
        elif not parts.path.strip("/"):
            new = origins
        else:
            continue
        if new != [value]:
            changes[value] = new
    for old, new in changes.items():
        text = text.replace(json.dumps(old), ", ".join(json.dumps(n) for n in new))
    changed = json.loads(text)
    def has_repeats(node) -> bool:
        if isinstance(node, list):
            items = [json.dumps(item, sort_keys=True) for item in node]
            return len(items) != len(set(items)) or any(has_repeats(item) for item in node)
        return isinstance(node, dict) and any(has_repeats(item) for item in node.values())
    if has_repeats(changed):
        # Two addresses became one: write the lists without repeats (the layout is json.dumps's).
        def unique(node):
            if isinstance(node, list):
                return [unique(item) for item in {json.dumps(i, sort_keys=True): i for i in node}.values()]
            return {k: unique(v) for k, v in node.items()} if isinstance(node, dict) else node
        text = json.dumps(unique(changed), indent=2, ensure_ascii=False) + "\n"
    return text


def install(app: Path, source: str | Path | None = None, dry_run: bool = False,
            root: Path = ROOT) -> None:
    app = app_root(app, root)
    current = read_file_state(app / "marin.yml", app)
    document = parse_manifest(current.data)
    manifest = verify_distribution(root)
    version = manifest["shellVersion"]
    updated_yaml = document.updated(version)
    # Confirm the generated document before any target write.
    require(parse_manifest(updated_yaml).version == version, "Prepared marin.yml has an incorrect shell version")
    fonts, source_description = resolve_fonts(root, source)
    sources: dict[str, Source] = {"vendor/marinos": root / "dist", **fonts}
    expected_icons = {f"vendor/icons/lucide/{name}.svg" for name in ICON_NAMES} | {"vendor/icons/lucide/LICENSE"}
    require(set(manifest.get("companionIcons", {})) == expected_icons, "Unexpected companion icon destinations")
    for relative, meta in manifest["companionIcons"].items():
        path = root / "dist" / meta["source"]
        verify_file(path, meta, relative)
        sources[relative] = path
    require(set(manifest["fontAssets"]) == set(FONT_PATHS), "Unexpected font destinations")
    # Every MarinOS address in the security settings comes from the catalog copy this release was built with.
    security_state = None
    security_path = app / "security.json"
    if security_path.is_file():
        security_state = read_file_state(security_path, app)
        sites = json.loads((root / "dist/sites.json").read_bytes())
        security = security_with_sites(security_state.data.decode("utf-8"), sites).encode("utf-8")
        if security != security_state.data:
            sources["security.json"] = GeneratedFile(security, security_state.mode)
            print("security.json: MarinOS addresses updated from the catalog")
    # Install, offline use and updates: sw.js, manifest.webmanifest and icons, drawn from marin.yml pwa: (none without it).
    pwa = read_pwa(current.data)
    pwa_expected: dict[str, FileState] = {}
    if pwa is not None:
        worker = app / marin_pwa.WORKER
        if worker.is_file():
            worker_state = read_file_state(worker, app)
            require(worker_state.data.decode("utf-8", "replace").startswith(marin_pwa.GENERATED_MARK),
                    "sw.js is the app's own worker. Remove it and its registration before pwa: (the shell registers its own)")
        template = (root / "dist" / marin_pwa.WORKER_TEMPLATE).read_text(encoding="utf-8")
        for relative, data in marin_pwa.generate(app, pwa, template, version,
                                                 incoming={k: v for k, v in sources.items() if isinstance(v, Path)}).items():
            target = app / relative
            if target.is_file():
                state = read_file_state(target, app)
                pwa_expected[relative] = state
                if state.data == data:
                    continue
            sources[relative] = GeneratedFile(data, 0o644)
        print(f"pwa: install {'on' if pwa.install else 'off'}, offline: {pwa.offline}; "
              f"wrote {', '.join(p for p in marin_pwa.pwa_paths(pwa) if p in sources) or 'nothing new'}")
    # Metadata is committed last, but belongs to the SAME rollback transaction.
    sources["marin.yml"] = GeneratedFile(updated_yaml, current.mode)
    preflight_destinations(app, sources)
    lock = app / ".marinos-install.lock"
    require(not lock.exists() and not lock.is_symlink(),
            f"Install lock exists: {lock}. Check for another process or unfinished recovery")
    print(f"Verified font source: {source_description}")
    print(f"marin.yml platform.shell: {document.version} -> {version}")
    if dry_run:
        print("Would replace only these managed paths:")
        for path in sources:
            print(f"  {path}")
        print("No files changed (--dry-run).")
        return
    def validate(stage: Path) -> None:
        check_app(stage, root)
        state = read_file_state(stage / "marin.yml", stage)
        require(state.data == updated_yaml and state.mode == current.mode,
                "Staged/installed marin.yml differs from the prepared scalar-only update")
    expected = {"marin.yml": current, **({"security.json": security_state} if "security.json" in sources else {}),
                **{relative: state for relative, state in pwa_expected.items() if relative in sources}}
    replace_many(app, sources, validate=validate, expected_files=expected)
    print(f"Installed Marin App Shell {version} in {app}")
    sync = app / "scripts/sync-security-meta.py"
    if "security.json" in sources and sync.is_file():
        # The security tags on every page are written from security.json by the app's own script.
        result = subprocess.run([sys.executable, str(sync), "--write"], cwd=app, capture_output=True, text=True)
        require(result.returncode == 0, f"scripts/sync-security-meta.py --write failed after install: {result.stderr.strip()}")
        print("Rewrote the security tags on every page from security.json.")
    print("Synchronized both font files, Open Sans license, and the shell Lucide icons/license.")
    print(f"Updated marin.yml platform.shell to {version}. Review, test, and commit the app.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", type=Path)
    parser.add_argument("--font-source", type=Path, help="Marin UI checkout (or prepared font cache); must match pinned hashes")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Preflight assets/YAML and list the version change without writing")
    mode.add_argument("--check", action="store_true", help="Verify installed assets and platform.shell without writing or needing a font source")
    args = parser.parse_args()
    if args.check:
        app = app_root(args.app, ROOT)
        lock = app / ".marinos-install.lock"
        require(not lock.exists() and not lock.is_symlink(),
                f"Install lock exists: {lock}; wait for completion or inspect recovery first")
        note = check_installed(app)
        print("Installed shell, font, icon, and marin.yml integrity: PASS")
        if note:
            print(f"NOTE: {note}")
    else:
        install(args.app, args.font_source, args.dry_run)


if __name__ == "__main__":
    try:
        main()
    except InstallInterrupted as exc:
        print(f"ERROR: {exc}. Inspect any reported recovery directory.", file=sys.stderr)
        raise SystemExit(128 + exc.signum)
    except (AssetError, OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
    except KeyboardInterrupt:
        print("ERROR: Installation interrupted; inspect any reported recovery directory.", file=sys.stderr)
        raise SystemExit(130)
