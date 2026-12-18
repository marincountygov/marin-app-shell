#!/usr/bin/env python3
"""Browser test of words from word lists, tabs from tabs.json and fields from form.json: the words and fields build-text.py
writes show with no script, the shell fills a place still empty, marinText reads the app's list (and keeps shell wording), a
tab list switches panels by mouse and keyboard with one tab in the Tab order, a field's info button opens its help, and
marinFieldError shows and clears an error line. Checks 24px targets, 320px and 200% zoom, text spacing, high contrast,
and axe-core (wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa) in light and dark.

Serves the built shell (dist/marinos.js and dist/marinos.css) from a fake https origin through Playwright routes.
Needs Playwright for Python and Chromium.  Run: python3 tests/browser_text.py
"""
from __future__ import annotations

import importlib.util
import json
import mimetypes
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://example.test"
AXE = str(ROOT / "tests/vendor/axe-core/axe.min.js")
SPACING = "* { line-height: 1.5 !important; letter-spacing: 0.12em !important; word-spacing: 0.16em !important; } p { margin-bottom: 2em !important; }"
SPEC = importlib.util.spec_from_file_location("build_text", ROOT / "scripts/build-text.py")
build_text = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build_text)

SOURCE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Text fixture | Marin County</title>
    <!-- BEGIN generated text: python3 vendor/marinos/build-text.py . -->
    <!-- END generated text -->
<link rel="stylesheet" href="/vendor/marinos/marinos.css"><script src="/vendor/marinos/marinos.js" defer></script></head>
<body>
<noscript><div class="container app-alert app-alert--warning"><p data-text="page.noscript"></p></div></noscript>
<marin-app-header app-name="Text fixture" app-description="Check words and tabs"></marin-app-header>
<main id="main" class="container app-main" tabindex="-1">
<section id="start" data-tab-section="start" aria-labelledby="start-heading">
  <h2 id="start-heading" data-text="page.heading"></h2>
  <p class="app-help-text" role="status" data-text="page.loading"></p>
  <p id="later" data-text="page.later"></p>
    <!-- BEGIN generated tabs: mode -->
    <!-- END generated tabs -->
  <div id="panel-create" role="tabpanel" aria-labelledby="tab-create" tabindex="0"><p data-text="page.createHelp"></p>
    <button type="button" class="action-button" data-icon="x" data-text-aria-label="action.clear" data-text-title="action.clear"></button></div>
  <div id="panel-extract" role="tabpanel" aria-labelledby="tab-extract" tabindex="0" hidden><p data-text="page.extractHelp"></p></div>
  <form id="fields" class="app-card" novalidate>
    <!-- BEGIN generated form: link -->
    <!-- END generated form -->
  </form>
