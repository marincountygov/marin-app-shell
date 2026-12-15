#!/usr/bin/env python3
"""Browser test of <marin-actions>: the order, the sizes and spacing, icons only, the menus and their
keys, every message and failure, Share, Bookmark, Print, RSS, Expand, a card's group, and the page group the shell adds.

Serves the built shell (dist/marinos.js and dist/marinos.css) from a fake https origin through Playwright routes.
Needs Playwright for Python and Chromium.  Run: python3 tests/browser_actions.py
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
PAGES = {
    "/app/": HEAD.format(title="Road maintenance | Actions fixture") + """
<body data-app-id="fixture"><main id="main" class="container app-main"><article class="content">
<h1>Road maintenance</h1>
<marin-actions id="page-group" context="page" for="article.content" file-name="road-maintenance"
  actions="expand rss print bookmark share download copy" feed="feeds/roads.xml" expand="article.content"></marin-actions>
<p>Keeps County roads safe and open.</p>
<div class="search-results">
  <marin-actions id="list-group" context="results" for="#cards" actions="share"></marin-actions>
  <ul id="cards" class="search-results-list">
    <li class="app-card" data-card="road"><div class="app-card__body"><h3 class="app-card__title"><a href="road.html">Road maintenance</a></h3><p class="app-card__text">Fixes potholes.</p></div>
      <marin-actions id="card-group" context="card" item="Road maintenance" url="road.html"></marin-actions></li>
  </ul>
</div>
<dialog id="card-dialog"><marin-actions id="dialog-card-group" context="card" item="Road maintenance" url="road.html" actions="share"></marin-actions></dialog>
<div class="table-block" id="table-block">
  <marin-actions id="table-group" context="table" for="#numbers" expand="#table-block" file-name="numbers"></marin-actions>
  <table id="numbers"><caption>Miles paved</caption><thead><tr><th>Year</th><th>Miles, "paved"</th></tr></thead>
  <tbody><tr><td>2025</td><td>12</td></tr><tr><td>2026</td><td>15</td></tr></tbody></table>
</div>
<marin-actions id="odd-group" context="page" actions="share nonsense"></marin-actions>
</article></main></body></html>""",
    # A chart drawn by marincharts.js (a stand-in for its element), an event, a map, and a page with two tables.
    "/formats/": HEAD.format(title="Formats | Actions fixture") + """
<body data-app-id="fixture"><script>
document.addEventListener("DOMContentLoaded", () => {
  document.querySelector("#chart .marin-chart").marinChart = {
    data: { labels: ["2025", "2026"], series: [{ name: "Miles | paved", values: [12, 15] }] },
    rows: () => [["Year", "Miles | paved"], ["2025", "12"], ["2026", "15"]],
    picture: () => new Promise((resolve) => { const c = document.createElement("canvas"); c.width = 2; c.height = 2; c.toBlob(resolve); }),
    svgText: () => '<svg xmlns="http://www.w3.org/2000/svg"></svg>',
  };
});
</script><main id="main" class="container app-main"><article class="content"><h1>Formats</h1>
<marin-actions id="two-tables-group" context="page" for="article.content"></marin-actions>
<section id="chart" class="chart-block"><h2>Miles paved</h2>
  <marin-actions id="chart-group" context="chart" for="#chart" file-name="miles"></marin-actions><p hidden>Loading chart…</p><div data-chart><div class="marin-chart"></div></div></section>
<marin-actions id="event-group" context="event" for="#event" actions="copy"></marin-actions><p id="event">Board meeting, <strong>Tuesday</strong></p>
<marin-actions id="map-group" context="map" for="#map" actions="copy"></marin-actions><div id="map"><p>Civic Center</p></div>
<table><tr><th>A</th></tr><tr><td>1</td></tr></table><table><tr><th>B</th></tr><tr><td>2</td></tr></table>
</article></main></body></html>""",
    "/plain/": HEAD.format(title="Plain | Actions fixture") + """
<body data-app-id="fixture"><main id="main" class="container app-main"><h1>Plain page</h1><p class="doc-updated">Updated today</p><p>Text.</p></main></body></html>""",
    "/results/": HEAD.format(title="Results | Actions fixture") + """
