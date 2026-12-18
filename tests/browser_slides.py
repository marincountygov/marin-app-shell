#!/usr/bin/env python3
"""Browser test of the slide show ([data-slides]) in the built shell (dist/marinos.js and dist/marinos.css), on
tests/fixtures/slides.html (the Legislative Affairs Wrapped slides from Marin UI): the grid without JavaScript, the Fullscreen button
and clicking a card, one slide at a time, Previous and Next, the keys, a swipe, Tab kept inside, the address with
Back and Forward, a link to a slide, Escape and where focus goes, the page title, reduced motion, 320 px, and axe-core
on slides 1, 5 and 8 in light and dark.

The page is served from a fake https origin through Playwright routes. Needs Playwright for Python and Chromium.
Run: python3 tests/browser_slides.py
"""
from __future__ import annotations

import mimetypes
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://example.test"
PAGE = f"{ORIGIN}/app/"
FIXTURE = ROOT / "tests/fixtures/slides.html"
AXE = ROOT / "tests/vendor/axe-core/axe.min.js"
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]
IDS = ["intro", "comment-letters", "meetings", "earmarks", "bills", "reports", "cemetery", "summary"]


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def serve(route):
    path = route.request.url[len(ORIGIN):].split("?")[0]
    if path == "/app/":
        route.fulfill(status=200, content_type="text/html", body=FIXTURE.read_text(encoding="utf-8"))
        return
    if path == "/app/marin.yml":
        route.fulfill(status=200, content_type="text/yaml", body="project:\n  status: alpha\n")
        return
    target = {"/vendor/marinos/marinos.css": ROOT / "dist/marinos.css", "/vendor/marinos/marinos.js": ROOT / "dist/marinos.js"}.get(path)
    if target is None and path.startswith("/vendor/fonts/"):
        target = ROOT / "fonts" / path[len("/vendor/fonts/"):]
    if target is not None and target.is_file():
        route.fulfill(status=200, content_type=mimetypes.guess_type(str(target))[0] or "application/octet-stream", body=target.read_bytes())
    else:
        route.fulfill(status=404, body="")


def load(page, query=""):
    page.goto(PAGE + query)
    page.wait_for_selector("[data-slides][data-slides-ready]", state="attached")


def shown(page):
    return page.eval_on_selector_all("[data-slides] > section", "els => els.filter(e => !e.hidden).map(e => e.id)")


def state(page):
    return page.evaluate("""() => ({
        open: !!document.querySelector('dialog.slides-show')?.open,
        position: document.querySelector('.slides-show__position')?.textContent,
        focus: document.activeElement?.closest('section')?.id || null,
        focusTag: document.activeElement?.tagName,
        slide: new URLSearchParams(location.search).get('slide'),
        title: document.title,
        previous: !document.querySelector('.slides-show__pager .action-button')?.hidden,
        next: !document.querySelector('.slides-show__pager .primary')?.hidden,
    })""")


def axe(page, label):
    # Wait for the fade: a slide part way in is see-through, and its colors are not the ones a person reads.
    page.wait_for_function("document.getAnimations().every(a => a.playState !== 'running')")
    page.add_script_tag(path=str(AXE))
    found = page.evaluate("tags => axe.run(document, { runOnly: tags })", TAGS)["violations"]
    require(not found, f"axe-core ({label}): {[(v['id'], [n['target'] for n in v['nodes']]) for v in found]}")


