#!/usr/bin/env python3
"""Run this release's footer, header and steps audits against every repo checked out next to this one, before a change starts.

    python3 scripts/sweep-apps.py            # list every problem, grouped by repo
    python3 scripts/sweep-apps.py --fail     # exit 1 when anything is listed

A repo is any sibling folder with a marin.yml (apps, the template, Marin UI, Marin OS). For each it runs this checkout's
`audit-footer.py` and `audit-header.py` (not the copy the app has installed, which may be older), and checks that the
repo's own `scripts/check.sh` runs both, so the next install keeps them. A repo with a home.json also has its home cards
checked against it (`build-home.py --check`), and its `scripts/check.sh` must run that too. Every repo gets
`audit-steps.py`, and one whose own pages use the steps layout (`nav[data-steps]`) must run it from `scripts/check.sh`. A page description (the
`.lede` under a page title) is plain text: one with a link in it is listed. The output is the whole to-do list for a
roll-out, so one pull request per repo can carry all of it. Run it again at the end: "done" means it lists nothing.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDITS = ("audit-footer.py", "audit-header.py")
LEDE_LINK = re.compile(r'<p class="[^"]*\blede\b[^"]*"[^>]*>(?:(?!</p>).)*?<a\s', re.S)
SKIP_DIRS = {"vendor", "node_modules", ".git", "tests", "archive", "dist", "build"}


def uses_steps(repo: Path) -> bool:
    """The repo's own pages (not tests or vendored copies) use the steps layout."""
    for page in repo.rglob("*.html"):
        if SKIP_DIRS & set(page.relative_to(repo).parts[:-1]):
            continue
        if "data-steps" in page.read_text(encoding="utf-8", errors="replace"):
            return True
    return False


def lede_links(repo: Path) -> list[str]:
    """A page description is plain text, never with a link in it (Marin UI, "Page descriptions")."""
    found = []
    for page in sorted(repo.rglob("*.html")):
        if SKIP_DIRS & set(page.relative_to(repo).parts[:-1]):
            continue
        if LEDE_LINK.search(page.read_text(encoding="utf-8", errors="replace")):
            found.append(f"{page.relative_to(repo).as_posix()}: the page description has a link in it; write it as plain text")
    return found


def sweep(apps_dir: Path) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for marin_yml in sorted(apps_dir.glob("*/marin.yml")):
        repo = marin_yml.parent
        if repo.resolve() == ROOT.resolve():
            continue
        problems: list[str] = []
        check = repo / "scripts/check.sh"
        check_text = check.read_text(encoding="utf-8", errors="replace") if check.is_file() else ""
        for audit in AUDITS:
            result = subprocess.run([sys.executable, str(ROOT / "scripts" / audit), str(repo)], capture_output=True, text=True)
            problems += [line for line in result.stdout.splitlines() if not line.endswith("0 problem(s).") and not line.endswith("problem(s).")]
            if check_text and audit not in check_text:
                problems.append(f"scripts/check.sh does not run vendor/marinos/{audit}")
        # Marin UI is the source of the steps script (shared/app-shell.js), so it is not checked as an app that uses it.
        if not (repo / "BRAND_VERSION").is_file():
            result = subprocess.run([sys.executable, str(ROOT / "scripts" / "audit-steps.py"), str(repo)], capture_output=True, text=True)
            problems += [line for line in result.stdout.splitlines() if not line.endswith("problem(s).")]
        if check_text and "audit-steps.py" not in check_text and uses_steps(repo):
            problems.append("scripts/check.sh does not run vendor/marinos/audit-steps.py (the pages use the steps layout)")
        if (repo / "home.json").is_file():
            result = subprocess.run([sys.executable, str(ROOT / "scripts" / "build-home.py"), str(repo), "--check"], capture_output=True, text=True)
            problems += [line for line in result.stdout.splitlines() if result.returncode]
            if check_text and "build-home.py" not in check_text:
                problems.append("scripts/check.sh does not run vendor/marinos/build-home.py . --check")
        problems += lede_links(repo)
        if problems:
            found[repo.name] = problems
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--apps-dir", type=Path, default=ROOT.parent, help="folder that holds the repo checkouts (default: next to this repo)")
    parser.add_argument("--fail", action="store_true", help="exit 1 when anything is listed")
    args = parser.parse_args()
    found = sweep(args.apps_dir)
    for name, problems in found.items():
        print(f"{name}: {len(problems)}")
        for problem in problems[:40]:
            print(f"  {problem}")
        if len(problems) > 40:
            print(f"  ... and {len(problems) - 40} more")
    print(f"Sweep: {sum(len(p) for p in found.values())} problem(s) in {len(found)} repo(s).")
    return 1 if found and args.fail else 0


if __name__ == "__main__":
    sys.exit(main())
