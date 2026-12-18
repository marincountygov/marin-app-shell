#!/usr/bin/env python3
"""Run this release's footer, header, links, action buttons, results line, cards and steps audits against every repo checked out next to this one, before a change starts.

    python3 scripts/sweep-apps.py            # list every problem, grouped by repo
    python3 scripts/sweep-apps.py --fail     # exit 1 when anything is listed
    python3 scripts/sweep-apps.py --dependencies-only --skip marin-budget --fail   # the weekly outside-code sweep (marin-os)

A repo is any sibling folder with a marin.yml (apps, the template, Marin UI, Marin OS). For each it runs this checkout's
`audit-footer.py`, `audit-header.py`, `audit-links.py`, `audit-actions.py`, `audit-descriptions.py`, `audit-charts.py` and `audit-hosts.py` (not the copy the app has installed, which may be older), and checks that the
repo's own `scripts/check.sh` runs them, so the next install keeps them. A repo with a home.json also has its home cards
checked against it (`build-home.py --check`), and its `scripts/check.sh` must run that too. Every repo gets
`audit-cards.py`, `audit-search.py`, `audit-results.py` and `audit-steps.py`; one whose own pages use the steps layout (`nav[data-steps]`) must run
`audit-steps.py` from `scripts/check.sh`, one whose own pages have a slide show (`[data-slides]`) gets `audit-slides.py` and must run it, and one with a list of results (a filter column or `<marin-results>`) must run `audit-results.py`.
Every repo gets `audit-pwa.py`; one whose marin.yml has `pwa:` must run it from `scripts/check.sh`. A page description (the
`.lede` under a page title) is plain text: one with a link in it is listed. A GitHub workflow that runs Playwright does it in
Playwright's container (`mcr.microsoft.com/playwright/python`) with `timeout-minutes`, and the image tag matches the repo's
pinned `playwright==` version, with no setup-python `cache: pip`; a page or security.json whose content policy still names MarinOS's old
`marin-os/data/` files, not the data address (`data/` under the catalog's marin-data entry), is listed, and so is a page,
security.json, doc or browser test that still names `api.github.com` (Updates read the data address now), and so is a
THIRD_PARTY_NOTICES.md that names a shell version (it goes stale; the manifest records it); one that still runs `playwright install --with-deps` is listed. A repo
with an Updates page must have `.github/workflows/pr-text.yml` running `audit-pr-text.py`, and a pull request template that
is the `## Updates` list alone. Every repo, also one without a marin.yml, gets `audit-dependencies.py` with the approved list in
marin-digital-standards, and must run the shared checks (`.github/workflows/shared-checks.yml`). The output is the whole to-do list for a
roll-out, so one pull request per repo can carry all of it. Run it again at the end: "done" means it lists nothing.
--dependencies-only runs the outside-code part alone, which does not depend on which shell release a repo has installed:
marin-os runs it every week on a fresh copy of every repo, so anything that got past a repo's own checks still turns up.
It also prints how many words each repo still types into its pages and scripts (`audit-text.py --count`), so the count can
be followed down to zero (marin-app-shell plans/TEXT-SCHEMA-PLAN.md). That count is not a problem; a repo that has started
(a text.json or text-baseline.json) and whose `audit-text.py --fail` or `build-text.py --check` fails, or whose
`scripts/check.sh` does not run them, is.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDITS = ("audit-footer.py", "audit-header.py", "audit-links.py", "audit-actions.py", "audit-descriptions.py", "audit-charts.py", "audit-hosts.py")
APPROVED_LIST = ROOT.parent / "marin-digital-standards/security/approved-dependencies.json"
# These two run the audit from their own check.yml: one holds the audit, the other the list.
OWN_DEPENDENCY_CHECK = {"marin-app-shell", "marin-digital-standards"}
LEDE_LINK = re.compile(r'<p class="[^"]*\blede\b[^"]*"[^>]*>(?:(?!</p>).)*?<a\s', re.S)
PLAYWRIGHT_IMAGE = re.compile(r"mcr\.microsoft\.com/playwright/python:v(\d+\.\d+\.\d+)")
PLAYWRIGHT_PIN = re.compile(r"^\s*playwright==(\d+\.\d+\.\d+)", re.M)
SKIP_DIRS = {"vendor", "node_modules", ".git", "tests", "archive", "dist", "build"}


def has_results(repo: Path) -> bool:
    """The repo's own pages (not tests or vendored copies) have a list of results: a filter column or <marin-results>."""
    for page in repo.rglob("*.html"):
        if SKIP_DIRS & set(page.relative_to(repo).parts[:-1]):
            continue
        text = page.read_text(encoding="utf-8", errors="replace")
        if "data-filter-column=" in text or "<marin-results" in text:
            return True
    return False


