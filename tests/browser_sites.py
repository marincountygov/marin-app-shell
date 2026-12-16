#!/usr/bin/env python3
"""Browser test: every MarinOS address in the built shell comes from the catalog.

Before the live catalog loads, the MarinOS menu lists the catalog's listed apps from the copy built into the shell, and the
footer links to MarinOS at the catalog's address. When the live catalog says a site moved, the links the page drew follow it,
and a link to a moved site's domain still counts as our own. Serves the page from a fake https origin through Playwright
routes. Needs Playwright for Python and Chromium.  Run: python3 tests/browser_sites.py
"""
from __future__ import annotations

import json
import mimetypes
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
AXE = str(ROOT / "tests/vendor/axe-core/axe.min.js")
ORIGIN = "https://app.example.test"
PAGE = f"{ORIGIN}/marin-fixture/"
SITES = json.loads((ROOT / "src/sites.json").read_text())
CATALOG_URL = next(s["url"] for s in SITES if s["id"] == "marin-os") + "catalog.json"
MOVED = "https://os.example.test/"
HTML = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Sites fixture | Marin County</title>
<link rel="stylesheet" href="/vendor/marinos/marinos.css"><script src="/vendor/marinos/marinos.js" defer></script></head>
<body data-app-id="marin-fixture"><marin-os-banner></marin-os-banner>
<main id="main" class="container app-main"><p id="text">Read <a id="moved" href="https://os.example.test/page">the moved page</a>
and <a id="outside" href="https://www.ca.gov/">the state's site</a>.
<a id="site" href="../../marin-mentions/monitors/x.html" data-marin-site="marin-mentions">Mentions</a>
<a id="status" href="../marin-os/#status" data-marin-site="marin-os">Status</a></p></main>
<marin-app-footer app-name="Fixture"></marin-app-footer></body></html>"""


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def files(route):
    path = route.request.url[len(ORIGIN):].split("?")[0]
    if path == "/marin-fixture/":
        return route.fulfill(status=200, content_type="text/html", body=HTML)
    if path == "/marin-fixture/marin.yml":
        return route.fulfill(status=200, content_type="text/yaml", body="project:\n  status: alpha\n")
    mapping = {"/vendor/marinos/marinos.css": ROOT / "dist/marinos.css", "/vendor/marinos/marinos.js": ROOT / "dist/marinos.js"}
    target = mapping.get(path)
    if target is None and path.startswith("/vendor/fonts/"):
        target = ROOT / "fonts" / path[len("/vendor/fonts/"):]
    if target is not None and target.is_file():
        return route.fulfill(status=200, content_type=mimetypes.guess_type(str(target))[0] or "application/octet-stream", body=target.read_bytes())
    return route.fulfill(status=404, body="")


def footer_marinos(page):
    return page.evaluate("document.querySelector('.app-footer__platform a')?.href")


def axe(page, label):
    """The open menu and the footer, with the WCAG 2.2 AA tags."""
    page.add_script_tag(path=AXE)
    result = page.evaluate("axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] })")
    found = [(v["id"], [n["target"] for n in v["nodes"]]) for v in result["violations"]]
    require(not found, f"axe-core, {label}: {found}")


def run(browser):
    # The live catalog does not load: the built-in copy, with the menu open, in light and dark.
    for scheme in ("light", "dark"):
        context = browser.new_context(color_scheme=scheme, viewport={"width": 320, "height": 800})
        context.route(f"{ORIGIN}/**", files)
        context.route(CATALOG_URL, lambda route: route.abort())
        page = context.new_page()
        page.goto(PAGE)
        page.wait_for_selector(".marinos-menu__toggle")
        page.click(".marinos-menu__toggle")
        require(page.is_visible("#marinos-menu-panel"), "The menu opens")
        axe(page, f"built-in menu open, {scheme}, 320 px")
        context.close()

    context = browser.new_context()
    context.route(f"{ORIGIN}/**", files)
    context.route(CATALOG_URL, lambda route: route.abort())
    page = context.new_page()
    page.goto(PAGE)
    page.wait_for_selector(".app-footer__platform a")
    page.wait_for_timeout(300)
    names = page.evaluate("[...document.querySelectorAll('#marinos-menu-panel a:not(.marinos-menu__all)')].map((a) => a.textContent)")
    listed = [s["name"] for s in SITES if not s.get("unlisted")]
    require(names == listed, f"The menu lists the catalog's listed apps from the built-in copy: {names}")
    require("Marin Decision Maker" not in names, "The retired hand-typed list is gone")
    marinos = next(s["url"] for s in SITES if s["id"] == "marin-os")
    require(footer_marinos(page) == marinos, f"The footer links to MarinOS at the catalog's address: {footer_marinos(page)}")
    data = next(s["url"] for s in SITES if s["id"] == "marin-data") + "data/"
    require(page.evaluate("window.marinDataUrl") == data, f"The data address comes from the catalog: {page.evaluate('window.marinDataUrl')}")
    mentions = next(s["url"] for s in SITES if s["id"] == "marin-mentions")
    require(page.evaluate("window.marinSite('marin-mentions')") == mentions, "marinSite reads an address by catalog id")
    require(page.evaluate("window.marinSite('marin-nothing')") == "", "marinSite gives nothing for an id the catalog lacks")
    require(page.evaluate("document.getElementById('site').href") == mentions + "monitors/x.html",
            f"A data-marin-site link takes the catalog address: {page.evaluate('document.getElementById(\"site\").href')}")
    require(page.evaluate("document.getElementById('status').href") == marinos + "#status", "A data-marin-site link keeps its #")
    context.close()

    # The live catalog says MarinOS moved to another domain.
    moved = [dict(s, url=MOVED) if s["id"] == "marin-os" else s for s in SITES]
    context = browser.new_context()
    context.route(f"{ORIGIN}/**", files)
    context.route(CATALOG_URL, lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps(moved),
                                                           headers={"access-control-allow-origin": "*"}))
    # A visitor who opened a MarinOS page before has the catalog saved, so the move is known before links are read.
    context.add_init_script(f"localStorage.setItem('marinos-catalog-cache-v3', JSON.stringify({{entries: {json.dumps(moved)}, fetchedAt: Date.now()}}))")
    page = context.new_page()
    page.goto(PAGE)
    page.wait_for_function(f"document.querySelector('.app-footer__platform a')?.href === '{MOVED}'")
    require(page.evaluate("document.querySelector('.marinos-menu__all').href") == MOVED, "The menu's MarinOS link follows the move")
    require(page.evaluate("window.marinSite('marin-os')") == MOVED, "marinSite follows the live catalog")
    require(page.evaluate("document.getElementById('status').href") == MOVED + "#status", "A data-marin-site link follows the move")
    page.wait_for_function("(document.getElementById('outside').rel || '').includes('external')")
    require("external" not in (page.get_attribute("#moved", "rel") or ""), "A link to a MarinOS site's new domain is our own, not an outside link")
    context.close()


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            run(browser)
        finally:
            browser.close()
    print("MarinOS addresses from the catalog (menu, footer, data address, marinSite, data-marin-site links, a moved site): PASS")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