<body data-app-id="fixture"><main id="main" class="container app-main"><div class="search-layout"><div class="search-side"></div>
<div class="search-results"><div class="mm-results-summary"><p data-filter-results>2 roads</p></div><ul class="search-results-list"><li>Road</li></ul></div></div></main></body></html>""",
    "/home/": HEAD.format(title="Home | Actions fixture") + """
<body data-app-id="fixture"><main id="main" class="container app-main"><h1>Home</h1>
<marin-search></marin-search></main></body></html>""",
    "/legacy/": HEAD.format(title="Legacy | Actions fixture") + """
<body data-app-id="fixture"><main id="main" class="container app-main"><h1>Legacy page</h1>
<div><button type="button" class="action-button" data-action="share" aria-label="Copy link" title="Copy link">Copy link</button></div>
</main></body></html>""",
}


CONTRAST = r"""el => {
  const rgb = (c) => { const x = document.createElement('canvas').getContext('2d'); x.fillStyle = c; x.fillRect(0, 0, 1, 1); return [...x.getImageData(0, 0, 1, 1).data].slice(0, 3); };
  const lum = (c) => c.map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }).reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
  let back = el;
  while (back && /rgba\(0, 0, 0, 0\)|transparent/.test(getComputedStyle(back).backgroundColor)) back = back.parentElement;
  const [a, b] = [lum(rgb(getComputedStyle(el).color)), lum(rgb(back ? getComputedStyle(back).backgroundColor : 'white'))].sort((p, q) => q - p);
  return (a + 0.05) / (b + 0.05);
}"""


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


def actions_of(page, group):
    return page.eval_on_selector_all(f"#{group} .action-group > *", "els => els.map(e => (e.querySelector('[data-marin-action]') || e).dataset.marinAction)")


def status(page, group):
    return page.locator(f"#{group} .action-status:not(.action-status--alert)").inner_text().strip()


def alert(page, group):
    return page.locator(f"#{group} .action-status--alert").inner_text().strip()


def run(page):
    page.goto(f"{ORIGIN}/app/")
    page.wait_for_selector("#page-group .action-group")
    page.evaluate("document.fonts.ready.then(() => true)")

    # Order, whatever order the app listed them in.
    require(actions_of(page, "page-group") == ["copy", "download", "share", "bookmark", "print", "rss", "expand"],
            f"Page actions in the standard order: {actions_of(page, 'page-group')}")
    require(page.locator("main marin-actions[data-marin-inserted]").count() == 0, "A page with its own page group gets no second one")
    require(actions_of(page, "odd-group") == ["share"], "An unknown action is left out")

    # Sizes and spacing: 44 by 44 at least, 8 px apart.
    boxes = page.eval_on_selector_all("#page-group .action-group .action-button:not(.menu-panel *)",
                                      "els => els.map(e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })")
    require(all(w >= 43.9 and h >= 43.9 for _, _, w, h in boxes), f"Every button is at least 44 by 44: {boxes}")
    gaps = [b[0] - (a[0] + a[2]) for a, b in zip(boxes, boxes[1:]) if abs(a[1] - b[1]) < 1]
    require(gaps and all(g >= 7.9 for g in gaps), f"Buttons on a row are at least 8 px apart: {gaps}")
    page.locator("#page-group [data-marin-action=bookmark]").focus()
    page.keyboard.press("Shift+Tab")
    page.keyboard.press("Tab")
    ring = page.evaluate("[document.activeElement.dataset.marinAction, getComputedStyle(document.activeElement).outlineOffset, getComputedStyle(document.activeElement).outlineStyle]")
    require(ring == ["bookmark", "2px", "solid"], f"The focus ring sits 2 px outside: {ring}")

    # Icons only, every group, every width: the name is the aria-label and title.
    require(page.locator("marin-actions .action-button__label").count() == 0, "No words beside the icons")
    texts = page.eval_on_selector_all("#page-group .action-group > .action-button, #page-group .action-group > .menu > .action-button", "els => els.map(e => [e.textContent.trim(), e.getAttribute('aria-label'), e.title])")
    require(len(texts) == 7 and all(text == "" and title and name.startswith(title) for text, name, title in texts), f"Each button is an icon named by aria-label and title: {texts}")

    # Copy menu: open, arrow keys, Escape back to the button.
    copy = page.locator("#page-group [data-marin-action=copy]")
    require(copy.get_attribute("aria-label") == "Copy, choose a format", "Copy is named for its menu")
    copy.focus()
    page.keyboard.press("ArrowDown")
    require(copy.get_attribute("aria-expanded") == "true", "Down opens the menu")
    items = page.eval_on_selector_all("#page-group [data-marin-action=copy] + .menu-panel button", "els => els.map(e => e.textContent)")
    require(items == ["Text", "HTML", "Markdown"], f"Copy lists Text, HTML, Markdown: {items}")
    require(page.evaluate("document.activeElement.textContent") == "Text", "Down moves to the first item")
    page.keyboard.press("ArrowDown")
    require(page.evaluate("document.activeElement.textContent") == "HTML", "Down moves to the next item")
    page.keyboard.press("End")
    require(page.evaluate("document.activeElement.textContent") == "Markdown", "End moves to the last item")
    page.keyboard.press("Escape")
    require(copy.get_attribute("aria-expanded") == "false" and page.evaluate("document.activeElement.dataset.marinAction") == "copy", "Escape closes and returns focus")
    # Keyboard focus on a menu item: its text is at least 7:1 on the tint (WCAG 2.2 AAA); Tab past the last item closes it.
    page.keyboard.press("ArrowDown")
    page.wait_for_timeout(400)  # Pico fades colors in over 0.2 s
    focused = page.evaluate("document.activeElement.textContent")
    ratio = page.evaluate_handle("document.activeElement").evaluate(CONTRAST)
    require(ratio >= 7, f"A focused menu item's text is {ratio:.2f}:1 on its tint, below 7:1 ({focused})")
    page.keyboard.press("End")
    page.keyboard.press("Tab")
    require(copy.get_attribute("aria-expanded") == "false" and page.locator("#page-group [data-marin-action=copy] + .menu-panel").is_hidden(),
            "Tab out of a menu closes it, so it cannot cover what gets focus next")
    require(page.evaluate("document.activeElement.dataset.marinAction") == "download", "Tab moves on to the next button")
    copy.focus()
    heights = page.eval_on_selector_all("#page-group .menu-panel button", "els => els.map(e => { e.closest('.menu-panel').hidden = false; const h = e.getBoundingClientRect().height; e.closest('.menu-panel').hidden = true; return h; })")
    require(all(h >= 43.9 for h in heights), f"Menu items are 44 px: {heights}")

    # Copy: success, then a failure with the box to copy by hand.
    copy.click()
    page.click("#page-group .menu-panel button[data-format=markdown]")
    page.wait_for_function("document.querySelector('#page-group .action-status').textContent === 'Copied as Markdown.'")
    copied = page.evaluate("navigator.clipboard.readText()")
    require("Keeps County roads" in copied and "Bookmark" not in copied and "Copied as" not in copied, f"Copied content leaves out the action buttons and their messages: {copied[:200]}")
    require(page.evaluate("document.activeElement.dataset.marinAction") == "copy", "Focus returns to the menu button after an item")
    page.evaluate("navigator.clipboard.writeText = () => Promise.reject(new Error('blocked')); document.execCommand = () => false")
    copy.click()
    page.click("#page-group .menu-panel button[data-format=markdown]")
    page.wait_for_selector("#page-group .action-copy-box textarea")
    require(alert(page, "page-group") == "Couldn't copy. Select the text below and copy it yourself.", f"Copy failure says what to do: {alert(page, 'page-group')}")
    require(status(page, "page-group") == "", "A failure replaces the earlier success")
    require(page.locator("#page-group .action-status--alert svg").count() == 1, "A failure shows its icon as well as words")
    require(page.evaluate("document.activeElement.tagName") == "TEXTAREA" and "Road maintenance" in page.evaluate("document.activeElement.value"),
            "Focus moves to the text to copy by hand")
    require(page.evaluate("document.activeElement.labels[0].textContent") == "Text to copy", "The box has a label")

    # Share: Copy link fails with a box; Email is a mailto link.
    page.click("#page-group [data-marin-action=share]")
    email = page.locator("#page-group a[data-share=email]")
    require(email.get_attribute("href").startswith("mailto:?subject=Road%20maintenance") and "body=https%3A%2F%2Fexample.test%2Fapp%2F" in email.get_attribute("href"),
            f"Email fills the subject and the link: {email.get_attribute('href')}")
    require(email.inner_text().strip() == "Email a link to this page", "The Email link's words say what it does on their own")
    page.click("#page-group button[data-share=link]")
    page.wait_for_selector("#page-group .action-copy-box textarea")
    require(alert(page, "page-group").startswith("Couldn't copy the link.") and page.evaluate("document.activeElement.value") == f"{ORIGIN}/app/",
            "A link that can't be copied shows in a box")
    require(page.locator("#page-group .action-copy-box").count() == 1, "The next action replaces the earlier box")

    # Bookmark, Print, RSS.
    page.click("#page-group [data-marin-action=bookmark]")
    require(status(page, "page-group") in ("Press Control and D to bookmark this page.", "Press Command and D to bookmark this page."), f"Bookmark gives the steps: {status(page, 'page-group')}")
    page.evaluate("() => { window.print = () => { throw new Error('blocked'); }; }")
    page.click("#page-group [data-marin-action=print]")
    require(alert(page, "page-group") == "Couldn't open printing. Use your browser's Print command.", "Print says when it can't open")
    rss = page.locator("#page-group a[data-marin-action=rss]")
    require(rss.get_attribute("href") == "feeds/roads.xml" and rss.get_attribute("target") == "_blank" and "new tab" in rss.get_attribute("aria-label"), "RSS is a link that says it opens a new tab")
    require(page.locator("#table-group [data-marin-action=rss]").count() == 0, "No feed, no RSS")

    # Download a CSV from the table.
    with page.expect_download() as info:
        page.click("#table-group [data-marin-action=download]")
        page.click("#table-group .menu-panel button[data-format=csv]")
    download = info.value
    require(download.suggested_filename == "numbers.csv", f"The file is named: {download.suggested_filename}")
    csv = Path(download.path()).read_text(encoding="utf-8-sig")
    require(csv.splitlines()[0] == 'Year,"Miles, ""paved"""', f"CSV quotes what needs it: {csv.splitlines()[0]}")
    require(status(page, "table-group") == "CSV file downloaded.", "Download says what it saved")

    # A card's group: names carry the item, its message is on the card.
    require(page.locator("#card-group [data-marin-action=copy]").get_attribute("aria-label") == "Copy Road maintenance, choose a format", "A card's names carry the item")
    require(actions_of(page, "card-group") == ["copy", "share"], "A card has Copy and Share only")
    require(page.locator("#card-group a[data-share=email]").inner_text().strip() == "Email a link to Road maintenance", "A card's Email link names the item")
    page.evaluate("navigator.clipboard.writeText = (t) => { window.copiedText = t; return Promise.resolve(); }")
    page.click("#card-group [data-marin-action=share]")
    page.click("#card-group button[data-share=link]")
    page.wait_for_function("document.querySelector('#card-group .action-status').textContent === 'Link to Road maintenance copied.'")
    require(page.evaluate("window.copiedText") == f"{ORIGIN}/app/road.html", "A card shares its own page")
    # So is a card's in a dialog.
    page.evaluate("document.getElementById('card-dialog').showModal()")
    page.click("#dialog-card-group [data-marin-action=share]")
    page.click("#dialog-card-group button[data-share=link]")
    page.wait_for_function("document.querySelector('#dialog-card-group .action-status')?.textContent === 'Link to Road maintenance copied.'")
    page.evaluate("document.getElementById('card-dialog').close()")

    # An app's own described formats: its words in the menu, its kind's extension and message, its own file name.
    page.evaluate("""marinActions(document.getElementById('table-group'), { formats: {
      'csv-a': { label: 'CSV, Programs', as: 'csv', fileName: 'programs', make: () => 'a,b' },
      'json-all': { label: 'JSON (all)', as: 'json', make: () => '[]' },
      'download:extra': ['csv-a', 'json-all'] } })""")
    items = page.eval_on_selector_all("#table-group [data-marin-action=download] + .menu-panel button", "els => els.map(e => e.textContent)")
    require(items == ["CSV", "JSON", "CSV, Programs", "JSON (all)"], f"Described formats join the menu by their label: {items}")
    page.click("#table-group [data-marin-action=download]")
    with page.expect_download() as info:
        page.click("#table-group .menu-panel button[data-format=csv-a]")
    require(info.value.suggested_filename == "programs.csv", f"A described format saves under its own name: {info.value.suggested_filename}")
    page.wait_for_function("document.querySelector('#table-group .action-status').textContent === 'CSV file downloaded.'")
    # A format that cannot be made yet says what to do, as an alert, with no copy box.
    page.evaluate("""marinActions(document.getElementById('table-group'), { formats: { ...document.getElementById('table-group').formats,
      'pick': { label: 'Selection', as: 'text', make: () => { throw Object.assign(new Error('nothing picked'), { marinMessage: 'Select a row first.' }); } },
      'copy:extra': ['pick'] } })""")
    page.click("#table-group [data-marin-action=copy]")
    page.click("#table-group [data-marin-action=copy] + .menu-panel button[data-format=pick]")
    require(alert(page, "table-group") == "Select a row first." and page.locator("#table-group .action-copy-box").count() == 0, "A format's own message is the alert")
    page.click("#table-group [data-marin-action=download]")
    with page.expect_download() as info:
        page.click("#table-group .menu-panel button[data-format=json-all]")
    require(info.value.suggested_filename == "numbers.json", f"Without its own name it takes the group's: {info.value.suggested_filename}")

    # Expand: a dialog, focus kept inside, Escape out, focus back.
    expand = page.locator("#table-group [data-marin-action=expand]")
    require(expand.get_attribute("aria-label") == "Fullscreen", "Expand is named Fullscreen")
    expand.click()
    block = page.locator("#table-block")
    require(block.get_attribute("role") == "dialog" and block.get_attribute("aria-modal") == "true" and block.get_attribute("aria-label") == "Fullscreen: Miles paved",
            "Expanded, the block is a named modal dialog")
    require(expand.get_attribute("aria-label") == "Exit fullscreen", "The button becomes Exit fullscreen")
    require(status(page, "table-group") == "Fullscreen. Press Escape to exit.", "Expand says how to leave")
    for _ in range(8):
        page.keyboard.press("Tab")
        require(page.evaluate("document.getElementById('table-block').contains(document.activeElement)"), "Tab stays inside")
    page.keyboard.press("Escape")
    page.wait_for_function("!document.getElementById('table-block').classList.contains('is-expanded') && !document.fullscreenElement")
    page.wait_for_timeout(300)  # the window leaves the browser's fullscreen after the page does
    require(block.get_attribute("role") is None and page.evaluate("document.activeElement.dataset.marinAction") == "expand", "Escape closes and focus returns")
    require(status(page, "table-group") == "Exited fullscreen.", "Closing says so")

    # A page with no group gets one below its H1 (after the updated line), with Share, Bookmark and Print.
    page.goto(f"{ORIGIN}/plain/")
    page.wait_for_selector("marin-actions[data-marin-inserted] .action-group")
    require(page.evaluate("document.querySelector('.doc-updated').nextElementSibling.tagName") == "MARIN-ACTIONS", "The added group sits below the H1 and its updated line")
    require(page.eval_on_selector_all("marin-actions .action-group > *", "els => els.map(e => (e.querySelector('[data-marin-action]') || e).dataset.marinAction)") == ["share", "bookmark", "print"],
            "The added group has Share, Bookmark and Print")

    # The older hand-built Share button is gone (App Shell 2.23.0): the page still gets the shell's page group, and the old
    # button copies nothing.
    page.goto(f"{ORIGIN}/results/")
    page.wait_for_selector(".search-results marin-actions [data-marin-action=print]")
    require(page.locator(".mm-results-summary + .action-toolbar > marin-actions[data-marin-inserted]").count() == 1
            and page.locator("main marin-actions").count() == 1, "A results page gets its one group in a toolbar above the results")
    page.goto(f"{ORIGIN}/home/")
    page.wait_for_selector("marin-search[data-rendered]")
    page.wait_for_timeout(200)
    require(page.locator("main marin-actions").count() == 0, "A home page with a search box gets no action buttons")

    page.goto(f"{ORIGIN}/legacy/")
    page.wait_for_selector("marin-actions[data-marin-inserted] .action-group")
    page.evaluate("navigator.clipboard.writeText('before')")
    page.click("[data-action=share]")
    page.wait_for_timeout(200)
    require(page.evaluate("navigator.clipboard.readText()") == "before", "The old Share button copies nothing")


