#!/usr/bin/env python3
"""Browser test of <marin-sort> and table header sort: the names, icons and pressed state, the address, the message
screen readers hear, the marin-sort event, the shell's own sorting, an app's own choice, and print.

Serves the built shell (dist/marinos.js and dist/marinos.css) from a fake https origin through Playwright routes.
Needs Playwright for Python and Chromium.  Run: python3 tests/browser_sort.py
"""
from __future__ import annotations

import mimetypes
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://example.test"
HEAD = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>
<link rel="stylesheet" href="/vendor/marinos/marinos.css"><script src="/vendor/marinos/marinos.js" defer></script></head>"""
EVENTS = """<script>window.sortEvents = []; document.addEventListener("marin-sort", (e) => window.sortEvents.push(e.detail));</script>"""
PAGES = {
    "/sort/": HEAD.format(title="Contracts | Sort fixture") + """
<body data-app-id="fixture"><main id="main" class="container app-main"><h1>Contracts</h1>
<marin-actions context="page"></marin-actions>
<div class="search-results">
  <div class="action-toolbar">
    <marin-sort id="sort" for="#list" choices="high low az" field="Contract value"></marin-sort>
    <marin-actions context="results" for="#list" actions="copy"></marin-actions>
  </div>
  <ul id="list" class="search-results-list">
    <li data-sort-name="Bayside" data-sort-value="100">Bayside</li>
    <li data-sort-name="acme" data-sort-value="9">acme</li>
    <li data-sort-name="Cobalt" data-sort-value="10">Cobalt</li>
  </ul>
  <div class="action-toolbar"><marin-sort id="own" default="az"></marin-sort></div>
  <ol id="lines"><li data-sort-order="2" data-sort-name="Alpha">Alpha</li><li data-sort-order="1" data-sort-name="Beta">Beta</li></ol>
  <div class="action-toolbar"><marin-sort id="odd" choices="az nonsense"></marin-sort></div>
  <table id="side"><thead><tr><th aria-sort="none"><button type="button" class="sort-button" data-sort-key="name">Name</button></th></tr></thead>
  <tbody><tr data-sort-name="b"><td>b</td></tr><tr data-sort-name="a"><td>a</td></tr></tbody></table>
</div>
<script>document.addEventListener("DOMContentLoaded", () => marinSort(document.getElementById("own"), {
  for: "#lines", choices: [{ key: "book", label: "Book order", icon: "list-ordered", by: "order" }, "az"] }));</script>
""" + EVENTS + """</main></body></html>""",
    "/table/": HEAD.format(title="Table | Sort fixture") + """
<body data-app-id="fixture"><main id="main" class="container app-main"><h1>Table</h1>
<marin-actions context="page"></marin-actions>
<div class="table-scroll"><table id="t"><caption>Programs</caption><thead><tr>
  <th scope="col" aria-sort="ascending"><button type="button" class="sort-button" data-sort-key="name">Name</button></th>
  <th scope="col" aria-sort="none"><button type="button" class="sort-button" data-sort-key="amount">Amount</button></th>
  <th scope="col" aria-sort="none"><button type="button" class="sort-button" data-sort-key="opened">Opened</button></th>
</tr></thead><tbody>
  <tr data-sort-name="Alpha" data-sort-amount="9" data-sort-opened="2024-05-01"><td>Alpha</td><td>9</td><td>2024</td></tr>
  <tr data-sort-name="Beta" data-sort-amount="100" data-sort-opened="2022-01-10"><td>Beta</td><td>100</td><td>2022</td></tr>
  <tr data-sort-name="Gamma" data-sort-amount="10" data-sort-opened="2025-03-03"><td>Gamma</td><td>10</td><td>2025</td></tr>
