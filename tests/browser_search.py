#!/usr/bin/env python3
"""Browser test of <marin-search> in the built shell: the home page box, the results page, and the search in a document set.

Serves fixture pages from a fake https origin through Playwright routes and loads dist/. Needs Playwright for Python and Chromium.
For the axe-core scan point AXE_CORE at axe.min.js; without it the scan is skipped and says so.
Run: python3 tests/browser_search.py
"""
from __future__ import annotations

import json
import mimetypes
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://example.test"
APP = f"{ORIGIN}/docs/"
AXE = os.environ.get("AXE_CORE")
PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>
<link rel="stylesheet" href="/vendor/marinos/marinos.css"><script src="/vendor/marinos/marinos.js" defer></script></head>
<body data-app-id="fixture"><main id="main" class="container app-main">{body}</main></body></html>"""
PAGES = {
    "/docs/": PAGE.format(title="Marin Docs | Marin County", body='<h1 class="visually-hidden">Home</h1><marin-search for="#cards" label="Search Marin Docs"></marin-search><div id="cards" class="directory-grid"><article class="app-card"><h2>Card</h2></article></div>'),
    "/docs/search.html": PAGE.format(title="Search | Marin Docs", body='<h1 class="page-title">Search</h1><marin-search mode="page" label="Search Marin Docs"></marin-search>'),
    "/docs/one.html": PAGE.format(title="Search | One", body='<h1 class="page-title">Search</h1><marin-search mode="page" sources="one.json"></marin-search>'),
    "/docs/all.html": PAGE.format(title="Search | MarinOS", body='<h1 class="page-title">Search</h1><marin-search mode="page" sources="all.json"></marin-search>'),
    "/docs/all-home.html": PAGE.format(title="MarinOS", body='<h1>Home</h1><marin-search sources="all.json"></marin-search>'),
    "/docs/set/": PAGE.format(title="Set", body='<h1>Set</h1><marin-actions></marin-actions><nav aria-label="Set"><marin-search mode="nav" src="search.json" for="#groups" label="Search the set, menu"></marin-search><div id="groups">Groups</div></nav><marin-search mode="set" src="search.json" for="#cards" label="Search the set"></marin-search><div id="cards">Cards</div>'),
    "/docs/rules/r1.html": PAGE.format(title="Rule", body="<h1>Rule</h1><p>About health.</p>"),
}
RULES = [{"n": f"Rule {i}", "p": f"Part {i}", "h": f"r{i}.html", "t": f"Rule {i} covers health and safety at work."} for i in range(1, 16)]
COUNTY = {"base": f"{ORIGIN}/pulse/", "kinds": [{"k": "Organization", "plural": "Organizations"}, {"k": "Program", "plural": "Programs"}], "entries": [
    {"k": "Organization", "n": "Health and Human Services", "a": ["HHS"], "c": "100", "w": "Department", "d": "Promotes health in the county.", "h": "organization/hhs.html"},
    {"k": "Organization", "n": "Health and Human Services", "w": "Service area of County of Marin", "h": "organization/area.html"},
    {"k": "Program", "n": "Public Health", "d": "Program of Health and Human Services", "h": "programs/public-health.html"},
    {"k": "Program", "n": "Bad link", "d": "health", "h": "javascript:alert(1)"}]}
FILES = {
    "/docs/search-sources.json": {"schemaVersion": "1.0.0", "app": "Marin Docs", "lists": [{"src": "search-index.json"}, {"src": "county.json", "app": "Marin Pulse"}]},
    "/docs/search-index.json": {"base": "https://elsewhere.test/", "sets": [{"src": "rules/search.json", "kind": "PMR"}], "entries": [{"k": "PMR", "n": "Rule 1 health", "h": "rules/r1.html"}]},
    "/docs/county.json": COUNTY,
    "/docs/rules/search.json": RULES,
    "/docs/set/search.json": RULES,
    "/docs/one.json": {"schemaVersion": "1.0.0", "app": "Marin Pulse", "lists": [{"src": "county.json"}]},
    "/docs/all.json": {"schemaVersion": "1.0.0", "app": "MarinOS", "lists": [{"src": "own.json"}], "catalog": "catalog.json"},
    "/docs/own.json": {"entries": [{"k": "App", "n": "Marin Census", "d": "Novato and other numbers", "s": "beta", "h": "/census/"}]},
    "/docs/catalog.json": [{"name": "Marin Census", "searchIndex": f"{ORIGIN}/census/list.json"}, {"name": "Hidden", "unlisted": True, "searchIndex": f"{ORIGIN}/hidden.json"}],
    "/census/list.json": {"base": f"{ORIGIN}/census/", "entries": [{"k": "Place", "n": "Novato", "h": "?place=novato"}] + [{"k": "Measure", "n": f"Novato measure {i}", "h": "#data"} for i in range(250)]},
    "/hidden.json": {"entries": [{"k": "X", "n": "Novato hidden", "h": "/x"}]},
}
blocked: set[str] = set()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def serve(route):
    path = route.request.url[len(ORIGIN):].split("?")[0].split("#")[0]
    if path in blocked:
        route.fulfill(status=500, body="")
    elif path in PAGES:
        route.fulfill(status=200, content_type="text/html", body=PAGES[path])
    elif path in FILES:
        route.fulfill(status=200, content_type="application/json", body=json.dumps(FILES[path]))
    else:
        target = {"/vendor/marinos/marinos.css": ROOT / "dist/marinos.css", "/vendor/marinos/marinos.js": ROOT / "dist/marinos.js"}.get(path)
        if target is None and path.startswith("/vendor/fonts/"):
            target = ROOT / "fonts" / path[len("/vendor/fonts/"):]
        if target is not None and target.is_file():
            route.fulfill(status=200, content_type=mimetypes.guess_type(str(target))[0] or "application/octet-stream", body=target.read_bytes())
        else:
            route.fulfill(status=404, body="")


def line(page, words, scope="marin-search"):
    # The line as it reads on screen: <marin-results> keeps the words a screen reader hears beside it out of lineText().
    page.wait_for_function("([s, w]) => { const r = document.querySelector(s + ' marin-results'); return r && !r.hidden && (r.lineText() || r.querySelector('.results-line').innerText.trim()) === w; }", arg=[scope, words], timeout=5000)


def texts(page, selector):
    return page.eval_on_selector_all(selector, "els => els.map(e => e.innerText.trim())")


def links(page, scope="marin-search"):
    return page.eval_on_selector_all(f"{scope} a[data-search-result]", "els => els.map(e => e.getAttribute('href'))")


def axe(page, where):
    if not AXE:
        return
    page.add_script_tag(path=AXE)
    found = page.evaluate("axe.run(document.querySelector('main'), { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] })")["violations"]
    require(not found, f"axe-core ({where}): {[(v['id'], [n['target'] for n in v['nodes']]) for v in found]}")


def home(page):
    page.goto(APP)
    box = page.locator("#marin-search-input")
    box.wait_for()
    require(box.get_attribute("placeholder") is None and page.locator("label[for=marin-search-input]").inner_text() == "Search", "The box is labelled Search, with no placeholder")
    require(page.locator("main marin-actions").count() == 0, "A home page has no action buttons")
    require(page.locator("#cards").is_visible(), "The cards show")
    box.fill("health")
    line(page, "18 results / “health”")
    require(page.locator("#cards").is_hidden() and len(links(page)) == 8, "The best 8 replace the cards")
    require(all(one.startswith(f"{APP}rules/") for one in links(page)), f"This app's own results come first: {links(page)}")
    all_link = page.locator(".app-search__more a")
    require(all_link.inner_text() == "All 18 results" and all_link.get_attribute("href") == f"{APP}search.html?q=health", "A link to every result")
    page.wait_for_function("document.querySelector('marin-search [role=status]').textContent === '18 results, filtered by Search: “health”.'")
    box.press("ArrowDown")
    require(page.evaluate("document.activeElement.matches('a[data-search-result]')"), "Down moves to the first result")
    page.keyboard.press("ArrowUp")
    require(page.evaluate("document.activeElement.id") == "marin-search-input", "Up goes back to the box")
    box.fill("hhs")
    line(page, "1 result / “hhs”")
    require(texts(page, ".app-search__what") == ["Marin Pulse · Department"], f"A result says its app and what it is: {texts(page, '.app-search__what')}")
    box.press("Escape")
    require(box.input_value() == "" and page.locator("#cards").is_visible() and not links(page), "Escape clears the box and brings the cards back")
    box.fill("zzzz")
    line(page, "0 results / “zzzz”")
    require(page.locator("#cards").is_visible(), "With no match the cards stay")
    box.fill("health")
    box.press("Enter")
    page.wait_for_url(f"{APP}search.html?q=health")


    # Another app's results follow this app's; in MarinOS the best match comes first.
    page.goto(APP)
    box.fill("county")
    line(page, "2 results / “county”")
    require(all("/pulse/" in one for one in links(page)), "Another app's results show when this app has none")
    page.goto(f"{APP}all-home.html")
    box.fill("novato")
    line(page, "252 results / “novato”")
    require(links(page)[0] == f"{ORIGIN}/census/?place=novato", f"MarinOS: the best match first: {links(page)[:2]}")


def results(page):
    page.goto(f"{APP}search.html?q=health")
    line(page, "18 results / “health”")
    require(page.title() == "health | Search | Marin Docs", f"The tab title has the search: {page.title()}")
    require(page.locator("main marin-actions").count() == 1 and texts(page, "main marin-actions button") is not None, "One group of action buttons")
    require(page.eval_on_selector_all("main marin-actions [data-marin-action]", "els => els.map(e => e.dataset.marinAction)") == ["share", "bookmark", "print"], "Share, Bookmark and Print")
    require(texts(page, ".app-search__group h2") == ["Marin Docs (15)", "Marin Pulse (3)"], f"Headings are app names, this app's first: {texts(page, '.app-search__group h2')}")
    found = links(page)
    require(found[0] == f"{APP}rules/r1.html" and f"{ORIGIN}/pulse/organization/hhs.html" in found and not any("javascript" in one for one in found), f"Results open where they should: {found}")
    hhs = page.locator("li", has=page.locator("a[href$='hhs.html']"))
    require(hhs.locator("> *").evaluate_all("els => els.map(e => e.className || e.tagName)") == ["A", "app-search__what", "search-snippet"] and "(100)" in hhs.inner_text(), "Name and code, what it is, text")
    require(hhs.locator("mark.search-hit").inner_text() == "health", "The word is marked")
    program = page.locator("li", has=page.locator("a[href$='public-health.html']"))
    require(program.locator(".app-search__what").inner_text() == "Program of Health and Human Services" and program.locator(".search-snippet").count() == 0, "A line that says what it is shows once")
    # Every counted result can be reached.
    more = page.locator(".app-search__group button")
    require(more.count() == 1 and more.inner_text().startswith("Show all 15"), f"The rest are behind a button: {more.all_inner_texts()}")
    axe(page, "results")
    more.click()
    require(page.locator(".app-search__group").first.locator("li").count() == 15 and more.count() == 0, "The button shows the rest, then goes")
    require(page.evaluate("document.activeElement.textContent") == "Rule 11", f"Focus moves to the first new result")
    # The address: typing keeps it, and Back returns to the last search that was sent.
    box = page.locator("#marin-search-input")
    box.fill("hhs")
    line(page, "1 result / “hhs”")
    require(page.url == f"{APP}search.html?q=hhs", f"The address holds the search: {page.url}")
    page.go_back()
    line(page, "18 results / “health”")
    require(box.input_value() == "health", "Back brings the search back")
    for query, words in (("100", "1 result / “100”"), ("HÉALTH human", "3 results / “HÉALTH human”"), ("ealth", "0 results / “ealth”")):
        box.fill(query)
        line(page, words)
    require(page.locator("marin-search a[href='https://example.test/docs/']").inner_text() == "Marin Docs home page", "No match: a link to the home page")
    page.set_viewport_size({"width": 320, "height": 700})
    box.fill("health")
    line(page, "18 results / “health”")
    require(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "No sideways scroll at 320 px")
    page.set_viewport_size({"width": 1100, "height": 800})
    # The words are marked on the page a result opens.
    page.locator("a[data-search-result]").first.click()
    page.wait_for_selector("mark.search-hit")
    # One app: its kinds are the headings. MarinOS: each app by name, the best match first, hidden apps left out, long groups in batches.
    page.goto(f"{APP}one.html?q=health")
    line(page, "3 results / “health”")
    require(sorted(texts(page, ".app-search__group h2")) == ["Organizations (2)", "Programs (1)"], f"One app: kinds: {texts(page, '.app-search__group h2')}")
    page.goto(f"{APP}all.html?q=novato")
    line(page, "252 results / “novato”")
    require(texts(page, ".app-search__group h2") == ["Marin Census (251)", "MarinOS (1)"], f"MarinOS: {texts(page, '.app-search__group h2')}")
    require(page.locator(".app-status[data-status=beta]").inner_text() == "Beta", "An app shows its status")
    button = page.locator(".app-search__group button")
    require(button.inner_text().startswith("Show more (100 of 241 left)"), button.inner_text())
    for _ in range(3):
        button.click()
    require(page.locator(".app-search__group").first.locator("li").count() == 251 and button.count() == 0, "Every result can be reached")


def failures(page):
    blocked.add("/docs/county.json")
    page.goto(f"{APP}search.html?q=health")
    line(page, "15 results / “health”")
    require("Some results could not load." in page.locator("marin-search").inner_text(), "One list failed: it says so")
    blocked.clear()
    page.click("text=Try again")
    line(page, "18 results / “health”")
    blocked.add("/docs/search-sources.json")
    page.goto(f"{APP}search.html?q=health")
    line(page, "Search could not load.")
    blocked.clear()
    page.click("text=Try again")
    line(page, "18 results / “health”")


def document_set(page):
    page.goto(f"{APP}set/")
    for mode, covered in (("set", "#cards"), ("nav", "#groups")):
        scope = f"marin-search[mode={mode}]"
        box = page.locator(f"{scope} input")
        box.fill("safety")
        line(page, "15 results / “safety”", scope)
        require(page.locator(covered).is_hidden(), f"{mode}: the results replace what they cover")
        require((page.locator(f"{scope} .search-snippet").count() > 0) == (mode == "set"), f"{mode}: text only where there is room")
        require(links(page, scope)[0] == f"{APP}set/r1.html", "A result opens from the set's own folder")
        box.press("Enter")
        page.wait_for_function("document.activeElement.matches('a[data-search-result]')")
        require(page.url == f"{APP}set/", "Enter moves to the first result and opens nothing")
        page.keyboard.press("Escape")
        page.keyboard.press("Escape")
        require(page.locator(covered).is_visible(), f"{mode}: Escape brings it back")
    require(page.locator("main marin-actions").count() == 1, "The list page keeps its own group")


def main():
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for scheme in ("light", "dark"):
            context = browser.new_context(viewport={"width": 1100, "height": 800}, color_scheme=scheme)
            page = context.new_page()
            page.on("pageerror", lambda e: errors.append(str(e)))
            context.route(f"{ORIGIN}/**", serve)
            for check in (home, results, failures, document_set):
                check(page)
            context.close()
        browser.close()
    require(not errors, f"Page errors: {errors}")
    print("Search (home page, results page, failures, document set): PASS" + ("" if AXE else " (SKIP: axe-core scan; set AXE_CORE)"))


if __name__ == "__main__":
    main()