def run_formats(page):
    """The standard formats: Markdown and JSON for a chart's data, Markdown for an event and a map, a page's CSV and JSON only with one table."""
    page.goto(f"{ORIGIN}/formats/")
    page.wait_for_selector("#chart-group .action-group")
    page.evaluate("marinActions(document.getElementById('chart-group'), { fileName: 'miles' })")  # drawn again: its own icons are not an SVG
    menu = lambda group, action: page.eval_on_selector_all(f"#{group} [data-marin-action={action}] + .menu-panel button", "els => els.map(e => e.textContent)")
    require(menu("chart-group", "copy") == ["Image", "Text", "Markdown", "JSON"], f"A chart copies Image, Text, Markdown, JSON: {menu('chart-group', 'copy')}")
    require(menu("chart-group", "download") == ["PNG", "SVG", "CSV", "JSON"], f"A chart downloads PNG, SVG, CSV, JSON: {menu('chart-group', 'download')}")
    require(menu("event-group", "copy") == ["Text", "Markdown"], f"An event copies Text, Markdown: {menu('event-group', 'copy')}")
    require(menu("map-group", "copy") == ["Text", "Markdown"], f"A map copies Text, Markdown (JSON only from data): {menu('map-group', 'copy')}")
    require(menu("two-tables-group", "download") == ["Text", "HTML", "Markdown"], f"A page with two tables downloads no CSV or JSON: {menu('two-tables-group', 'download')}")
    # The chart's data, read from the chart.
    page.click("#chart-group [data-marin-action=copy]")
    page.click("#chart-group [data-marin-action=copy] + .menu-panel button[data-format=json]")
    page.wait_for_function("document.querySelector('#chart-group .action-status').textContent !== ''")
    copied = page.evaluate("navigator.clipboard.readText()")
    require('"Year": "2026"' in copied and '"Miles | paved": "15"' in copied, f"Copy JSON holds the chart's data: {copied}")
    page.click("#chart-group [data-marin-action=copy]")
    page.click("#chart-group [data-marin-action=copy] + .menu-panel button[data-format=markdown]")
    page.wait_for_function("navigator.clipboard.readText().then(t => t.includes('| Year |'))")
    copied = page.evaluate("navigator.clipboard.readText()")
    require("Miles paved" in copied and "| Year | Miles \\| paved |" in copied and "| 2025 | 12 |" in copied and "Loading" not in copied, f"Copy Markdown is the words, then the data as a table: {copied}")
    with page.expect_download() as download:
        page.click("#chart-group [data-marin-action=download]")
        page.click("#chart-group [data-marin-action=download] + .menu-panel button[data-format=csv]")
    require(download.value.suggested_filename == "miles.csv", f"The CSV is named for the group: {download.value.suggested_filename}")
    # Pressed before the chart is drawn, it says so.
    page.evaluate("document.querySelector('#chart .marin-chart').marinChart = undefined")
    page.click("#chart-group [data-marin-action=download]")
    page.click("#chart-group [data-marin-action=download] + .menu-panel button[data-format=json]")
    page.wait_for_function("document.querySelector('#chart-group .action-status--alert').textContent !== ''")
    require(alert(page, "chart-group") == "The chart is not drawn yet. Try again in a moment.", f"A chart not drawn says so: {alert(page, 'chart-group')}")


def main():
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for scheme in ("light", "dark"):
            context = browser.new_context(color_scheme=scheme, viewport={"width": 1100, "height": 800}, accept_downloads=True)
            context.grant_permissions(["clipboard-read", "clipboard-write"], origin=ORIGIN)
            context.route(f"{ORIGIN}/**", serve)
            page = context.new_page()
            page.on("pageerror", lambda e: problems.append(str(e)))
            page.on("console", lambda m: problems.append(m.text) if m.type == "error" and "[Marin App Shell]" not in m.text else None)
            run(page)
            run_formats(page)
            context.close()
        browser.close()
    require(not problems, f"Console or page errors: {problems}")
    print("Shell action buttons browser test (light and dark): PASS")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