</section>
<script>window.tabEvents = []; document.addEventListener("marin-tab", (e) => window.tabEvents.push(e.detail));</script>
</main>
<marin-app-footer app-name="Text fixture"></marin-app-footer>
</body></html>
"""
TEXT = {"schemaVersion": "1.0.0", "lang": "en", "text": {
    "page.heading": "Make or open a ZIP file", "page.later": "Filled when the page loads",
    "page.createHelp": "Choose the files to put in one ZIP file.", "page.extractHelp": "Choose a ZIP file to open.",
    "action.clear": "Clear files", "tabs.mode": "ZIP mode", "tabs.create": "Create ZIP", "tabs.extract": "Extract ZIP",
    "empty.things": "Nothing here yet.",
    "form.url.label": "Web address", "form.url.placeholder": "https://www.marincounty.gov/", "form.level.label": "Average staff level",
    "form.level.more": "The slider moves between two hourly pay rates from published County job classes.",
    "form.level.low": "Administrative / Support (15th percentile)", "form.level.high": "Executive / Director (85th percentile)",
    "form.mode.label": "Calculation mode", "form.mode.set.label": "Set duration", "form.mode.live.label": "Live timer",
    "form.hours.label": "Hours", "form.clear.label": "Transparent background",
    "form.clear.help": "Use this only on a light, plain background.", "form.image.label": "Image", "form.image.help": "Use a PNG, JPG or WebP file.",
    "form.kind.label": "Kind", "form.kind.poster.label": "Poster", "form.kind.card.label": "Card", "form.notes.label": "Notes"}}
FORM = {"schemaVersion": "1.0.0", "forms": [{"id": "link", "fields": [
    {"id": "url", "type": "url", "label": "form.url.label", "placeholder": "form.url.placeholder", "required": True, "error": True, "autocomplete": "url"},
    {"id": "level", "type": "range", "label": "form.level.label", "more": "form.level.more", "min": 0, "max": 100, "value": 50,
     "ends": {"min": "form.level.low", "max": "form.level.high"}},
    {"id": "mode", "type": "radio", "label": "form.mode.label", "choices": [
        {"value": "set", "label": "form.mode.set.label"}, {"value": "live", "label": "form.mode.live.label"}]},
    {"id": "hours", "type": "number", "label": "form.hours.label", "min": 0, "max": 999, "step": 1, "value": 1},
    {"id": "clear", "type": "checkbox", "label": "form.clear.label", "help": "form.clear.help"},
    {"id": "image", "type": "file", "label": "form.image.label", "help": "form.image.help", "accept": "image/png,image/jpeg,image/webp", "error": True},
    {"id": "kind", "type": "select", "label": "form.kind.label", "choices": [
        {"value": "poster", "label": "form.kind.poster.label"}, {"value": "card", "label": "form.kind.card.label"}]},
    {"id": "notes", "type": "textarea", "label": "form.notes.label", "maxLength": 500}]}]}
TABS = {"schemaVersion": "1.0.0", "lists": [{"id": "mode", "label": "tabs.mode", "tabs": [
    {"id": "create", "text": "tabs.create", "icon": "file-archive"}, {"id": "extract", "text": "tabs.extract", "icon": "folder-open"}]}]}


def built_page() -> str:
    app = Path(tempfile.mkdtemp())
    (app / "index.html").write_text(SOURCE)
    (app / "marin.yml").write_text("schema: 1\nproject:\n  name: Text fixture\n")
    (app / "text.json").write_text(json.dumps(TEXT))
    (app / "tabs.json").write_text(json.dumps(TABS))
    (app / "form.json").write_text(json.dumps(FORM))
    problems, _, _ = build_text.run(app, check=False)
    if problems:
        raise AssertionError(f"build-text.py: {problems}")
    page = (app / "index.html").read_text()
    # One place left empty, as on a page added after the build, so the shell fills it.
    return page.replace('<p id="later" data-text="page.later">Filled when the page loads</p>', '<p id="later" data-text="page.later"></p>')


PAGE_HTML = built_page()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def serve(route):
    path = route.request.url[len(ORIGIN):].split("?")[0].split("#")[0]
    if path == "/app/":
        route.fulfill(status=200, content_type="text/html", body=PAGE_HTML)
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


def load(page):
    page.goto(f"{ORIGIN}/app/")
    page.wait_for_selector("marin-app-footer footer", state="attached")


def axe(page, what):
    page.add_script_tag(path=AXE)
    result = page.evaluate("axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] })")
    found = [(v["id"], [n["target"] for n in v["nodes"]]) for v in result["violations"]]
    require(not found, f"axe-core ({what}): {found}")


def run(page):
    load(page)
    require(page.inner_text("#start-heading") == "Make or open a ZIP file", "The built words show")
    require(page.inner_text("#later") == "Filled when the page loads", "The shell fills a place left empty")
    require(page.inner_text("[role=status][data-text='page.loading']") == "Loading Text fixture…", "The standard loading line")
    require(page.get_attribute("#panel-create .action-button", "aria-label") == "Clear files", "An attribute's words are built in")
    require(page.evaluate("marinText('empty.things', { things: 'files' })") == "Nothing here yet.", "An app may change an overridable shell entry")
    require(page.evaluate("marinText('status.filtersReset')") == "Filters reset.", "Shell wording stays the shell's")
    require(page.evaluate("marinText('page.heading')") == "Make or open a ZIP file", "marinText reads the app's list")
    require(page.evaluate("marinText('page.loading')") == "Loading Text fixture…", "marinText fills {app} with the app's name")
    require(page.evaluate("marinText('page.loading', { app: 'Other' })") == "Loading Other…", "A script can give its own {app}")
    require(page.evaluate("marinText('status.results', { count: 1 }) + ' ' + marinText('status.results', { count: 2048 })") == "1 result. 2,048 results.", "Plurals and numbers")

    # Tabs.
    tabs = "[role=tablist][data-tabs=mode] [role=tab]"
    require(page.get_attribute("[role=tablist][data-tabs=mode]", "aria-label") == "ZIP mode", "The list is named")
    require(page.eval_on_selector_all(tabs, "els => els.map(e => [e.textContent.trim(), e.getAttribute('aria-selected'), e.tabIndex])") == [["Create ZIP", "true", 0], ["Extract ZIP", "false", -1]], "One tab chosen and in the Tab order")
    require(page.locator(f"{tabs} svg").count() == 2, "Each tab has its icon")
    require(page.is_visible("#panel-create") and not page.is_visible("#panel-extract"), "The chosen tab's panel shows")
    page.click("#tab-extract")
    require(page.get_attribute("#tab-extract", "aria-selected") == "true" and page.get_attribute("#tab-create", "aria-selected") == "false", "A click chooses the tab")
    require(page.is_visible("#panel-extract") and not page.is_visible("#panel-create"), "The panels follow")
    require(page.evaluate("window.tabEvents") == [{"list": "mode", "tab": "extract"}], f"marin-tab: {page.evaluate('window.tabEvents')}")
    page.focus("#tab-extract")
    page.keyboard.press("ArrowRight")
    require(page.evaluate("document.activeElement.id") == "tab-create" and page.is_visible("#panel-create"), "Arrow keys move and choose, and wrap")
    page.keyboard.press("End")
    require(page.evaluate("document.activeElement.id") == "tab-extract", "End goes to the last tab")
    page.keyboard.press("Home")
    require(page.evaluate("document.activeElement.id") == "tab-create", "Home goes to the first tab")
    require(page.eval_on_selector_all(tabs, "els => els.map(e => e.tabIndex)") == [0, -1], "Only the chosen tab is in the Tab order")
    page.keyboard.press("Tab")
    require(page.evaluate("document.activeElement.id") == "panel-create", "Tab goes from the tabs to the panel")
    page.focus("#tab-create")
    require(page.evaluate("getComputedStyle(document.activeElement).outlineStyle") != "none", "The focused tab has a visible focus ring")
    require(page.evaluate(f"[...document.querySelectorAll('{tabs}')].every(t => {{ const r = t.getBoundingClientRect(); return r.width >= 24 && r.height >= 24; }})"), "Tabs are at least 24 by 24 px")

    run_fields(page)

    # Reflow, zoom and text spacing.
    original = page.viewport_size
    for width, height, name in ((640, 400, "200% zoom"), (320, 256, "400% zoom")):
        page.set_viewport_size({"width": width, "height": height})
        load(page)
        page.click("[data-field-more]")
        require(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), f"No horizontal scroll at {name}")
        require(page.evaluate(f"[...document.querySelectorAll('{tabs}')].every(t => t.scrollWidth <= t.clientWidth + 1)"), f"Tab names are not cut at {name}")
        require(page.evaluate(FIELDS_FIT), f"Fields fit inside the form at {name}")
    page.set_viewport_size(original)
    load(page)
    page.add_style_tag(content=SPACING)
    page.click("[data-field-more]")
    require(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), "No horizontal scroll with text spacing")
    require(page.evaluate(f"[...document.querySelectorAll('{tabs}')].every(t => t.scrollWidth <= t.clientWidth + 1)"), "Tab names are not cut with text spacing")
    require(page.evaluate(FIELDS_FIT), "Fields fit inside the form with text spacing")


# Every label, control, help line and choice sits inside the form's box, and no word is cut.
FIELDS_FIT = """(() => { const box = document.getElementById("fields").getBoundingClientRect();
  return [...document.querySelectorAll("#fields label, #fields input:not([type=radio]):not([type=checkbox]), #fields select, #fields textarea, #fields .app-help-text, #fields .app-range__ends, #fields .app-field__more-panel")]
    .every((e) => { const r = e.getBoundingClientRect(); return r.left >= box.left - 1 && r.right <= box.right + 1 && e.scrollWidth <= e.clientWidth + 1; }); })()"""

TARGETS = """[...document.querySelectorAll("#fields input, #fields select, #fields textarea, #fields button, #fields label.app-choice, #fields label.app-check")]
  .filter((e) => !(e.matches("input[type=radio], input[type=checkbox]")))
  .map((e) => { const r = e.getBoundingClientRect(); return [e.id || e.className, Math.round(r.width), Math.round(r.height)]; })
  .filter(([, w, h]) => w < 24 || h < 24)"""


def run_fields(page):
    require(page.inner_text("label[for=url]") == "Web address required", "A required field's label has the mark")
    require(page.get_attribute("#url", "aria-describedby") == "url-error" and page.evaluate("document.getElementById('url').required"), "The control is required and points at its error line")
    require(page.evaluate("document.getElementById('url').labels[0].textContent.trim()") == "Web address required", "The label is the control's")
    require(page.inner_text("#fields legend") == "Calculation mode" and page.is_checked("#mode-set"), "A radio group has its legend and the first choice")
    require(page.input_value("#level") == "50" and page.inner_text("#fields .app-range__ends") .replace("\n", " ").startswith("Administrative"), "A slider and its ends")
    require(page.get_attribute("#clear", "aria-describedby") == "clear-help", "A checkbox reads its help")
    require(page.eval_on_selector("#kind", "s => [...s.options].map(o => o.textContent)") == ["Poster", "Card"], "A select has its choices")
    require(page.get_attribute("#notes", "maxlength") == "500", "A textarea has its limit")
    found = page.evaluate(TARGETS)
    require(not found, f"Every field target is at least 24 by 24 px: {found}")

    # The info button opens and closes the help, by mouse and by keyboard.
    more = "[data-field-more][aria-controls=level-more]"
    require(page.get_attribute(more, "aria-label") == "More about Average staff level", "The info button is named for its field")
    require(not page.is_visible("#level-more"), "The help starts closed")
    page.click(more)
    require(page.get_attribute(more, "aria-expanded") == "true" and page.is_visible("#level-more"), "A click opens the help")
    page.focus(more)
    page.keyboard.press("Enter")
    require(page.get_attribute(more, "aria-expanded") == "false" and not page.is_visible("#level-more"), "Enter closes it")
    page.keyboard.press("Space")
    require(page.get_attribute(more, "aria-expanded") == "true", "Space opens it")
    require(page.evaluate("getComputedStyle(document.activeElement).outlineStyle") != "none", "The info button has a visible focus ring")

    # Keyboard order follows the page: the label's button, then its slider.
    page.focus("#url")
    page.keyboard.press("Tab")
    require(page.evaluate("document.activeElement.matches('[data-field-more]')"), "Tab goes from the web address to the info button")
    page.keyboard.press("Tab")
    require(page.evaluate("document.activeElement.id") == "level", "Then to the slider")

    # marinFieldError shows and clears an error line.
    page.evaluate("marinFieldError(document.getElementById('url'), 'Use a secure HTTPS link.')")
    require(page.is_visible("#url-error") and page.inner_text("#url-error") == "Use a secure HTTPS link." and page.get_attribute("#url", "aria-invalid") == "true", "An error shows and marks the field")
    page.evaluate("marinFieldError(document.getElementById('url'))")
    require(not page.is_visible("#url-error") and page.get_attribute("#url", "aria-invalid") is None, "An error clears")


def main() -> int:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for scheme in ("light", "dark"):
            context = browser.new_context(color_scheme=scheme, reduced_motion="reduce", viewport={"width": 1100, "height": 800})
            context.route(f"{ORIGIN}/**", serve)
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            run(page)
            load(page)
            axe(page, f"{scheme}, first tab")
            page.click("#tab-extract")
            axe(page, f"{scheme}, second tab")
            page.click("[data-field-more]")
            page.evaluate("marinFieldError(document.getElementById('url'), 'Use a secure HTTPS link.'); marinFieldError(document.getElementById('image'), 'Choose another file.')")
            axe(page, f"{scheme}, field help open and errors shown")
            require(not errors, f"Page errors: {errors}")
            context.close()
        context = browser.new_context(forced_colors="active", reduced_motion="reduce", viewport={"width": 1100, "height": 800})
        context.route(f"{ORIGIN}/**", serve)
        page = context.new_page()
        load(page)
        border = "(id) => { const s = getComputedStyle(document.getElementById(id)); return [s.borderTopWidth, s.borderTopColor]; }"
        chosen, other = page.evaluate(border, "tab-create"), page.evaluate(border, "tab-extract")
        require(chosen[0] != "0px" and chosen[1] != other[1], f"In high contrast mode the chosen tab has an outline: {chosen} {other}")
        edges = page.evaluate("['#mode-set', '#clear'].map((s) => getComputedStyle(document.querySelector(s)).appearance)")
        require(edges == ["auto", "auto"], f"In high contrast mode a radio and checkbox are the browser's own: {edges}")
        edge = page.evaluate("(() => { const s = getComputedStyle(document.querySelector('[data-field-more]')); return [s.borderTopWidth, s.borderTopStyle]; })()")
        require(edge[0] != "0px" and edge[1] != "none", f"In high contrast mode the info button has an edge: {edge}")
        context.close()
        context = browser.new_context(java_script_enabled=False)
        context.route(f"{ORIGIN}/**", serve)
        page = context.new_page()
        page.goto(f"{ORIGIN}/app/")
        require(page.inner_text("#start-heading") == "Make or open a ZIP file", "Without JavaScript the built words show")
        require("Turn on JavaScript to use Text fixture." in page.content(), "The no-JavaScript line is built in")
        require(page.locator("[role=tab]").count() == 2, "Without JavaScript the tabs are in the page")
        require(page.inner_text("label[for=hours]") == "Hours" and page.input_value("#hours") == "1", "Without JavaScript the fields are in the page")
        context.close()
        browser.close()
    print("Words from word lists, tabs from tabs.json and fields from form.json (light, dark, high contrast, no JavaScript): PASS")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