def has_updates(repo: Path) -> bool:
    """The repo's own pages have an Updates section: a <marin-app-info> whose sections include it, or data-updates-repo."""
    for page in repo.rglob("*.html"):
        if SKIP_DIRS & set(page.relative_to(repo).parts[:-1]):
            continue
        text = page.read_text(encoding="utf-8", errors="replace")
        if "data-updates-repo" in text:
            return True
        for tag in re.findall(r"<marin-app-info\b[^>]*>", text):
            sections = re.search(r'\bsections="([^"]*)"', tag)
            if not sections or "updates" in sections.group(1).split():
                return True
    return False


def pr_text_problems(repo: Path) -> list[str]:
    """An app with an Updates page checks every pull request's words and starts each body with the ## Updates list."""
    found = []
    workflow = repo / ".github/workflows/pr-text.yml"
    if not workflow.is_file() or "audit-pr-text.py" not in workflow.read_text(encoding="utf-8", errors="replace"):
        found.append(".github/workflows/pr-text.yml does not run vendor/marinos/audit-pr-text.py (the app has an Updates page)")
    template = repo / ".github/pull_request_template.md"
    text = template.read_text(encoding="utf-8", errors="replace") if template.is_file() else ""
    if "## Updates" not in text or re.search(r"(?m)^\s*[-*]\s+\[[ xX]\]", text):
        found.append(".github/pull_request_template.md is not the ## Updates list alone (see the app template)")
    return found


def uses_slides(repo: Path) -> bool:
    """The repo's own pages (not tests or vendored copies) have a slide show."""
    for page in repo.rglob("*.html"):
        if SKIP_DIRS & set(page.relative_to(repo).parts[:-1]):
            continue
        if "data-slides" in page.read_text(encoding="utf-8", errors="replace"):
            return True
    return False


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


def playwright_pin(repo: Path, workflow_text: str) -> str | None:
    """The playwright version the repo pins in tests/requirements*.txt, or else in the workflow's own pip install."""
    for requirements in sorted(repo.glob("tests/requirements*.txt")):
        match = PLAYWRIGHT_PIN.search(requirements.read_text(encoding="utf-8", errors="replace"))
        if match:
            return match.group(1)
    match = re.search(r"\bplaywright==(\d+\.\d+\.\d+)", workflow_text)
    return match.group(1) if match else None


def workflow_problems(repo: Path) -> list[str]:
    """Browser checks run in Playwright's container, not on a runner that downloads Chromium's system packages.

    `playwright install --with-deps` installs those packages from the Ubuntu mirror, which once took 10 minutes for
    35 MB and left the check hanging. The container already has Chromium and its packages."""
    found = []
    for workflow in sorted((repo / ".github/workflows").glob("*.y*ml")):
        text = workflow.read_text(encoding="utf-8", errors="replace")
        name = workflow.relative_to(repo).as_posix()
        if re.search(r"playwright install\b[^\n]*--with-deps", text):
            found.append(f"{name}: runs `playwright install --with-deps`; run the job in the mcr.microsoft.com/playwright/python container instead")
        images = PLAYWRIGHT_IMAGE.findall(text)
        if not images:
            continue
        if re.search(r"^\s*cache:\s*['\"]?pip", text, re.M):
            found.append(f"{name}: setup-python's pip cache cannot find pip inside the Playwright container; remove `cache: pip`")
        if "timeout-minutes:" not in text:
            found.append(f"{name}: the Playwright container job has no timeout-minutes")
        pin = playwright_pin(repo, text)
        if not pin:
            found.append(f"{name}: playwright is not pinned, so it can differ from the container's v{images[0]}")
        for image in sorted(set(images)):
            if pin and image != pin:
                found.append(f"{name}: the Playwright container is v{image} but the repo pins playwright=={pin}")
    return found


