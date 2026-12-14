#!/usr/bin/env python3
"""Look up every approved package, library file and GitHub Action in GitHub's advisory database, and list the ones with a
published flaw at the approved version.

    python3 scripts/check-advisories.py          # report
    python3 scripts/check-advisories.py --fail   # exit 1 when anything is listed (the weekly marin-os job)

The list is marin-digital-standards/security/approved-dependencies.json, next to this repo unless --list names another.
It looks up npm and pypi entries and the packages each one brings, GitHub Actions, and a library file that names its
package in "advisories": {"ecosystem": "npm", "package": "chart.js"} (add "version" when the file's version is not the
package's). A file with no "advisories" (a font) is named in a note, not looked up.

An advisory that does not apply can be accepted in the entry's "acceptedAdvisories": [{"id": "GHSA-...", "reason": "...",
"until": "YYYY-MM-DD"}]. It is listed again after that date. Fix it by moving to a version without the flaw, through
the usual request (marin-digital-standards/security/dependencies.md).

It sends one request per ecosystem (npm, pip, actions) to https://api.github.com/advisories, one at a time with a pause,
with GITHUB_TOKEN when it is set. When a request fails it stops and exits 2: a lookup that did not happen is never a pass.
No dependencies.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
from pathlib import Path
import re
import sys
import time
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LIST = ROOT.parent / "marin-digital-standards/security/approved-dependencies.json"
API = "https://api.github.com/advisories"
ECOSYSTEMS = {"npm": "npm", "pypi": "pip", "action": "actions"}
CHUNK = 50


class LookupFailed(Exception):
    pass


def normalize(ecosystem: str, name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower() if ecosystem == "pip" else name.lower()


def lookups(data: dict) -> tuple[list[dict], list[str]]:
    """What to look up: one item per package and version, with the entry it came from. Also the files not looked up."""
    items, skipped = [], []
    for entry in data["dependencies"]:
        kind, version = entry.get("kind"), str(entry.get("version", ""))
        repos = ", ".join(entry.get("repos", []))
        ecosystem = ECOSYSTEMS.get(kind)
        package = entry.get("name")
        if kind == "file":
            advisories = entry.get("advisories")
            if not advisories:
                skipped.append(entry["name"])
                continue
            ecosystem, package = advisories["ecosystem"], advisories["package"]
            version = str(advisories.get("version", version))
        if not ecosystem:
            continue
        items.append({"ecosystem": ecosystem, "package": package, "version": version.lstrip("v"), "entry": entry, "repos": repos})
        for part in entry.get("brings", []):
            items.append({"ecosystem": ecosystem, "package": part["name"], "version": str(part["version"]).lstrip("v"),
                          "entry": entry, "repos": repos, "brought": True})
    return items, skipped


def fetch_github(ecosystem: str, affects: list[str]) -> list[dict]:
    """Every reviewed advisory that affects one of these name@version values. Follows the next page."""
    query = urllib.parse.urlencode({"ecosystem": ecosystem, "affects": ",".join(affects), "per_page": 100})
    url, found = f"{API}?{query}", []
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "marinos-advisory-check"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    while url:
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
                found += json.load(response)
                links = response.headers.get("Link", "")
        except Exception as error:  # noqa: BLE001 - any failure stops the run
            raise LookupFailed(f"the {ecosystem} lookup failed: {error}") from error
        match = re.search(r'<([^>]+)>;\s*rel="next"', links)
        url = match.group(1) if match else ""
        if url:
            time.sleep(1)
    return found


def version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", version)[:4])


def in_range(version: str, ranges: str) -> bool:
    """True when the version is inside a range such as ">= 1.0.0, < 1.2.3". A range it cannot read counts as inside."""
    if not ranges:
        return True
    have = version_key(version)
    for part in ranges.split(","):
        match = re.fullmatch(r"\s*(>=|<=|>|<|=)?\s*v?(\S+)\s*", part)
        if not match or not re.match(r"\d", match.group(2)):
            return True
        op, want = match.group(1) or "=", version_key(match.group(2))
        if not {">=": have >= want, "<=": have <= want, ">": have > want, "<": have < want, "=": have == want}[op]:
            return False
    return True


def check(data: dict, today: str, fetch=fetch_github, pause: float = 1.0) -> tuple[list[str], list[str]]:
    """Problems (an advisory that is not accepted, an acceptance past its date) and notes."""
    items, skipped = lookups(data)
    problems, notes = [], []
    if skipped:
        notes.append(f"Note: not looked up, no package named: {', '.join(skipped)}")
    by_ecosystem: dict[str, list[dict]] = {}
    for item in items:
        by_ecosystem.setdefault(item["ecosystem"], []).append(item)
    first = True
    for ecosystem, group in sorted(by_ecosystem.items()):
        wanted = {(normalize(ecosystem, i["package"]), i["version"]): i for i in group}
        affects = sorted({f"{i['package']}@{i['version']}" for i in group})
        for start in range(0, len(affects), CHUNK):
            if not first:
                time.sleep(pause)
            first = False
            for advisory in fetch(ecosystem, affects[start:start + CHUNK]):
                if advisory.get("withdrawn_at"):
                    continue
                for vulnerability in advisory.get("vulnerabilities") or []:
                    package = vulnerability.get("package") or {}
                    for (name, version), item in wanted.items():
                        if normalize(ecosystem, package.get("name", "")) != name or not in_range(version, vulnerability.get("vulnerable_version_range") or ""):
                            continue
                        problem = describe(item, advisory, today, patched(vulnerability))
                        if problem and problem not in problems:
                            problems.append(problem)
    for entry in data["dependencies"]:
        for accepted in entry.get("acceptedAdvisories", []):
            if str(accepted.get("until", "")) < today:
                problems.append(f"{entry['name']}: the acceptance of {accepted.get('id')} ended {accepted.get('until')}; move to a fixed version, or file a request")
    return sorted(problems, key=str.lower), notes


def patched(vulnerability: dict) -> str | None:
    """The first fixed version. The global advisory API gives text; the repository API gives {"identifier": ...}."""
    value = vulnerability.get("first_patched_version")
    return value.get("identifier") if isinstance(value, dict) else value


def describe(item: dict, advisory: dict, today: str, fixed: str | None = None) -> str:
    ghsa = advisory.get("ghsa_id", "")
    for accepted in item["entry"].get("acceptedAdvisories", []):
        if accepted.get("id") == ghsa and str(accepted.get("until", "")) >= today:
            return ""
    context = [item["repos"]] if item["repos"] else []
    if item.get("brought"):
        context.append(f"brought by {item['entry']['name']}")
    where = f" ({', '.join(context)})" if context else ""
    severity = advisory.get("severity") or "unrated"
    summary = (advisory.get("summary") or "No summary").strip().rstrip(".") + "."
    fix = f" Fixed in {fixed}." if fixed else " No fixed version yet."
    return f"{item['package']} {item['version']}{where}: {ghsa}, {severity}: {summary}{fix} {advisory.get('html_url', '')}".rstrip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--list", type=Path, default=DEFAULT_LIST, help="the approved list")
    parser.add_argument("--today", default=datetime.date.today().isoformat(), help="the date to compare acceptance dates with")
    parser.add_argument("--fail", action="store_true", help="exit 1 when anything is listed")
    args = parser.parse_args()
    try:
        data = json.loads(args.list.read_text(encoding="utf-8"))
        if not data.get("dependencies"):
            raise ValueError("it has no dependencies")
    except (OSError, ValueError) as error:
        print(f"ERROR: the approved list at {args.list} could not be read: {error}", file=sys.stderr)
        return 2
    try:
        problems, notes = check(data, args.today)
    except LookupFailed as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    for line in problems + notes:
        print(line)
    print(f"Advisories: {len(problems)} problem(s).")
    return 1 if problems and args.fail else 0


if __name__ == "__main__":
    sys.exit(main())