</tbody></table></div>
<div id="later"></div>
""" + EVENTS + """</main></body></html>""",
}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def serve(route):
    path = route.request.url[len(ORIGIN):].split("?")[0].split("#")[0]
    if path in PAGES:
        route.fulfill(status=200, content_type="text/html", body=PAGES[path])
        return
    if path.endswith("/marin.yml"):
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


def order(page, selector):
    return page.eval_on_selector_all(f"{selector} > *", "items => items.map(i => (i.cells ? i.cells[0] : i).textContent.trim())")


def pressed(page, group):
    return page.eval_on_selector_all(f"#{group} [data-sort][aria-pressed=true]", "b => b.map(x => x.dataset.sort)")


def query(page):
    return page.evaluate("location.search")


def status(page, selector):
    return page.locator(selector).first.text_content().strip()


def run_group(page):
    page.goto(f"{ORIGIN}/sort/#top")
    page.wait_for_selector("#sort [data-sort] svg")
    group = page.locator("#sort > .action-group")
    require(group.get_attribute("role") == "group" and group.get_attribute("aria-label") == "Sort", "The group is a named group")
    buttons = page.locator("#sort [data-sort]")
    names = buttons.evaluate_all("b => b.map(x => [x.dataset.sort, x.getAttribute('aria-label'), x.title, x.textContent.trim()])")
    require(names == [["high", "Contract value, high to low", "Contract value, high to low", ""],
                      ["low", "Contract value, low to high", "Contract value, low to high", ""],
                      ["az", "Name, A to Z", "Name, A to Z", ""]], f"Names, titles, order and no words: {names}")
    sizes = buttons.evaluate_all("b => b.map(x => { const r = x.getBoundingClientRect(); return [r.width, r.height]; })")
    require(all(w >= 44 and h >= 44 for w, h in sizes), f"Every button is 44 by 44 or more: {sizes}")
    tops = page.eval_on_selector_all("#sort > .action-group, #sort ~ marin-actions > .action-group", "g => g.map(x => Math.round(x.getBoundingClientRect().top))")
    require(len(tops) == 2 and tops[0] == tops[1], f"Sort and the action group line up in the toolbar: {tops}")
    require(pressed(page, "sort") == ["high"], "The first choice is pressed")
    require(order(page, "#list") == ["Bayside", "acme", "Cobalt"], "The default order is left as written")
    require(query(page) == "", "The default is not in the address")

    buttons.nth(2).click()
    require(order(page, "#list") == ["acme", "Bayside", "Cobalt"], f"A to Z, case ignored: {order(page, '#list')}")
    require(pressed(page, "sort") == ["az"], "The chosen button is pressed")
    require(query(page) == "?sort=az" and page.evaluate("location.hash") == "#top", "The address keeps the choice and the hash")
    require(status(page, "#sort .sort-status") == "Sorted by name, A to Z.", "Screen readers hear the order")
    require(page.locator("#sort .sort-status").evaluate("e => e.getAttribute('role') === 'status' && e.classList.contains('visually-hidden')"), "The words are a hidden status line")
    require(page.evaluate("window.sortEvents") == [{"key": "az", "label": "Name, A to Z"}], "marin-sort says the key and its name")

    buttons.nth(1).click()
    require(order(page, "#list") == ["acme", "Cobalt", "Bayside"], f"Numbers sort as numbers: {order(page, '#list')}")
    require(status(page, "#sort .sort-status") == "Sorted by contract value, low to high.", "The field is named")
    buttons.nth(1).click()
    require(len(page.evaluate("window.sortEvents")) == 2, "Pressing the chosen button again does nothing")
    buttons.nth(0).click()
    require(query(page) == "", "Going back to the default leaves the address")

    # An app's own choice, among the shell's, sorted by the shell from data-sort-{by}.
    own = page.locator("#own [data-sort]")
    require(own.evaluate_all("b => b.map(x => x.getAttribute('aria-label'))") == ["Book order", "Name, A to Z"], "An own choice keeps its place")
    require(pressed(page, "own") == ["az"], "default names the choice a page opens on")
    own.nth(0).click()
    require(order(page, "#lines") == ["Beta", "Alpha"], "An own choice sorts from data-sort-{by}")
    require(status(page, "#own .sort-status") == "Sorted by book order.", "An own choice's words")
    require(page.evaluate("document.getElementById('own').value") == "book", "value is the chosen key")
    page.evaluate("document.getElementById('own').value = 'az'")
    require(pressed(page, "own") == ["az"] and order(page, "#lines") == ["Alpha", "Beta"], "Setting value presses and sorts")
    require(status(page, "#own .sort-status") == "Sorted by book order.", "Setting value says nothing new")
    require(page.locator("#odd [data-sort]").count() == 1, "An unknown choice is left out")

    # On a page with <marin-sort>, a table header does not take the address.
    before = query(page)
    page.click("#side .sort-button")
    require(query(page) == before, "A table does not share ?sort= with a Sort group")

    # A link with ?sort= opens on that order.
    page.goto(f"{ORIGIN}/sort/?sort=low")
    page.wait_for_selector("#sort [data-sort] svg")
    require(pressed(page, "sort") == ["low"] and order(page, "#list") == ["acme", "Cobalt", "Bayside"], "?sort= presses and sorts on load")
    require(status(page, "#sort .sort-status") == "", "Nothing is said on load")
    page.goto(f"{ORIGIN}/sort/?sort=nonsense")
    page.wait_for_selector("#sort [data-sort] svg")
    require(pressed(page, "sort") == ["high"], "An unknown ?sort= falls back to the default")

    page.emulate_media(media="print")
    require(page.locator("#sort .action-group").is_hidden(), "Sort is left off the printed page")
    page.emulate_media(media="screen")
    page.evaluate("document.getElementById('sort').hidden = true")
    require(page.locator("#sort .action-group").is_hidden(), "hidden hides the group")


def run_table(page):
    page.goto(f"{ORIGIN}/table/")
    page.wait_for_selector("#t .sort-button")
    headers = page.locator("#t th")
    page.click("#t [data-sort-key=name]")
    require(order(page, "#t tbody") == ["Gamma", "Beta", "Alpha"], "A column marked ascending sorts the other way first")
    require(headers.nth(0).get_attribute("aria-sort") == "descending", "aria-sort follows")
    require(query(page) == "?sort=name-desc", "The only sortable table keeps its column in the address")
    require(status(page, ".sort-status") == "Sorted by name, Z to A.", f"Screen readers hear the order: {status(page, '.sort-status')}")
    require(page.locator(".table-scroll + .sort-status").count() == 1, "The status line sits after the scroll box")
    page.click("#t [data-sort-key=amount]")
    require(order(page, "#t tbody") == ["Alpha", "Gamma", "Beta"], "Numbers sort as numbers")
    require(headers.nth(0).get_attribute("aria-sort") == "none" and headers.nth(1).get_attribute("aria-sort") == "ascending", "Only one column is sorted")
    require(status(page, ".sort-status") == "Sorted by amount, low to high.", "Numbers are low to high")
    page.click("#t [data-sort-key=opened]")
    page.click("#t [data-sort-key=opened]")
    require(status(page, ".sort-status") == "Sorted by opened, newest first.", "Dates are newest or oldest first")
    require(page.evaluate("window.sortEvents.at(-1)") == {"key": "opened", "direction": "descending"}, "The table sends marin-sort")

    page.goto(f"{ORIGIN}/table/?sort=amount-desc")
    page.wait_for_selector("#t .sort-button")
    require(order(page, "#t tbody") == ["Beta", "Gamma", "Alpha"], "?sort= sorts the table on load")
    require(headers.nth(1).get_attribute("aria-sort") == "descending" and headers.nth(0).get_attribute("aria-sort") == "none", "and marks its column")

    # A table drawn later, whose rows the app draws from its data: the shell marks and says, the app sorts on the event.
    page.evaluate("""() => {
      document.getElementById('later').innerHTML = '<table id="late"><thead><tr><th aria-sort="none"><button type="button" class="sort-button" data-sort-key="count" data-sort-type="number">Count</button></th></tr></thead><tbody><tr><td>1</td></tr></tbody></table>';
      const table = document.getElementById('late');
      marinSortTable(table);
      table.addEventListener('marin-sort', (e) => { table.dataset.sortedBy = e.detail.key + ' ' + e.detail.direction; });
    }""")
    page.click("#late .sort-button")
    require(page.get_attribute("#late", "data-sorted-by") == "count ascending", "A table drawn later is wired")
    require(page.locator("#late th").get_attribute("aria-sort") == "ascending", "and marked")
    require(page.locator("#late + .sort-status").text_content() == "Sorted by count, low to high.", "data-sort-type names the words")
    page.evaluate("""() => { const t = document.getElementById('late'); t.tHead.innerHTML = '<tr><th aria-sort="none"><button type="button" class="sort-button" data-sort-key="count">Count</button></th></tr>'; marinSortTable(t); }""")
    require(page.locator("#late th").get_attribute("aria-sort") == "ascending", "A header drawn again keeps its column")
    page.click("#late .sort-button")
    require(page.get_attribute("#late", "data-sorted-by") == "count descending", "and its direction")
    page.evaluate("marinSortTable(document.getElementById('late'), { reset: true })")
    require(page.locator("#late th").get_attribute("aria-sort") == "none", "reset forgets the column")
    page.click("#late .sort-button")
    require(page.get_attribute("#late", "data-sorted-by") == "count ascending", "and the direction")

    # An order from the address reaches a table that sorts its own data.
    page.goto(f"{ORIGIN}/table/?sort=opened-desc")
    page.wait_for_selector("#t .sort-button")
    require(page.evaluate("window.sortEvents") == [{"key": "opened", "direction": "descending"}], "The event comes on load from the address")
    require(page.locator(".sort-status").count() == 0, "but nothing is said")


def main():
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for scheme in ("light", "dark"):
            context = browser.new_context(color_scheme=scheme, viewport={"width": 1100, "height": 800})
            context.route(f"{ORIGIN}/**", serve)
            page = context.new_page()
            page.on("pageerror", lambda e: problems.append(str(e)))
            page.on("console", lambda m: problems.append(m.text) if m.type == "error" else None)
            run_group(page)
            run_table(page)
            context.close()
        browser.close()
    require(not problems, f"Console or page errors: {problems}")
    print("Shell sort browser test (light and dark): PASS")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