OLD_DATA = "marincountygov.github.io/marin-os/data/"
DATA_ADDRESS = next(site["url"] for site in json.loads((ROOT / "src/sites.json").read_text(encoding="utf-8"))
                    if site["id"] == "marin-data") + "data/"


def data_address_problems(repo: Path) -> list[str]:
    """Pages, security.json and docs (not changelogs) that still name MarinOS's old data files, not the data address."""
    files = [path for path in sorted(repo.rglob("*")) if path.is_file() and (path.suffix in {".html", ".md"} or path.name == "security.json") and path.name != "CHANGELOG.md"
             and not SKIP_DIRS.intersection(path.relative_to(repo).parts)]
    old = [path.relative_to(repo).as_posix() for path in files if OLD_DATA in path.read_text(encoding="utf-8", errors="replace")]
    if not old:
        return []
    shown = ", ".join(old[:3]) + (f" and {len(old) - 3} more" if len(old) > 3 else "")
    return [f"{len(old)} file(s) still name https://{OLD_DATA} ({shown}); list {DATA_ADDRESS} instead"]


GITHUB_API = "api.github.com"


def github_api_problems(repo: Path) -> list[str]:
    """Pages, security.json, docs and browser tests that still name the GitHub API. Updates read the data address
    (updates/<repo>.json, saved daily by marin-data), so no visitor's browser calls GitHub. Plans and changelogs are history."""
    files = [path for path in sorted(repo.rglob("*")) if path.is_file()
             and not SKIP_DIRS.difference({"tests"}).union({"plans"}).intersection(path.relative_to(repo).parts)
             and ((path.suffix in {".html", ".md"} and path.name != "CHANGELOG.md") or path.name == "security.json"
                  or (path.parent.name == "tests" and path.name.startswith("browser_") and path.suffix == ".py"))]
    old = [path.relative_to(repo).as_posix() for path in files if GITHUB_API in path.read_text(encoding="utf-8", errors="replace")]
    if not old:
        return []
    shown = ", ".join(old[:3]) + (f" and {len(old) - 3} more" if len(old) > 3 else "")
    return [f"{len(old)} file(s) still name https://{GITHUB_API} ({shown}); Updates read updates/<repo>.json at {DATA_ADDRESS}, so take it out of the content policy and mock that file in tests"]


SHELL_VERSION_NOTICE = re.compile(r"App Shell \d+\.\d+(?:\.\d+)?")


def notices_problems(repo: Path) -> list[str]:
    """A THIRD_PARTY_NOTICES.md that names a shell version goes stale at the next install. It points to vendor/marinos/manifest.json instead."""
    notices = repo / "THIRD_PARTY_NOTICES.md"
    found = SHELL_VERSION_NOTICE.search(notices.read_text(encoding="utf-8", errors="replace")) if notices.is_file() else None
    return [f"THIRD_PARTY_NOTICES.md names \"{found.group(0)}\"; say the version is in vendor/marinos/manifest.json, as the app template does"] if found else []


def dependency_problems(repo: Path, approved: Path) -> list[str]:
    """Outside code that is not on the approved list, and a repo that does not run the shared checks."""
    result = subprocess.run([sys.executable, str(ROOT / "scripts/audit-dependencies.py"), str(repo), "--list", str(approved)], capture_output=True, text=True)
    if result.returncode:
        return [f"the dependency audit did not run: {(result.stderr or result.stdout).strip()}"]
    found = [line.strip() for line in result.stdout.splitlines() if not line.startswith(("Dependencies:", "Note:"))]
    if repo.name in OWN_DEPENDENCY_CHECK:
        return found
    workflow = repo / ".github/workflows/shared-checks.yml"
    text = workflow.read_text(encoding="utf-8", errors="replace") if workflow.is_file() else ""
    for name in ("dependencies.yml", "accessibility.yml") if (repo / "index.html").is_file() else ("dependencies.yml",):
        if f"marin-app-shell/.github/workflows/{name}@main" not in text:
            found.append(f".github/workflows/shared-checks.yml does not run the shared {name} (see the app template)")
    check = repo / "scripts/check.sh"
    if check.is_file() and "audit-dependencies.py" not in check.read_text(encoding="utf-8", errors="replace"):
        found.append("scripts/check.sh does not run marin-app-shell/scripts/audit-dependencies.py")
    return found