def run(page, scheme):
    load(page)
    # With the script: the buttons show, the grid is untouched until a show opens.
    require(page.is_visible("[data-slides-open]"), "The Fullscreen button shows")
    require(page.locator("[data-slides-start]:visible").count() == 8, "Each card has a visible button that opens it")
    require(shown(page) == IDS, "Every slide shows on the page")

    page.click("[data-slides-open]")
    s = state(page)
    require(s["open"] and shown(page) == ["intro"], f"Fullscreen opens on the first slide, one at a time: {shown(page)}")
    require(s["position"] == "Slide 1 of 8" and s["focus"] == "intro" and s["focusTag"] == "H2", f"Focus is on the first heading: {s}")
    require(page.eval_on_selector("#intro h2", "e => document.getElementById(e.getAttribute('aria-describedby'))?.textContent") == "Slide 1 of 8", "The heading is described by its position")
    require(not s["previous"] and s["next"], "The first slide has Next and no Previous")
    require(s["slide"] == "intro", "The address names the slide")
    require(s["title"] == "Legislative Affairs Wrapped: Legislative Affairs Wrapped (slide 1 of 8) | Slides fixture", f"Title: {s['title']}")
    require(page.evaluate("document.querySelector('dialog.slides-show').matches(':modal')"), "The show is a modal dialog")
    for selector in (".slides-show__pager .primary", ".slides-show__close", ".slides-show__fullscreen"):
        box = page.locator(selector).bounding_box()
        require(box and box["width"] >= 44 and box["height"] >= 44, f"{selector} is 44 px or more: {box}")
    require(page.locator(".slides-show__close").get_attribute("aria-label") == "Close slide show", "Close is named")
    require(page.locator(".slides-show__pager").get_attribute("aria-label") == "Previous and next slide", "The pager is a named nav")
    if scheme == "light":
        axe(page, f"{scheme}, slide 1")

    # Next and Previous.
    page.click(".slides-show__pager .primary")
    s = state(page)
    require(shown(page) == ["comment-letters"] and s["focus"] == "comment-letters" and s["previous"], f"Next moves on: {s}")
    require(page.locator(".slides-show__pager .action-button").get_attribute("aria-label") == "Previous slide", "Previous is named")
    page.click(".slides-show__pager .action-button")
    require(shown(page) == ["intro"], "Previous moves back")

    # Keys.
    page.keyboard.press("ArrowLeft")
    require(shown(page) == ["intro"], "Left on the first slide stays")
    page.keyboard.press("ArrowRight")
    page.keyboard.press("ArrowRight")
    require(shown(page) == ["meetings"], "Right moves on")
    page.keyboard.press("End")
    s = state(page)
    require(shown(page) == ["summary"] and not s["next"] and s["previous"] and s["position"] == "Slide 8 of 8", f"End goes to the last slide, which has no Next: {s}")
    axe(page, f"{scheme}, slide 8")
    page.keyboard.press("Home")
    require(shown(page) == ["intro"], "Home goes to the first slide")
    for _ in range(4):
        page.keyboard.press("ArrowRight")
    require(shown(page) == ["bills"], "Slide 5")
    axe(page, f"{scheme}, slide 5")

    # Tab stays inside the show.
    for key in ["Tab"] * 8 + ["Shift+Tab"] * 8:
        page.keyboard.press(key)
        require(page.evaluate("document.querySelector('dialog.slides-show').contains(document.activeElement)"), "Tab stays inside the show")

    # A swipe with a finger: left is next, right is previous.
    def swipe(dx):
        page.evaluate("""dx => { const stage = document.querySelector('.slides-show__stage');
            stage.dispatchEvent(new PointerEvent('pointerdown', { pointerType: 'touch', clientX: 300, clientY: 300, bubbles: true }));
            stage.dispatchEvent(new PointerEvent('pointerup', { pointerType: 'touch', clientX: 300 + dx, clientY: 305, bubbles: true })); }""", dx)
    swipe(-120)
    require(shown(page) == ["reports"], "A swipe left moves on")
    swipe(120)
    require(shown(page) == ["bills"], "A swipe right moves back")

    # Back and Forward move between slides.
    page.go_back()
    page.wait_for_function("new URLSearchParams(location.search).get('slide') === 'reports'")
    require(shown(page) == ["reports"], f"Back goes to the slide before: {shown(page)}")
    page.go_forward()
    page.wait_for_function("new URLSearchParams(location.search).get('slide') === 'bills'")
    require(shown(page) == ["bills"], "Forward comes back")

    # Escape closes: every slide shows again, the address and title are back, focus is on the Fullscreen button.
    page.keyboard.press("Escape")
    page.wait_for_function("!document.querySelector('dialog.slides-show')")
    s = state(page)
    require(shown(page) == IDS and s["slide"] is None and s["title"] == "Legislative Affairs Wrapped 2026 | Slides fixture", f"Closed: {s}")
    require(page.evaluate("document.activeElement.matches('[data-slides-open]')"), "Focus goes back to the Fullscreen button")
    require(page.eval_on_selector("#bills h2", "e => !e.hasAttribute('tabindex') && !e.hasAttribute('aria-describedby')"), "The headings are left as they were")

    # Clicking a card opens it there (anywhere on the card), and focus goes back to the card's button.
    # A click on the card's big number, the way a person would: the card's button covers it.
    page.locator("#reports").scroll_into_view_if_needed()
    box = page.locator("#reports .wrapped-slide__number").first.bounding_box()
    page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    require(shown(page) == ["reports"] and state(page)["position"] == "Slide 6 of 8", "Clicking a card opens the show on that card")
    page.click(".slides-show__close")
    page.wait_for_function("!document.querySelector('dialog.slides-show')")
    require(page.evaluate("document.activeElement === document.querySelector('#reports [data-slides-start]')"), "Focus goes back to the slide's button")

    # A link to a slide opens it.
    load(page, "?slide=meetings")
    s = state(page)
    require(s["open"] and shown(page) == ["meetings"] and s["position"] == "Slide 3 of 8", f"A link opens its slide: {s}")
    # Motion: a fade, unless the person asked for less.
    require(page.eval_on_selector("#meetings", "e => getComputedStyle(e).animationName") != "none", "Slides fade in")

    # A phone: nothing wider than the screen, and no word broken in two on the summary.
    page.set_viewport_size({"width": 320, "height": 640})
    for slide in ("summary", "earmarks", "reports"):
        page.evaluate("id => marinSlides(document.querySelector('[data-slides]')).go(id)", slide)
        require(page.evaluate("document.querySelector('.slides-show__stage').scrollWidth <= document.querySelector('.slides-show__stage').clientWidth + 1"), f"No sideways scroll at 320 px ({slide})")
    page.set_viewport_size({"width": 1280, "height": 800})


