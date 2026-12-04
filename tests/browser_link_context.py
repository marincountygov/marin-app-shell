#!/usr/bin/env python3
"""Browser test of link context in the built shell (dist/marinos.js and dist/marinos.css): icons and words on the page,
on links an app adds later and on a link whose words an app rewrites; outside links in the same tab; header, footer and
buttons left alone; light and dark.

The page is served from a fake https origin through Playwright routes. Needs Playwright for Python and Chromium.
Run: python3 tests/browser_link_context.py
"""
from __future__ import annotations

import mimetypes
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://example.test"
PAGE = f"{ORIGIN}/app/"
AXE = os.environ.get("AXE_CORE")
HTML = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Links fixture | Marin County</title>
<link rel="stylesheet" href="/vendor/marinos/marinos.css"><script src="/vendor/marinos/marinos.js" defer></script></head>
<body data-app-id="fixture">
<main id="main" class="container app-main">
  <h1>Links fixture</h1>
  <p>Call <a id="phone" href="tel:+14154736528">415-473-6528</a> or <a id="email" href="mailto:help@example.org">email us</a>.</p>
  <p><a id="pdf" href="/files/budget.pdf" data-link-size="4404019">Adopted budget</a></p>
  <p><a id="external" href="https://www.ca.gov/" target="_blank" rel="noreferrer">California state government</a></p>
  <p><a id="map" href="https://maps.apple.com/?q=San+Rafael" target="_blank">San Rafael</a></p>
  <p><a id="county" href="https://www.marincounty.gov/">Marin County website</a></p>
  <p><a id="button" class="action-button" role="button" href="https://www.ca.gov/" aria-label="Open">Open</a></p>
  <div id="later"></div>
</main>
<footer><a id="footer-link" href="https://www.ca.gov/">State</a></footer>
</body></html>"""


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def serve(route):
    path = route.request.url[len(ORIGIN):].split("?")[0]
    if path == "/app/":
        route.fulfill(status=200, content_type="text/html", body=HTML)
        return
    if path == "/app/marin.yml":
        route.fulfill(status=200, content_type="text/yaml", body="project:\n  status: alpha\n")
        return
    mapping = {"/vendor/marinos/marinos.css": ROOT / "dist/marinos.css", "/vendor/marinos/marinos.js": ROOT / "dist/marinos.js"}
    target = mapping.get(path)
    if target is None and path.startswith("/vendor/fonts/"):
        target = ROOT / "fonts" / path[len("/vendor/fonts/"):]
    if target is not None and target.is_file():
        route.fulfill(status=200, content_type=mimetypes.guess_type(str(target))[0] or "application/octet-stream", body=target.read_bytes())
    else:
        route.fulfill(status=404, body="")


NAME = """a => a.getAttribute('aria-label') ?? [...a.childNodes].map(function text(n) { return n.nodeType === 3 ? n.textContent :
    n.nodeName === 'svg' ? '' : [...n.childNodes].map(text).join(''); }).join('').trim()"""


def name(page, selector):
    return page.locator(selector).evaluate(NAME)


def icons(page, selector):
    return page.locator(selector).evaluate("a => [...a.querySelectorAll('svg[data-link-icon]')].map(s => s.dataset.linkIcon)")


def run(page):
    page.goto(PAGE)
    page.wait_for_function("window.MarinAppShell && document.querySelector('#phone svg[data-link-icon]')")
    require(name(page, "#phone") == "415-473-6528 (phone)", f"Phone: {name(page, '#phone')!r}")
    require(name(page, "#email") == "email us (email)", f"Email: {name(page, '#email')!r}")
    require(name(page, "#pdf") == "Adopted budget (PDF, 4.2 MB)", f"PDF: {name(page, '#pdf')!r}")
    require(name(page, "#external") == "California state government (external site)", f"External: {name(page, '#external')!r}")
    require(name(page, "#map") == "San Rafael (map, external site, opens in a new tab)", f"Map: {name(page, '#map')!r}")
    require(icons(page, "#phone") == ["start"] and icons(page, "#pdf") == ["start"] and icons(page, "#external") == ["end"], "Icon places")
    require(icons(page, "#county") == [] and icons(page, "#button") == [] and icons(page, "#footer-link") == [], "marincounty.gov, buttons and the footer are left alone")
    require(page.get_attribute("#external", "target") is None, "An outside link opens in the same tab")
    require(set(page.get_attribute("#external", "rel").split()) == {"noreferrer", "external"}, "rel=external is added to what was there")
    require(page.get_attribute("#map", "target") == "_blank", "A map keeps its new tab")
    require(page.evaluate("[...document.querySelectorAll('svg[data-link-icon]')].every(s => s.getAttribute('aria-hidden') === 'true' && s.classList.contains('link-context-icon') && getComputedStyle(s).width === getComputedStyle(s).fontSize)"), "Icons are hidden, 1em and styled")
    require(page.evaluate("[...document.querySelectorAll('svg[data-link-icon]')].every(s => getComputedStyle(s).stroke === getComputedStyle(s.closest('a')).color)"), "Icons follow the link color")

    # Links an app adds later get context through the shell's watcher, with no app code.
    page.evaluate("document.getElementById('later').innerHTML = '<a id=\"late\" href=\"/data/places.csv\">Places</a>'")
    page.wait_for_function("document.querySelector('#late svg[data-link-icon]')")
    require(name(page, "#late") == "Places (CSV)", f"Later link: {name(page, '#late')!r}")

    # An app that rewrites a link's words gets the icon and words back.
    page.evaluate("document.getElementById('phone').textContent = '415-473-6529'")
    page.wait_for_function("document.querySelector('#phone svg[data-link-icon]')")
    require(name(page, "#phone") == "415-473-6529 (phone)", f"Rewritten phone: {name(page, '#phone')!r}")
    require(page.locator("#phone svg[data-link-icon]").count() == 1, "Only one icon after a rewrite")

    if AXE:
        page.add_script_tag(path=AXE)
        result = page.evaluate("axe.run(document.querySelector('main'), { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] })")
        found = [(v["id"], [n["target"] for n in v["nodes"]]) for v in result["violations"]]
        require(not found, f"axe-core: {found}")


def main():
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for scheme in ("light", "dark"):
            context = browser.new_context(color_scheme=scheme, viewport={"width": 1100, "height": 800})
            context.route(f"{ORIGIN}/**", serve)
            page = context.new_page()
            page.on("pageerror", lambda e: problems.append(str(e)))
            run(page)
            context.close()
        browser.close()
    require(not problems, f"Page errors: {problems}")
    if not AXE:
        print("SKIP: axe-core scan (set AXE_CORE to axe.min.js).")
    print("Shell link context browser test (light and dark): PASS")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