def sweep(apps_dir: Path, approved: Path | None = None, dependencies_only: bool = False, skip: frozenset[str] = frozenset()) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    if approved:
        for repo in sorted(p for p in apps_dir.glob("*") if (p / "marin.yml").is_file() or (p / ".git").exists()):
            if repo.name.startswith("marin-") and repo.name not in skip and (problems := dependency_problems(repo, approved)):
                found[repo.name] = problems
    if dependencies_only:
        return found
    for marin_yml in sorted(apps_dir.glob("*/marin.yml")):
        repo = marin_yml.parent
        if repo.resolve() == ROOT.resolve() or repo.name in skip:
            continue
        problems: list[str] = []
        check = repo / "scripts/check.sh"
        check_text = check.read_text(encoding="utf-8", errors="replace") if check.is_file() else ""
        for audit in AUDITS:
            result = subprocess.run([sys.executable, str(ROOT / "scripts" / audit), str(repo)], capture_output=True, text=True)
            # A reading-level note from audit-descriptions.py is not a problem.
            problems += [line for line in result.stdout.splitlines() if not line.endswith("problem(s).") and not line.startswith("Reading level:")]
            if check_text and audit not in check_text:
                problems.append(f"scripts/check.sh does not run vendor/marinos/{audit}")
        if has_updates(repo):
            problems += pr_text_problems(repo)
        # Marin UI is the source of the steps script (shared/app-shell.js), so it is not checked as an app that uses it.
        if not (repo / "BRAND_VERSION").is_file():
            result = subprocess.run([sys.executable, str(ROOT / "scripts" / "audit-steps.py"), str(repo)], capture_output=True, text=True)
            problems += [line for line in result.stdout.splitlines() if not line.endswith("problem(s).")]
        if check_text and "audit-steps.py" not in check_text and uses_steps(repo):
            problems.append("scripts/check.sh does not run vendor/marinos/audit-steps.py (the pages use the steps layout)")
        if not (repo / "BRAND_VERSION").is_file() and uses_slides(repo):
            result = subprocess.run([sys.executable, str(ROOT / "scripts" / "audit-slides.py"), str(repo)], capture_output=True, text=True)
            problems += [line for line in result.stdout.splitlines() if not line.endswith("problem(s).")]
            if check_text and "audit-slides.py" not in check_text:
                problems.append("scripts/check.sh does not run vendor/marinos/audit-slides.py (the pages have a slide show)")
        # Cards an app writes by itself. Marin UI owns their CSS.
        if not (repo / "BRAND_VERSION").is_file():
            result = subprocess.run([sys.executable, str(ROOT / "scripts" / "audit-cards.py"), str(repo)], capture_output=True, text=True)
            problems += [line for line in result.stdout.splitlines() if not line.endswith("problem(s).")]
            if check_text and "audit-cards.py" not in check_text:
                problems.append("scripts/check.sh does not run vendor/marinos/audit-cards.py")
        # Search code an app carries, and a check.sh that does not run the audit once the app uses <marin-search>. Marin UI owns its CSS.
        if not (repo / "BRAND_VERSION").is_file():
            result = subprocess.run([sys.executable, str(ROOT / "scripts" / "audit-search.py"), str(repo)], capture_output=True, text=True)
            problems += [line for line in result.stdout.splitlines() if not line.endswith("problem(s).")]
        if check_text and "audit-search.py" not in check_text and (repo / "search-sources.json").is_file():
            problems.append("scripts/check.sh does not run vendor/marinos/audit-search.py (the app has a search)")
        # A line above a list of results the app writes by itself. Marin UI keeps its own copy of the shell for its tests.
        if not (repo / "BRAND_VERSION").is_file():
            result = subprocess.run([sys.executable, str(ROOT / "scripts" / "audit-results.py"), str(repo)], capture_output=True, text=True)
            problems += [line for line in result.stdout.splitlines() if not line.endswith("problem(s).")]
        if check_text and "audit-results.py" not in check_text and has_results(repo):
            problems.append("scripts/check.sh does not run vendor/marinos/audit-results.py (the app has a list of results)")
        # Install, offline and updates: the files install.py writes from marin.yml pwa:, and a check.sh that checks them.
        result = subprocess.run([sys.executable, str(ROOT / "scripts" / "audit-pwa.py"), str(repo)], capture_output=True, text=True)
        problems += [line for line in result.stdout.splitlines() if not line.endswith("problem(s).")]
        if check_text and "audit-pwa.py" not in check_text and re.search(r"^pwa:", marin_yml.read_text(encoding="utf-8", errors="replace"), re.M):
            problems.append("scripts/check.sh does not run vendor/marinos/audit-pwa.py (marin.yml has pwa:)")
        # Words in word lists: once a repo has started (text.json or text-baseline.json), its audit and build must pass.
        if not dependencies_only and ((repo / "text.json").is_file() or (repo / "text-baseline.json").is_file()):
            for script, flag in (("audit-text.py", "--fail"), ("build-text.py", "--check")):
                result = subprocess.run([sys.executable, str(ROOT / "scripts" / script), str(repo), flag], capture_output=True, text=True)
                problems += [line for line in result.stdout.splitlines() if result.returncode and not line.startswith(("Text:", "NOTE:"))]
                if check_text and script not in check_text:
                    problems.append(f"scripts/check.sh does not run vendor/marinos/{script} (the repo has a word list or a text baseline)")
        if (repo / "home.json").is_file():
            result = subprocess.run([sys.executable, str(ROOT / "scripts" / "build-home.py"), str(repo), "--check"], capture_output=True, text=True)
            problems += [line for line in result.stdout.splitlines() if result.returncode]
            if check_text and "build-home.py" not in check_text:
                problems.append("scripts/check.sh does not run vendor/marinos/build-home.py . --check")
        problems += lede_links(repo)
        problems += workflow_problems(repo)
        problems += data_address_problems(repo)
        problems += github_api_problems(repo)
        problems += notices_problems(repo)
        if problems:
            found[repo.name] = found.get(repo.name, []) + problems
    return found


