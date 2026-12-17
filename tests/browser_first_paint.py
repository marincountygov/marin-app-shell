#!/usr/bin/env python3
"""Browser test of what the shell shows before and after its script runs (dist/marinos.js and dist/marinos.css):
nothing under the header is shown until the header exists, so nothing moves; it shows anyway if the script never runs;
a hidden home page search keeps its place; and the status line the shell adds is not seen.

Needs Playwright for Python and Chromium. Run: python3 tests/browser_first_paint.py
"""
from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://example.test"
BODY = """<marin-os-banner></marin-os-banner>
<marin-app-header app-name="Fixture"></marin-app-header>
<main id="main" class="container app-main"><marin-search></marin-search><p id="after">Content.</p><article class="content"><h2 class="visually-hidden">Hidden heading</h2><h2>Seen heading</h2></article><div id="block" data-loading>Loading…</div><div id="layout" class="search-layout"><div class="search-side" data-filter-column="filters.json"></div><div class="search-results"><div id="tabs">Tabs</div></div></div></main><footer id="foot">Footer</footer>"""
PAGE = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>First paint fixture</title>
<link rel="stylesheet" href="/marinos.css"><script src="/marinos.js" defer></script></head><body>{BODY}</body></html>"""


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def visibility(page, selector):
    return page.eval_on_selector(selector, "e => getComputedStyle(e).visibility")


def serve(script: bool):
    def route(request):
        path = request.request.url[len(ORIGIN):].split("?")[0]
        if path == "/":
            request.fulfill(status=200, content_type="text/html", body=PAGE)
        elif path == "/marinos.css":
            request.fulfill(status=200, content_type="text/css", body=(ROOT / "dist/marinos.css").read_bytes())
        elif path == "/marinos.js" and script:
            request.fulfill(status=200, content_type="text/javascript", body=(ROOT / "dist/marinos.js").read_bytes())
        else:
            request.fulfill(status=404, body="")
    return route


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        page.route(f"{ORIGIN}/**", serve(script=True))
        page.goto(f"{ORIGIN}/")
        require(visibility(page, "main") == "visible", "The page shows once the header exists")
        require(page.eval_on_selector("#app-status-message", "e => e.getBoundingClientRect().height") <= 1, "The inserted status line takes no room")
        # A search keeps its place before the shell draws it, so what is under it does not move.
        drawn = page.eval_on_selector("#after", "e => e.offsetTop - document.querySelector('marin-search').offsetTop")
        page.eval_on_selector("marin-search", "e => { e.replaceChildren(); delete e.dataset.rendered; }")
        before = page.eval_on_selector("#after", "e => e.offsetTop - document.querySelector('marin-search').offsetTop")
        require(abs(drawn - before) <= 1, f"A search keeps its place until it is drawn: {before} then {drawn}")
        # On a phone the space under the search is smaller; the kept place still matches.
        phone = browser.new_page(viewport={"width": 390, "height": 800})
        phone.route(f"{ORIGIN}/**", serve(script=True))
        phone.goto(f"{ORIGIN}/")
        phone.wait_for_selector("marin-search[data-rendered]")
        drawn = phone.eval_on_selector("#after", "e => e.offsetTop - document.querySelector('marin-search').offsetTop")
        phone.eval_on_selector("marin-search", "e => { e.replaceChildren(); delete e.dataset.rendered; }")
        before = phone.eval_on_selector("#after", "e => e.offsetTop - document.querySelector('marin-search').offsetTop")
        require(abs(drawn - before) <= 1, f"A search keeps its place on a phone until it is drawn: {before} then {drawn}")
        phone.close()
        # The Filters button's column is reserved on a phone before the shell has drawn the button, so the first row does not narrow.
        page.set_viewport_size({"width": 390, "height": 800})
        columns = page.eval_on_selector("#layout", "e => getComputedStyle(e).gridTemplateColumns.split(' ')[0]")
        require(columns == "44px", f"The Filters button's column is reserved: {columns}")
        page.set_viewport_size({"width": 1280, "height": 900})
        tall = page.viewport_size["height"]
        require(page.eval_on_selector("#foot", "e => e.getBoundingClientRect().top") >= tall, "The footer starts below the first screen")
        require(page.eval_on_selector("#block", "e => e.getBoundingClientRect().height") >= tall, "A loading block holds a screen")
        page.eval_on_selector("#block", "e => e.removeAttribute('data-loading')")
        require(page.eval_on_selector("#block", "e => e.getBoundingClientRect().height") < tall, "A filled block takes its own height")
        require(page.locator("h2.visually-hidden .heading-anchor").count() == 0, "A hidden heading gets no link")
        require(page.locator("h2 .heading-anchor").count() == 1, "A seen heading still gets its link")

        page = browser.new_page()
        page.route(f"{ORIGIN}/**", serve(script=False))
        page.goto(f"{ORIGIN}/")
        require(visibility(page, "#after") == "hidden", "Nothing under the header shows before the script runs")
        page.wait_for_timeout(3500)
        require(visibility(page, "#after") == "visible", "The page shows anyway when the script never runs")

        context = browser.new_context(java_script_enabled=False)
        page = context.new_page()
        page.route(f"{ORIGIN}/**", serve(script=False))
        page.goto(f"{ORIGIN}/")
        require(visibility(page, "#after") == "visible", "Without scripting nothing is hidden")
        browser.close()
    print("First paint: all checks passed.")


if __name__ == "__main__":
    main()
