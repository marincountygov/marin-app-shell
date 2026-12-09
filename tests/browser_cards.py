#!/usr/bin/env python3
"""Browser test of cards (marinCard), Compare and the page of a thing (marinRecordPage): the buttons a card shows, the layout of
the page, the address, the title, the one h1, focus, Back, a thing that is not there, print and narrow screens.

Serves the built shell (dist/) from a fake https origin through Playwright routes. Needs Playwright for Python and Chromium.
For the axe-core scan point AXE_CORE at axe.min.js; without it the scan is skipped and says so.
Run: python3 tests/browser_cards.py
"""
from __future__ import annotations

import mimetypes
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://example.test"
AXE = os.environ.get("AXE_CORE")
PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Marin Jobs | Marin County</title>
<link rel="stylesheet" href="/vendor/marinos/marinos.css"><script src="/vendor/marinos/marinos.js" defer></script></head>
<body data-app-id="fixture"><marin-os-banner></marin-os-banner><marin-app-header app-name="Marin Jobs" app-description="Jobs"></marin-app-header>
<nav class="mm-page-tabs" aria-label="Sections"><a href="./" aria-current="page">Jobs</a></nav>
<main id="main" class="container app-main">
<section id="start" data-tab-section="start"><div id="list"><h2 class="visually-hidden">Job classes</h2><p id="count" data-filter-results>40 job classes</p>
  <div class="action-toolbar"><marin-sort for="#cards" choices="az za"></marin-sort><marin-actions id="page-group" context="page" for="#cards" actions="share bookmark print"></marin-actions></div>
  <ul id="cards" class="search-results-list"></ul></div>
<div id="job" hidden></div></section><section id="reports" data-tab-section="reports" hidden><h2>Reports</h2></section></main>
<script>document.addEventListener("DOMContentLoaded", () => {
  window.jobs = Array.from({ length: 40 }, (_, i) => ({ id: `c,${i}`.replace(",", "-"), name: `Job ${String(i).padStart(2, "0")}`, pay: `$${i},000` }));
  const card = (job) => ({ id: job.id, name: job.name, href: `?job=${job.id}`, figures: [["Yearly pay", job.pay]], sort: { name: job.name } });
  window.draw = () => { document.getElementById("cards").innerHTML = marinCards(jobs.map(card), { compare: true }); };
  draw();
  window.record = marinRecordPage({
    list: "#list", page: "#job", param: "job", noun: ["job class", "job classes"],
    find: (id) => jobs.find((job) => job.id === id),
    draw: (job) => ({ name: job.name, status: { label: "Open", kind: "open" }, facts: [["Class code", job.id], ["Empty", ""], ["Site", { text: "Jobs site", href: "/jobs" }]],
      sections: [{ heading: "Pay steps", table: { head: ["Step", "Yearly"], rows: [["Step 1", job.pay]] } }, { heading: "Notes", content: "<b>Plain</b> words" }],
      related: { heading: "Related", cards: [card(jobs[5])] }, source: { text: "County data", href: "/data" } }),
    compare: { name: (job) => job.name, fields: [["Class code", (job) => job.id], ["Yearly pay", (job) => job.pay]] } });
});</script></body></html>"""

# Cards whose pages are files of their own (Marin Pulse), or that the app draws itself (Marin Learn). The list arrives late, in a tab.
FILES = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Places | Marin Pulse</title>
<link rel="stylesheet" href="/vendor/marinos/marinos.css"><script src="/vendor/marinos/marinos.js" defer></script></head>
<body data-app-id="fixture"><marin-app-header app-name="Marin Pulse" app-description="Pulse"></marin-app-header><main id="main" class="container app-main">
<section id="start" data-tab-section="start"><article class="content"><h2>Start</h2><ul class="search-results-list"><li class="app-card" data-card="written"><div class="app-card__body"><h3 class="app-card__title"><a href="written.html">Written</a></h3></div></li></ul></article></section><section id="places" data-tab-section="places" hidden><h2>Places</h2><ul id="cards" class="search-results-list"></ul></section></main>
<script>document.addEventListener("DOMContentLoaded", () => setTimeout(() => {
  document.getElementById("cards").innerHTML = marinCards(Array.from({ length: 40 }, (_, i) => ({ id: String(i), name: `Place ${i}`, href: i === 39 ? "?set=39" : `place-${i}.html` })));
}, 400));
addEventListener("click", (event) => { const link = event.target.closest('a[href="?set=39"]'); if (link) { event.preventDefault(); history.pushState({ set: 39 }, "", "?set=39"); cards.hidden = true; } });
addEventListener("popstate", () => { cards.hidden = location.search !== ""; });</script></body></html>"""


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def serve(route):
    path = route.request.url.removeprefix(ORIGIN).split("?")[0]
    if path.startswith("/jobs/"):
        route.fulfill(body=PAGE, content_type="text/html")
        return
    if path.startswith("/files/"):
        route.fulfill(body=FILES if path == "/files/" else "<!doctype html><title>Place</title><h1>Place</h1>", content_type="text/html")
        return
    file = ROOT / "dist" / path.removeprefix("/vendor/marinos/")
    if path.startswith("/vendor/marinos/") and file.is_file():
        route.fulfill(body=file.read_bytes(), content_type=mimetypes.guess_type(file.name)[0] or "text/plain")
    else:
        route.fulfill(status=404, body="")


