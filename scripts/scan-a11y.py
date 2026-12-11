#!/usr/bin/env python3
"""Run axe-core on a repo's own pages in a real browser, in light and dark.

    python3 scripts/scan-a11y.py ../marin-magic           # report
    python3 scripts/scan-a11y.py ../marin-magic --fail    # exit 1 when anything is found

It opens the home page and then the other pages, the shallowest first: at most --pages of them, and no more than
two from one folder, so a thousand record pages made from one template count as two. Every request to another site is blocked, so a
page that needs outside data is scanned in the state it shows without it. An automated scan finds some problems, never
all of them: it does not replace a keyboard, screen reader or zoom test.

axe-core is stored once, in tests/vendor/axe-core/ of this repo. Needs Playwright for Python.
"""
from __future__ import annotations

import argparse
import functools
import http.server
from pathlib import Path
import subprocess
import sys
import threading

ROOT = Path(__file__).resolve().parents[1]
AXE = ROOT / "tests/vendor/axe-core/axe.min.js"
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]
SKIP_DIRS = {"vendor", "node_modules", "tests", "plans", "docs", "examples", "templates", "archive", "build", "dist", ".git"}


def is_page(path: Path) -> bool:
    """A whole page, and not one that only sends people to a new address."""
    start = path.read_text(encoding="utf-8", errors="replace")[:4000].lower()
    return "<html" in start and 'http-equiv="refresh"' not in start


def pages(root: Path, limit: int) -> list[str]:
    listed = subprocess.run(["git", "-C", str(root), "ls-files", "-coz", "--exclude-standard", "*.html"], capture_output=True)
    names = [n.decode() for n in listed.stdout.split(b"\0") if n] if listed.returncode == 0 else [p.relative_to(root).as_posix() for p in root.rglob("*.html")]
    names = [n for n in names if not SKIP_DIRS & set(n.split("/")[:-1]) and is_page(root / n)]
    chosen, seen = [], {}
    for name in sorted(names, key=lambda n: (n != "index.html", n.count("/"), n)):
        parts = name.split("/")
        # places/novato/index.html and places/tiburon/index.html are one kind of page, and so are a/b.html and a/c.html.
        group = "/".join(parts[:-2] + ["*", parts[-1]]) if parts[-1] == "index.html" and len(parts) > 2 else "/".join(parts[:-1] + ["*"])
        seen[group] = seen.get(group, 0) + 1
        if len(parts) == 1 or (parts[-1] == "index.html" and len(parts) == 2) or seen[group] <= 2:
            chosen.append(name)
    return chosen[:limit]


def scan(root: Path, limit: int) -> tuple[list[str], int]:
    from playwright.sync_api import sync_playwright

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *_):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(root)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/"
    found, names = [], pages(root, limit)
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            for scheme in ("light", "dark"):
                # The page's own content policy blocks an added script, so the test context sets it aside.
                context = browser.new_context(color_scheme=scheme, reduced_motion="reduce", bypass_csp=True)
                context.route("**/*", lambda route: route.continue_() if route.request.url.startswith((base, "data:", "blob:")) else route.abort())
                for name in names:
                    page = context.new_page()
                    page.goto(base + name, wait_until="load")
                    page.wait_for_timeout(700)
                    page.add_script_tag(path=str(AXE))
                    result = page.evaluate("tags => axe.run(document, { runOnly: { type: 'tag', values: tags } })", TAGS)
                    for rule in result["violations"]:
                        places = ", ".join(" ".join(map(str, node["target"])) for node in rule["nodes"][:3])
                        more = f" and {len(rule['nodes']) - 3} more" if len(rule["nodes"]) > 3 else ""
                        found.append(f"{name} ({scheme}): {rule['help']} [{rule['id']}]: {places}{more}")
                    page.close()
                context.close()
            browser.close()
    finally:
        server.shutdown()
    return found, len(names)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repo", nargs="?", default=".", help="the repo's folder")
    parser.add_argument("--pages", type=int, default=12, help="the most pages to open")
    parser.add_argument("--fail", action="store_true", help="exit 1 when anything is found")
    args = parser.parse_args()
    root = Path(args.repo).resolve()
    if not AXE.is_file():
        print(f"ERROR: {AXE} is missing", file=sys.stderr)
        return 2
    found, count = scan(root, args.pages)
    if not count:
        print(f"ERROR: {root.name} has no pages to scan", file=sys.stderr)
        return 2
    for line in found:
        print(f"  {line}")
    print(f"Accessibility scan: {root.name}: {count} page(s) in light and dark, {len(found)} problem(s).")
    return 1 if found and args.fail else 0


if __name__ == "__main__":
    sys.exit(main())
