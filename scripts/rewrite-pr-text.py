#!/usr/bin/env python3
"""Rewrite the titles and bodies of an app's old merged pull requests, after a person approves each one.

The Updates page shows an app's last 100 merged pull requests. Ones written before the release notes standard
(marin-digital-standards/content-design/release-notes.md) can have unplain titles, no points, or the unfilled
template. This script fixes them in two steps, with GitHub's own `gh` command:

    python3 scripts/rewrite-pr-text.py list marin-os     # write plans/pr-rewrites/marin-os.md to fill in and review
    python3 scripts/rewrite-pr-text.py apply marin-os    # after approval: send the filled-in text to GitHub

`list` makes one request. It writes every merged pull request whose text `audit-pr-text.py` lists problems for, with
its current title and body, and empty "New title:" and "New updates:" fields. A pull request left with an empty
"New title:" is skipped.

`apply` checks each new title and its points with `audit-pr-text.py` first and stops without sending anything if
one fails. Then it edits one pull request at a time, 1 second apart, and stops at the first refusal or rate limit.
Delete the review file once it is applied.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REVIEW_DIR = ROOT / "plans/pr-rewrites"
SPEC = importlib.util.spec_from_file_location("audit_pr_text", ROOT / "scripts/audit-pr-text.py")
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)

LIMIT = 100
PAUSE = 1.0
STOP_WORDS = re.compile(r"rate limit|HTTP 403|HTTP 429|secondary rate", re.I)


def full_name(repo: str) -> str:
    return repo if "/" in repo else f"marincountygov/{repo}"


def review_file(repo: str) -> Path:
    return REVIEW_DIR / f"{repo.split('/')[-1]}.md"


def quote(text: str) -> str:
    lines = (text or "").strip().splitlines() or ["(empty)"]
    return "\n".join(f"> {line}".rstrip() for line in lines)


def list_command(repo: str) -> int:
    result = subprocess.run(
        ["gh", "pr", "list", "-R", full_name(repo), "--state", "merged", "--limit", str(LIMIT), "--json", "number,title,body,url,mergedAt"],
        capture_output=True, text=True,
    )
    if result.returncode:
        print(result.stderr.strip(), file=sys.stderr)
        return 1
    pulls = sorted(json.loads(result.stdout), key=lambda pull: pull["mergedAt"], reverse=True)
    sections = []
    for pull in pulls:
        found = audit.problems(pull["title"], pull["body"] or "")
        if not found:
            continue
        sections.append(
            f"## #{pull['number']}\n\n{pull['url']}\n\nCurrent title: {pull['title']}\n\nCurrent body:\n\n{quote(pull['body'])}\n\n"
            + "Problems:\n\n" + "".join(f"- {problem}\n" for problem in found)
            + "\nNew title: \n\nNew updates:\n\n- \n"
        )
    REVIEW_DIR.mkdir(parents=True, exist_ok=True)
    path = review_file(repo)
    header = (f"# Pull request rewrites: {repo.split('/')[-1]}\n\n"
              f"{len(sections)} of the last {len(pulls)} merged pull requests miss the release notes standard. "
              "Fill in each New title and New updates, then approve. Leave New title empty to skip one.\n\n")
    path.write_text(header + "\n".join(sections), encoding="utf-8")
    print(f"Wrote {path.relative_to(ROOT)}: {len(sections)} of {len(pulls)} pull requests to rewrite.")
    return 0


def parse_review(text: str) -> list[tuple[int, str, list[str]]]:
    """Each pull request's number, new title and new points; ones with an empty new title are left out."""
    found = []
    for chunk in re.split(r"(?m)^## #", text)[1:]:
        number = int(chunk.split("\n", 1)[0].strip())
        title_match = re.search(r"(?m)^New title:[ \t]*(.*)$", chunk)
        title = title_match.group(1).strip() if title_match else ""
        if not title:
            continue
        after = chunk.split("New updates:", 1)[1] if "New updates:" in chunk else ""
        points = [line[2:].strip() for line in after.splitlines() if line.startswith("- ") and line[2:].strip()]
        found.append((number, title, points))
    return found


def body_for(points: list[str]) -> str:
    return "## Updates\n\n" + "".join(f"- {point}\n" for point in points)


def apply_command(repo: str) -> int:
    path = review_file(repo)
    if not path.is_file():
        print(f"No review file at {path.relative_to(ROOT)}; run list first.", file=sys.stderr)
        return 1
    rewrites = parse_review(path.read_text(encoding="utf-8"))
    failing = [(number, audit.problems(title, body_for(points))) for number, title, points in rewrites]
    failing = [(number, found) for number, found in failing if found]
    if failing:
        for number, found in failing:
            print(f"#{number}:")
            for problem in found:
                print(f"- {problem}")
        print("Nothing sent. Fix the text above in the review file first.")
        return 1
    for done, (number, title, points) in enumerate(rewrites):
        if done:
            time.sleep(PAUSE)
        result = subprocess.run(
            ["gh", "pr", "edit", str(number), "-R", full_name(repo), "--title", title, "--body-file", "-"],
            input=body_for(points), capture_output=True, text=True,
        )
        if result.returncode:
            reason = result.stderr.strip()
            print(f"Stopped at #{number} after {done} edit(s): {reason}", file=sys.stderr)
            if STOP_WORDS.search(reason):
                print("GitHub is limiting requests. Wait before trying again.", file=sys.stderr)
            return 1
        print(f"#{number}: {title}")
    print(f"Updated {len(rewrites)} pull request(s). Delete {path.relative_to(ROOT)} once checked.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("command", choices=("list", "apply"))
    parser.add_argument("repo", help="app repository name, or owner/repo")
    args = parser.parse_args()
    return list_command(args.repo) if args.command == "list" else apply_command(args.repo)


if __name__ == "__main__":
    sys.exit(main())