def settle(page):
    page.wait_for_timeout(80)


def focus(page):
    return page.evaluate("document.activeElement.textContent.trim()")


def axe(page, where):
    if not AXE:
        return
    page.add_script_tag(path=AXE)
    found = page.evaluate("axe.run(document.querySelector('main'), { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] })")["violations"]
    require(not found, f"axe-core ({where}): {[(v['id'], [n['target'] for n in v['nodes']][:3]) for v in found]}")


def run(page):
    page.goto(f"{ORIGIN}/jobs/?sort=az")
    page.wait_for_selector("[data-card] marin-actions button")
    # A card: its buttons, in order, named for the thing.
    names = page.eval_on_selector_all('[data-card="c-3"] .action-group > *', "els => els.map(e => (e.matches('button') ? e : e.querySelector('button')).getAttribute('aria-label'))")
    require(names == ["Compare Job 03", "Share Job 03, choose how"], f"A card's buttons: {names}")
    require(page.locator("h1").count() == 1, "The list has one h1")
    bottoms = page.eval_on_selector('[data-card="c-3"]', "e => [e.getBoundingClientRect().bottom, e.querySelector('marin-actions').getBoundingClientRect().bottom]")
    require(abs(bottoms[0] - bottoms[1]) < 24, f"The buttons sit at the bottom of the card: {bottoms}")
    page.evaluate("document.getElementById('cards').className = 'search-results-list search-results-list--3'; document.querySelector('[data-card=\"c-4\"] dd').style.height = '100px'")
    tops = page.eval_on_selector_all('[data-card="c-3"] marin-actions, [data-card="c-4"] marin-actions, [data-card="c-5"] marin-actions', "els => els.map(e => Math.round(e.getBoundingClientRect().bottom))")
    require(len(set(tops)) == 1, f"Buttons line up along the bottom of a row of cards: {tops}")
    page.evaluate("document.getElementById('cards').className = 'search-results-list'")
    axe(page, "list")

    # Opening a card: the address, the title, the h1, focus, and the parts in order.
    page.locator('[data-card="c-30"] h3 a').scroll_into_view_if_needed()
    scroll = page.evaluate("scrollY")
    require(scroll > 0, "The list is long enough to scroll")
    page.click('[data-card="c-30"] h3 a')
    settle(page)
    require(page.url == f"{ORIGIN}/jobs/?job=c-30", f"The thing has its own address: {page.url}")
    require(page.title() == "Job 30 | Marin Jobs", f"The title names the thing: {page.title()}")
    require(page.eval_on_selector_all("h1", "els => els.map(e => e.textContent)") == ["Job 30"], "The name is the page's one h1")
    require(focus(page) == "Job 30" and page.evaluate("scrollY") == 0, "Focus is on the name, at the top")
    require(not page.is_visible("#list") and page.is_visible("#job"), "The page takes the list's place")
    order = page.eval_on_selector_all("#job > *", "els => els.map(e => e.matches('section') ? e.querySelector('h2').textContent : e.className)")
    require(order == ["record-page__head", "action-toolbar", "details", "Pay steps", "Notes", "Related", "Source"], f"The parts are in order: {order}")
    require(page.eval_on_selector_all("#job dt", "els => els.slice(0, 2).map(e => e.textContent)") == ["Class code", "Site"], "A fact with no value is left out")
    require(page.locator("#job section b").count() == 0, "Words are never read as HTML")
    require(page.locator("#job > .action-toolbar [data-marin-action]").evaluate_all("els => els.map(e => e.dataset.marinAction)") == ["copy", "download", "share", "bookmark", "print", "expand"], "The page's buttons")
    page.click("#job > .action-toolbar [data-marin-action=bookmark]")
    require(page.inner_text("#job > .action-toolbar .action-status:not(:empty)") != "", "The page's own group says what happened")
    axe(page, "thing")

    # Back: the list where it was, with focus on the card that was opened. Forward: the thing again.
    page.go_back()
    settle(page)
    require(page.url == f"{ORIGIN}/jobs/?sort=az" and page.is_visible("#list"), "Back returns to the list and its address")
    require(focus(page) == "Job 30" and abs(page.evaluate("scrollY") - scroll) < 2, f"Back returns to the card: {focus(page)}, {page.evaluate('scrollY')} not {scroll}")
    require(page.title() == "Marin Jobs | Marin County" and page.eval_on_selector_all("h1", "els => els.map(e => e.textContent)") == ["Marin Jobs"], "The list has its title and h1 back")
    page.go_forward()
    settle(page)
    require(focus(page) == "Job 30" and page.is_visible("#job"), "Forward opens the thing again")
    # A link to a part of the page (a hash) does not draw it again or move focus.
    page.evaluate("document.querySelector('#job [data-marin-action=print]').focus(); location.hash = 'about'")
    settle(page)
    require(page.evaluate("document.activeElement.dataset.marinAction") == "print", "A hash change leaves focus alone")

    # Opened from the keyboard, the name shows a focus ring.
    page.goto(f"{ORIGIN}/jobs/")
    page.wait_for_selector("[data-card]")
    page.focus('[data-card="c-2"] h3 a')
    page.keyboard.press("Enter")
    settle(page)
    require(page.eval_on_selector("#job h1", "e => getComputedStyle(e).outlineStyle") != "none", "The name shows a focus ring")

    # Newer data: the open thing is drawn again where the reader is, and a thing that has gone says so.
    page.focus("#job [data-marin-action=print]")
    page.evaluate("window.keep = scrollY; jobs[2].pay = '$99,000'; record.refresh()")
    settle(page)
    require("$99,000" in page.inner_text("#job") and focus(page) == "Job 02" and page.evaluate("scrollY === keep"), "Newer data is drawn, with focus kept on the page")
    page.evaluate("window.gone = jobs.splice(2, 1); record.refresh()")
    require(page.inner_text("#job [role=alert]").startswith("This job class is not in the list."), "A thing that has gone says so")
    page.evaluate("jobs.splice(2, 0, ...gone); record.refresh()")
    require(page.inner_text("#job h1") == "Job 02" and page.locator("h1").count() == 1, "And shows again when it returns")

    # A button on a line of its own fits a narrow screen with large text.
    page.evaluate("document.querySelector('#job').insertAdjacentHTML('beforeend', '<p id=\"more\"><button type=\"button\" class=\"action-button\"><span>Show more (100 of 1,200 left) and more</span></button></p>')")
    page.set_viewport_size({"width": 320, "height": 800})
    page.evaluate("document.documentElement.style.fontSize = '200%'")
    require(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Show more fits at 320 px and 200% text")
    page.evaluate("document.documentElement.style.fontSize = ''")
    page.set_viewport_size({"width": 1200, "height": 800})

    # A thing opened by its address, and one that is not there.
    page.goto(f"{ORIGIN}/jobs/?job=c-7")
    settle(page)
    require(page.inner_text("#job h1") == "Job 07", "A thing opens from its address")
    page.goto(f"{ORIGIN}/jobs/?job=nothing")
    settle(page)
    require(page.inner_text("#job [role=alert]") == "This job class is not in the list. All job classes", "A thing that is not there says so")
    require(page.locator("h1").count() == 1, "The page still has one h1")
    require(page.title() == "Job class not found | Marin Jobs", f"Its title says so: {page.title()}")

    # Another tab, with a thing still in the address: the app's name is the h1 there, and the thing's again on the way back.
    shown = "els => els.filter(e => e.checkVisibility()).map(e => e.textContent)"
    for start in ("?job=c-7", "?job=c-7#reports"):
        page.goto("about:blank")
        page.goto(f"{ORIGIN}/jobs/{start}")
        settle(page)
        page.evaluate("location.hash = '#reports'")
        settle(page)
        require(page.eval_on_selector_all("h1", shown) == ["Marin Jobs"], f"Another tab has one h1, the app's name ({start})")
        page.evaluate("location.hash = '#start'")
        settle(page)
        require(page.eval_on_selector_all("h1", shown) == ["Job 07"], f"The thing's tab has one h1, its name ({start})")

    # Compare: off until two are picked, three at most, kept when the list is drawn again.
    page.goto(f"{ORIGIN}/jobs/")
    page.wait_for_selector("[data-compare-id]")
    opener = page.locator("#page-group [data-marin-action=compare]")
    said = lambda card: page.text_content(f'[data-card="{card}"] .action-status[role=status]')
    require(page.get_attribute("#cards", "role") == "list", "A list of cards says it is a list")
    page.click('[data-compare-id="c-1"]')
    require(page.get_attribute('[data-compare-id="c-1"]', "aria-pressed") == "true" and opener.count() == 0, "One pick is pressed and opens nothing")
    page.mouse.move(0, 0)
    page.wait_for_timeout(400)  # the color changes over a moment
    colors = [page.eval_on_selector(f'[data-compare-id="{card}"]', "e => getComputedStyle(e).backgroundColor") for card in ("c-1", "c-2")]
    require(colors[0] != colors[1], f"A pick looks pressed: {colors}")
    require(said("c-1") == "Job 01 added to Compare (1 of 3).", "A pick is said on its card")
    icons = [page.inner_html(f'[data-compare-id="{card}"] svg') for card in ("c-1", "c-2")]
    require(icons[0] != icons[1], "A pick shows a check, not color alone")
    page.emulate_media(forced_colors="active")
    page.wait_for_timeout(400)
    colors = [page.eval_on_selector(f'[data-compare-id="{card}"]', "e => getComputedStyle(e).backgroundColor") for card in ("c-1", "c-2")]
    require(colors[0] != colors[1], f"A pick looks pressed in high contrast: {colors}")
    page.emulate_media(forced_colors="none")
    page.click('[data-compare-id="c-2"]')
    require(said("c-2") == "Job 02 added to Compare (2 of 3). Compare 2 job classes" and said("c-1") == "", f"The card has the way to the comparison, and one card speaks at a time: {said('c-2')}")
    require(opener.get_attribute("aria-label") == "Compare 2 job classes", "Two picks can be compared")
    require(page.locator("#page-group [data-marin-action]").first.get_attribute("data-marin-action") == "compare", "Compare is first")
    require(page.evaluate("document.activeElement.dataset.compareId") == "c-2", "Focus stays on the toggle")
    page.click('[data-compare-id="c-3"]')
    page.click('[data-compare-id="c-4"]')
    require(page.get_attribute('[data-compare-id="c-4"]', "aria-pressed") == "false" and said("c-4").startswith("3 is the most you can compare. Remove one to add Job 04."), "A fourth is not picked")
    page.click('[data-compare-id="c-3"]')
    page.evaluate("draw()")
    require(page.eval_on_selector_all('[data-compare-id][aria-pressed="true"]', "els => els.map(e => e.dataset.compareId)") == ["c-1", "c-2"], "The picks are kept when the list is drawn again")
    opener.click()
    settle(page)
    require(page.url == f"{ORIGIN}/jobs/?compare=c-1,c-2" and focus(page) == "Compare job classes", "The comparison has its own address")
    table = page.eval_on_selector_all("#job tr", "els => els.map(e => [...e.children].map(c => c.textContent))")
    require(table == [["Job class", "Job 01", "Job 02"], ["Class code", "c-1", "c-2"], ["Yearly pay", "$1,000", "$2,000"]], f"The comparison: {table}")
    axe(page, "comparison")
    page.click("#job th a")
    settle(page)
    require(page.url.endswith("?job=c-1") and focus(page) == "Job 01", "A name in the comparison opens its page")
    page.go_back()
    settle(page)
    require(page.inner_text("#job h1") == "Compare job classes", "Back returns to the comparison")
    page.go_back()
    settle(page)
    require(page.is_visible("#list") and opener.count() == 1, "Back returns to the list with its picks")
    opener.click()
    settle(page)
    page.click("#job button:text-is('Clear comparison')")
    settle(page)
    require(page.is_visible("#list") and opener.count() == 0 and page.locator('[data-compare-id][aria-pressed="true"]').count() == 0, "Clear returns to the list with no picks")
    for query in ("compare=c-1%2Cc-2", "compare=c-1,c-2"):
        page.goto(f"{ORIGIN}/jobs/?{query}")
        settle(page)
        require(page.locator("#job thead a").count() == 2, f"A comparison opens from its address ({query})")
    page.goto(f"{ORIGIN}/jobs/?compare=c-1,nothing")
    settle(page)
    require(page.inner_text("#job [role=alert]").startswith("There is nothing to compare."), "A comparison of one thing says so")

    # Narrow, and 200% text: nothing is wider than the screen.
    for query in ("", "?job=c-1", "?compare=c-1,c-2"):
        for width, size in ((320, "100%"), (640, "200%"), (320, "200%")):
            page.set_viewport_size({"width": width, "height": 800})
            page.goto(f"{ORIGIN}/jobs/{query}")
            page.evaluate("size => { document.documentElement.style.fontSize = size; }", size)
            # Letters a little wide: fonts are not the same width on every system, and the header's status badge has to fit on all of them.
            page.evaluate("""() => {
                const title = document.querySelector(".app-title");
                title.style.letterSpacing = "0.05em";
                if (!title.querySelector(".app-title__status")) title.insertAdjacentHTML("beforeend", ' <span class="app-status app-title__status">Alpha</span>');
            }""")
            settle(page)
            require(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"No sideways scroll at {width} px and {size} text ({query or 'list'})")
    # Long words: a name on its page, and on a card whose link leaves the site (the shell glues an icon to its last word).
    page.goto(f"{ORIGIN}/jobs/")
    page.wait_for_selector("[data-card]")
    page.evaluate("""() => {
        jobs[1].name = "Phytosanitaryphytosanitary Certificates";
        document.documentElement.style.fontSize = "200%";
        document.getElementById("cards").innerHTML = marinCards([{ id: "x", name: "Story about Phytosanitaryphytosanitary", href: "https://example.org/a", text: "Phytosanitaryphytosanitaryphytosanitary" }]);
    }""")
    page.wait_for_selector("#cards .link-context-nowrap")
    require(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "A card's long words wrap")
    require("underline" in page.eval_on_selector("#cards .link-context-nowrap", "e => getComputedStyle(e).textDecorationLine"), "All of a card's name is underlined")
    page.evaluate("record.open('c-1')")
    settle(page)
    require(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "A long name wraps on its page")
    page.set_viewport_size({"width": 1200, "height": 800})

    # Print: the content alone.
    page.goto(f"{ORIGIN}/jobs/?job=c-1")
    settle(page)
    page.emulate_media(media="print")
    require(not page.is_visible("#job > .action-toolbar") and not page.is_visible(".mm-page-tabs") and page.is_visible("#job h1"), "The page prints without its buttons and tabs")
    page.emulate_media(media="screen")

    # Back to a list whose cards open files of their own: focus is on the card that was opened, though the list arrives late.
    for key, opens in (("Place 30", "**/place-30.html"), ("Place 39", "**set=39*")):
        page.goto(f"{ORIGIN}/files/#places")
        page.wait_for_selector("#cards [data-card] marin-actions button")
        page.get_by_role("link", name=key, exact=True).focus()
        page.keyboard.press("Enter")
        page.wait_for_url(opens)
        page.go_back()
        page.wait_for_function("name => document.activeElement.textContent.trim() === name", arg=key, timeout=4000)
        box = page.evaluate("(() => { const r = document.activeElement.getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight; })()")
        require(box, f"Back shows the card that was opened: {key}")
    # A card written into a document page: its name is its only link, with no "#" beside it.
    require(page.locator("article.content h2 .heading-anchor").count() == 1 and page.locator("[data-card] .heading-anchor").count() == 0, "A card's name is its only link")
    # Opened by its address, the list takes no focus.
    page.goto("about:blank")
    page.goto(f"{ORIGIN}/files/#places")
    page.wait_for_selector("#cards [data-card]")
    page.wait_for_timeout(300)
    require(page.evaluate("!document.activeElement.closest('[data-card]')"), "A list opened by its address leaves focus alone")


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for scheme in ("light", "dark"):
            context = browser.new_context(color_scheme=scheme, viewport={"width": 1200, "height": 800})
            page = context.new_page()
            page.route(f"{ORIGIN}/**", serve)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            run(page)
            require(not errors, f"Page errors ({scheme}): {errors}")
            context.close()
        browser.close()
    if not AXE:
        print("SKIP: axe-core scan (set AXE_CORE to axe.min.js).")
    print("Cards, Compare and the page of a thing: all checks passed (light and dark).")


if __name__ == "__main__":
    main()