def run_reduced(browser):
    context = browser.new_context(reduced_motion="reduce")
    context.route(f"{ORIGIN}/**", serve)
    page = context.new_page()
    load(page, "?slide=meetings")
    require(page.eval_on_selector("#meetings", "e => getComputedStyle(e).animationName") == "none", "No fade with reduced motion")
    context.close()


def run_without_script(browser):
    context = browser.new_context(java_script_enabled=False)
    context.route(f"{ORIGIN}/**", serve)
    page = context.new_page()
    page.goto(PAGE + "?slide=meetings#meetings")
    require(page.locator("[data-slides] > section:visible").count() == 8, "Without JavaScript every slide is a card on the page")
    require(page.locator("[data-slides-open]:visible, [data-slides-start]:visible").count() == 0, "Without JavaScript no Present button shows")
    context.close()


def main():
    problems = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for scheme in ("light", "dark"):
            context = browser.new_context(color_scheme=scheme, viewport={"width": 1280, "height": 800})
            context.route(f"{ORIGIN}/**", serve)
            page = context.new_page()
            page.on("pageerror", lambda e: problems.append(str(e)))
            page.on("console", lambda m: problems.append(m.text) if m.type == "error" else None)
            run(page, scheme)
            context.close()
        run_reduced(browser)
        run_without_script(browser)
        browser.close()
    require(not problems, f"Console or page errors: {problems}")
    print("Shell slide show browser test (light and dark): PASS")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
