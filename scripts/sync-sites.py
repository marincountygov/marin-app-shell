#!/usr/bin/env python3
"""Copy every MarinOS site's id, name and address from marin-os/catalog.json into src/sites.json.

The catalog is the one place a MarinOS address is written. The shell is built with this copy, so a page has every
address the moment it loads, and installs with it, so an app's security settings name the right addresses. The live
catalog replaces the copy in the browser once it loads.

  python3 scripts/sync-sites.py            # write src/sites.json from ../marin-os/catalog.json
  python3 scripts/sync-sites.py --check    # fail when src/sites.json differs; skipped when marin-os is not checked out

No network: it reads the marin-os checkout next to this repo (or --catalog PATH).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITES = ROOT / "src/sites.json"
CATALOG = ROOT.parent / "marin-os/catalog.json"
CATALOG_URL = re.compile(r'^  const CATALOG_URL = "([^"]+)";', re.M)


def sites_from(catalog: list[dict]) -> list[dict]:
    """The fields the shell uses, in catalog order. Each id once, each address a whole https address ending in /."""
    sites, seen = [], set()
    for entry in catalog:
        site_id, name, url = entry.get("id"), entry.get("name"), entry.get("url")
        if not (isinstance(site_id, str) and isinstance(name, str) and isinstance(url, str)):
            raise SystemExit(f"catalog entry {site_id or '(no id)'} needs an id, name and url")
        if site_id in seen:
            raise SystemExit(f"catalog has {site_id} twice")
        if not re.fullmatch(r"https://[^/\s]+/(\S*/)?", url):
            raise SystemExit(f"{site_id}: {url} is not a whole https address ending in /")
        seen.add(site_id)
        site = {"id": site_id, "name": name, "url": url}
        if entry.get("unlisted"):
            site["unlisted"] = True
        sites.append(site)
    for needed in ("marin-os", "marin-data"):
        if needed not in seen:
            raise SystemExit(f"catalog has no {needed} entry; the shell reads its address from it")
    return sites


def render(sites: list[dict]) -> str:
    return json.dumps(sites, indent=2, ensure_ascii=False) + "\n"


def catalog_url_problem(sites: list[dict]) -> str | None:
    """The shell's one written address must be the catalog inside the marin-os entry."""
    match = CATALOG_URL.search((ROOT / "src/marinos.js").read_text(encoding="utf-8"))
    if not match:
        return "src/marinos.js has no CATALOG_URL line"
    marinos = next(site["url"] for site in sites if site["id"] == "marin-os")
    if match.group(1) != f"{marinos}catalog.json":
        return f"CATALOG_URL in src/marinos.js is {match.group(1)}, but the catalog's marin-os entry is at {marinos}"
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail when src/sites.json is out of date")
    parser.add_argument("--catalog", type=Path, default=CATALOG, help="path to marin-os/catalog.json")
    args = parser.parse_args()
    saved = json.loads(SITES.read_text(encoding="utf-8"))
    problem = catalog_url_problem(sites_from(saved))
    if problem:
        print(problem, file=sys.stderr)
        return 1
    if not args.catalog.is_file():
        if args.check:
            print(f"SKIP: {args.catalog} not found; src/sites.json not compared with the catalog.", file=sys.stderr)
            return 0
        print(f"{args.catalog} not found; check out marin-os next to this repo or pass --catalog", file=sys.stderr)
        return 1
    expected = render(sites_from(json.loads(args.catalog.read_text(encoding="utf-8"))))
    if args.check:
        if SITES.read_text(encoding="utf-8") != expected:
            print("src/sites.json differs from marin-os/catalog.json; run python3 scripts/sync-sites.py, then bash scripts/build.sh",
                  file=sys.stderr)
            return 1
        print(f"src/sites.json matches the catalog ({len(json.loads(expected))} sites).")
        return 0
    SITES.write_text(expected, encoding="utf-8")
    print(f"Wrote src/sites.json ({len(json.loads(expected))} sites). Run bash scripts/build.sh.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