def text_counts(apps_dir: Path, skip: frozenset) -> dict[str, int]:
    """How many words each repo still types into its pages and scripts, most first."""
    counts = {}
    for repo in sorted(p for p in apps_dir.iterdir() if (p / "marin.yml").is_file() and p.name not in skip):
        result = subprocess.run([sys.executable, str(ROOT / "scripts" / "audit-text.py"), str(repo), "--count"], capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip().isdigit():
            counts[repo.name] = int(result.stdout.strip())
    return dict(sorted(counts.items(), key=lambda item: -item[1]))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--apps-dir", type=Path, default=ROOT.parent, help="folder that holds the repo checkouts (default: next to this repo)")
    parser.add_argument("--fail", action="store_true", help="exit 1 when anything is listed")
    parser.add_argument("--dependencies-only", action="store_true", help="check outside code and the shared checks only")
    parser.add_argument("--skip", action="append", default=[], metavar="REPO", help="leave this repo out (repeatable)")
    args = parser.parse_args()
    found = sweep(args.apps_dir, APPROVED_LIST, args.dependencies_only, frozenset(args.skip))
    for name, problems in found.items():
        print(f"{name}: {len(problems)}")
        for problem in problems[:40]:
            print(f"  {problem}")
        if len(problems) > 40:
            print(f"  ... and {len(problems) - 40} more")
    if not args.dependencies_only:
        counts = text_counts(args.apps_dir, frozenset(args.skip))
        print("Typed text left (audit-text.py): " + ", ".join(f"{name} {count}" for name, count in counts.items()))
    print(f"Sweep: {sum(len(p) for p in found.values())} problem(s) in {len(found)} repo(s).")
    return 1 if found and args.fail else 0


if __name__ == "__main__":
    sys.exit(main())
