#!/usr/bin/env python3
"""Browser test of the charts in the built shell (dist/marinos.js, dist/marinos.css and dist/marincharts.js): marincharts.js loads
once, when the first chart is shown; [data-chart] from a page's numbers and from records, and marinChart from app code;
values match the data; the sentence made from the numbers; the Data table, its sort and print; the readout with a pointer and the keyboard; Copy and Download in every format;
320 px with 200% text; dark mode; high contrast; redraw after hidden; a strict content security policy; axe-core.

The page is served from a fake https origin through Playwright routes. Needs Playwright for Python and Chromium.
Run: python3 tests/browser_charts.py
"""
from __future__ import annotations

import json
import mimetypes
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://example.test"
PAGE = f"{ORIGIN}/app/"
AXE = str(ROOT / "tests/vendor/axe-core/axe.min.js")
CSP = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'"
TYPES = {"format": "currency", "labels": ["Salaries and Benefits", "Services and Supplies", "Transfers"],
         "series": [{"name": "FY 2025-26", "values": [16125624, 4611103, -250000]}, {"name": "FY 2026-27", "values": [17890809, 4911771, None]}],
         "summary": "Written by hand, and ignored."}
RANKED = {"format": "number", "labels": ["Marin IJ", "Point Reyes Light", "Pacific Sun"], "series": [{"name": "Mentions", "values": [120, 85, 7]}]}
RECORDS = {"items": [{"publishedAt": "2026-12-01T10:00:00-08:00", "source": "Marin IJ"}, {"publishedAt": "2026-12-01T12:00:00-08:00", "source": "Marin IJ"},
                     {"publishedAt": "2026-12-03T09:00:00-08:00", "source": "Pacific Sun"}]}
HTML = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}"><title>Charts fixture | Marin County</title>
<link rel="stylesheet" href="/vendor/marinos/marinos.css"><script src="/vendor/marinos/marinos.js" defer></script><script src="/app/app.js" defer></script></head>
<body data-app-id="fixture">
<main id="main" class="container app-main">
  <h1>Charts fixture</h1>
  <div class="mm-stats-grid">
    <div class="chart-block" id="types-block"><marin-actions id="types-group" context="chart" for="#types-block" expand="#types-block" file-name="types"></marin-actions>
      <script type="application/json" id="types-data">{json.dumps(TYPES)}</script>
      <div data-chart data-inline="types-data" data-chart-title="Expenditure by type" data-kind="columns" data-axis="Type" data-unit="Dollars"></div></div>
    <div class="chart-block" id="ranked-block"><marin-actions id="ranked-group" context="chart" for="#ranked-block" file-name="ranked"></marin-actions>
      <script type="application/json" id="ranked-data">{json.dumps(RANKED)}</script>
      <div data-chart data-inline="ranked-data" data-chart-title="Top sources" data-kind="bars" data-table="none"></div></div>
  </div>
  <div id="later">
    <div id="line-box" data-chart data-app-name="Mentions" data-src="/app/records.json" data-records="items" data-chart-title="Mentions over time" data-kind="line" data-date="publishedAt" data-bucket="day"></div>
  </div>
  <section class="app-card" id="own-card" aria-labelledby="own-heading"><h2 id="own-heading">Own chart</h2><marin-actions id="own-group" context="chart" for="#own-card"></marin-actions><div id="own"></div></section>
  <section class="app-card" id="late-card" aria-labelledby="late-heading" hidden><h2 id="late-heading">Drawn while hidden</h2><div id="late"></div></section>
</main>
</body></html>"""
APP_JS = """window.drawOwn = (values) => marinChart(document.getElementById('own'), { title: 'Share of homes', kind: 'bars', axis: 'Place',
  labels: ['San Rafael', 'Novato'], series: [{ name: 'Owners', values, margins: [1.5, 2], texts: values.map((v) => v.toFixed(1) + '%') }] });
window.drawOwn([52.4, 61.2]).then((chart) => { window.ownChart = chart; });
marinChart(document.getElementById('late'), { title: 'Late', kind: 'columns', labels: ['A', 'B'], series: [{ name: 'N', values: [3, 4] }] });"""


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def serve(route, seen):
    path = route.request.url[len(ORIGIN):].split("?")[0]
    if path == "/app/":
        route.fulfill(status=200, content_type="text/html", body=HTML)
        return
    if path == "/app/app.js":
        route.fulfill(status=200, content_type="text/javascript", body=APP_JS)
        return
    if path == "/app/records.json":
        route.fulfill(status=200, content_type="application/json", body=json.dumps(RECORDS))
        return
    if path == "/app/marin.yml":
        route.fulfill(status=200, content_type="text/yaml", body="project:\n  status: alpha\n")
        return
    seen.append(path)
    mapping = {f"/vendor/marinos/{name}": ROOT / "dist" / name for name in ("marinos.css", "marinos.js", "marincharts.js")}
    mapping["/axe.min.js"] = Path(AXE)
    target = mapping.get(path)
    if target is None and path.startswith("/vendor/fonts/"):
        target = ROOT / "fonts" / path[len("/vendor/fonts/"):]
    if target is not None and target.is_file():
        route.fulfill(status=200, content_type=mimetypes.guess_type(str(target))[0] or "application/octet-stream", body=target.read_bytes())
    else:
        route.fulfill(status=404, body="")


def handler(seen):
    # One argument only: Playwright passes the request too to a handler that takes two.
    return lambda route: serve(route, seen)


def axe(page, where):
    page.add_script_tag(url=f"{ORIGIN}/axe.min.js")  # served from the page's own address: the policy allows no inline script
    found = page.evaluate("axe.run(document.querySelector('main'), { runOnly: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] })")["violations"]
    require(not found, f"axe-core ({where}): {[(v['id'], [n['target'] for n in v['nodes']][:3]) for v in found]}")


def table(page, box):
    return page.eval_on_selector(f"{box} .marin-chart table", "t => [...t.rows].map((r) => [...r.cells].map((c) => c.textContent))")


def load(page):
    page.goto(PAGE)
    page.wait_for_selector("#types-block .marin-chart svg rect.marin-chart__mark")
    page.wait_for_selector("#ranked-block .marin-chart svg rect.marin-chart__mark")
    page.wait_for_function("() => window.ownChart")


def menu(page, group, kind):
    return page.eval_on_selector_all(f"#{group} [data-marin-action={kind}] + .menu-panel button", "els => els.map(e => e.textContent)")


def run(page, scheme, seen, violations):
    load(page)
    require(seen.count("/vendor/marinos/marincharts.js") == 1, f"marincharts.js loads once: {seen}")
    require(not any("chart.min" in path for path in seen), "No chart library is fetched")
    inside = page.eval_on_selector("#types-group", "g => g.parentElement.matches('#types-block .app-card') && g.previousElementSibling.tagName")
    require(inside == "H3", f"The chart's buttons are in its card, under the heading: {inside}")
    # Values match the data: the table holds every label and value, missing values say so.
    require(table(page, "#types-block") == [
        ["Type", "FY 2025-26", "FY 2026-27"],
        ["Salaries and Benefits", "$16,125,624", "$17,890,809"],
        ["Services and Supplies", "$4,611,103", "$4,911,771"],
        ["Transfers", "−$250,000", "No data"]], f"The Data table: {table(page, '#types-block')}")
    require(page.locator("#types-block rect.marin-chart__mark").count() == 5 + 2, "Five columns (one missing) and two legend swatches")
    label = page.get_attribute("#types-block svg[role=img]", "aria-label")
    require(label == "Expenditure by type", f"The chart's name is its title: {label}")
    sentence = page.locator("#types-block .marin-chart__summary")
    said = "FY 2025-26 totals $20,486,727; FY 2026-27 totals $22,802,580."
    require(sentence.is_visible() and sentence.inner_text() == said, f"The sentence under the title is made from the numbers, not given: {sentence.inner_text()}")
    described = page.eval_on_selector("#types-block svg[role=img]", "s => document.getElementById(s.getAttribute('aria-describedby')).textContent")
    require(described == said, "The chart is described by that sentence")
    require("Dollars" in page.eval_on_selector_all("#types-block svg text", "els => els.map((e) => e.textContent)"), "The unit is shown on the axis")
    # The Data table: closed, sorts by number, opens to print.
    data = page.locator("#types-block details.marin-chart__data")
    require(data.is_visible() and not data.evaluate("d => d.open") and data.locator("summary").inner_text() == "Data table", "A closed Data table is under the chart")
    require(page.locator("#ranked-block details.marin-chart__data").is_hidden(), 'data-table="none" leaves it out')
    data.locator("summary").click()
    require(data.locator("table").is_visible(), "The Data table opens")
    sorted_by = []
    for _ in range(2):
        data.locator("th button.sort-button").nth(1).click()
        sorted_by.append([r[0] for r in table(page, "#types-block")[1:]])
    require(sorted(sorted_by) == [["Salaries and Benefits", "Services and Supplies", "Transfers"], ["Transfers", "Services and Supplies", "Salaries and Benefits"]], f"The table sorts by number, both ways: {sorted_by}")
    data.locator("summary").click()
    page.evaluate("window.dispatchEvent(new Event('beforeprint')); true")
    require(data.evaluate("d => d.open"), "It opens for printing")
    page.evaluate("window.dispatchEvent(new Event('afterprint')); true")
    require(not data.evaluate("d => d.open"), "and closes after")
    words = page.eval_on_selector_all("#ranked-block svg text", "els => els.map((e) => e.textContent)")
    require(all(w in words for w in ["Marin IJ", "Point Reyes Light", "120", "85", "7"]), f"Bars show their names and values: {words}")
    bars = page.eval_on_selector_all("#ranked-block rect.marin-chart__mark", "els => els.map((e) => +e.getAttribute('width'))")
    require(bars[0] > bars[1] > bars[2] > 0 and abs(bars[0] / bars[1] - 120 / 85) < 0.02, f"Bar lengths follow the values: {bars}")
    require(page.locator("#ranked-block .marin-chart__plot[tabindex='0']").count() == 1, "Every chart has a readout, bars too")
    # Own chart: margins and value labels, and calling again redraws the same chart.
    require(menu(page, "own-group", "download") == ["PNG", "SVG", "CSV", "JSON"], f"Buttons set up before an app's chart is drawn offer its formats: {menu(page, 'own-group', 'download')}")
    require(table(page, "#own")[1] == ["San Rafael", "52.4% (± 1.5)"], f"Margins in the table: {table(page, '#own')}")
    first = page.evaluate("document.querySelector('#own .marin-chart') === window.ownChart.element")
    page.evaluate("Promise.resolve(window.drawOwn([40, 45])).then((c) => { window.second = c; })")
    page.wait_for_function("() => window.second")
    require(first and page.evaluate("window.second === window.ownChart"), "marinChart again redraws the same chart")
    require(table(page, "#own")[2] == ["Novato", "45.0% (± 2)"], "The table is refilled on every redraw")
    bar = page.locator("#own rect.marin-chart__mark").first
    bar.scroll_into_view_if_needed()
    bar.hover()
    own_readout = page.locator("#own .marin-chart__readout")
    words = own_readout.inner_text()
    require(own_readout.is_visible() and "San Rafael" in words and "1 of 2" in words and "40.0% (± 1.5)" in words, f"Hovering a bar shows its value, margin and place: {words}")
    page.keyboard.press("Escape")
    page.mouse.move(0, 0)

    # The records chart, and a chart drawn while hidden is drawn at its real width once shown.
    page.wait_for_selector("#line-box svg path.marin-chart__line")
    require(table(page, "#line-box") == [["Date", "Mentions"], ["Dec 1", "2"], ["Dec 2", "0"], ["Dec 3", "1"]], f"Records chart: {table(page, '#line-box')}")
    require(page.locator("#late svg rect.marin-chart__mark").count() == 0, "A hidden chart is not drawn")
    page.evaluate("document.getElementById('late-card').hidden = false")
    page.wait_for_selector("#late svg rect.marin-chart__mark")
    require(page.eval_on_selector("#late svg", "s => s.getBoundingClientRect().width") > 200, "Drawn at its real width once shown")

    # Readout: one tab stop, arrow keys, Escape; a pointer too.
    plot = page.locator("#types-block .marin-chart__plot")
    require(plot.get_attribute("tabindex") == "0" and plot.get_attribute("role") == "group", "A chart with a readout is one tab stop")
    plot.focus()
    outline = plot.evaluate("e => getComputedStyle(e).outlineWidth")
    require(outline == "3px", f"Focus outline is thick: {outline}")
    page.keyboard.press("ArrowRight")
    readout = page.locator("#types-block .marin-chart__readout")
    require(readout.is_visible() and "Salaries and Benefits" in readout.inner_text() and "FY 2026-27: $17,890,809" in readout.inner_text() and "1 of 3" in readout.inner_text(), f"Arrow keys read a label and where it is: {readout.inner_text()}")
    page.keyboard.press("End")
    live = page.locator("#types-block .marin-chart [aria-live]:not(.sort-status)").inner_text()
    require(live.startswith("Transfers, 3 of 3.") and "No data" in live, f"The readout is spoken: {live}")
    page.keyboard.press("Escape")
    require(not readout.is_visible(), "Escape closes the readout")
    page.locator("#line-box svg").scroll_into_view_if_needed()
    box = page.locator("#line-box svg").bounding_box()
    page.mouse.move(box["x"] + box["width"] - 3, box["y"] + box["height"] / 2)
    line_readout = page.locator("#line-box .marin-chart__readout")
    require(line_readout.is_visible() and "Dec 3" in line_readout.inner_text(), "A pointer opens the readout")
    require("3 of 3" in line_readout.inner_text() and "up 1 from Dec 2" in line_readout.inner_text(), f"A line's readout gives the change from the day before: {line_readout.inner_text()}")
    page.mouse.move(box["x"] + box["width"] - 30, box["y"] + box["height"] / 2)
    require(line_readout.is_visible(), "Moving within the chart keeps it")
    page.keyboard.press("Escape")
    require(not line_readout.is_visible(), "Escape closes a pointer's readout too")
    page.mouse.move(0, 0)

    # Colors: the series token for this scheme; high contrast below.
    fill = page.eval_on_selector("#ranked-block rect.marin-chart__mark", "e => e.getAttribute('fill')")
    require(fill.lower() == ("#8fcaff" if scheme == "dark" else "#0777cf"), f"Series 1 is a real color, so a saved SVG keeps it ({scheme}): {fill}")
    palette = {"light": ["#0777cf", "#000000", "#a2662b"], "dark": ["#8fcaff", "#e5b53b", "#6f6f6f"]}[scheme]
    fills = page.eval_on_selector_all("#types-block rect.marin-chart__mark", "els => [...new Set(els.map((e) => e.getAttribute('fill').toLowerCase()))]")
    require(fills == palette[:2], f"Series are County palette colors, solid, no texture fills ({scheme}): {fills}")
    named = page.eval_on_selector_all("#types-block text.marin-chart__text-text", "els => els.map((e) => e.textContent)")
    require(named.count("FY 2025-26") == 2, f"The first group of columns names its series under each column, beside the legend: {named}")
    ends = page.eval_on_selector_all("#own text", "els => els.map((e) => e.textContent)")
    require(not any(t.startswith("Owners: ") for t in ends), f"A single series needs no series name on its bars: {ends}")

    # Copy and Download.
    require(menu(page, "types-group", "copy") == ["Image", "Text", "Markdown", "JSON"], f"Copy formats: {menu(page, 'types-group', 'copy')}")
    require(menu(page, "types-group", "download") == ["PNG", "SVG", "CSV", "JSON"], f"Download formats: {menu(page, 'types-group', 'download')}")
    files = {}
    for fmt in ("csv", "svg", "png", "json"):
        page.click("#types-group [data-marin-action=download]")
        with page.expect_download() as info:
            page.click(f"#types-group [data-marin-action=download] + .menu-panel button[data-format={fmt}]")
        files[fmt] = Path(info.value.path()).read_bytes()
    csv = files["csv"].decode("utf-8-sig").splitlines()
    require(csv == ["Type,FY 2025-26,FY 2026-27", "Salaries and Benefits,16125624,17890809", "Services and Supplies,4611103,4911771", "Transfers,-250000,"], f"CSV: {csv}")
    svg = files["svg"].decode()
    require(svg.startswith("<svg") and 'xmlns="http://www.w3.org/2000/svg"' in svg and "Expenditure by type" in svg and "<script" not in svg, "SVG file stands alone, with its title")
    require(files["png"][:8] == b"\x89PNG\r\n\x1a\n" and len(files["png"]) > 2000, "PNG is a picture")
    require(json.loads(files["json"])[0] == {"Type": "Salaries and Benefits", "FY 2025-26": "16125624", "FY 2026-27": "17890809"}, "JSON rows")
    page.evaluate("navigator.clipboard.writeText = (t) => { window.copiedText = t; return Promise.resolve(); }; true")
    page.click("#types-group [data-marin-action=copy]")
    page.click("#types-group [data-marin-action=copy] + .menu-panel button[data-format=markdown]")
    page.wait_for_function("() => window.copiedText")
    copied = page.evaluate("window.copiedText")
    require("| Type | FY 2025-26 | FY 2026-27 |" in copied and "| Transfers | -250000 |  |" in copied and "Salaries and Benefits $16" not in copied, f"Markdown is the title and the table, not the chart's words: {copied}")
    page.evaluate("window.copiedImage = null; navigator.clipboard.write = (items) => { window.copiedImage = items.length; return Promise.resolve(); }; true")
    page.click("#types-group [data-marin-action=copy]")
    page.click("#types-group [data-marin-action=copy] + .menu-panel button[data-format=image]")
    page.wait_for_function("() => window.copiedImage === 1")

    axe(page, f"charts, {scheme}")

    # Wider letter and word spacing (WCAG 1.4.12): the charts are drawn again and every word stays inside its chart.
    before = page.eval_on_selector("#ranked-block svg text", "t => t.getBoundingClientRect().width")
    page.evaluate("Object.assign(document.documentElement.style, { letterSpacing: '0.12em', wordSpacing: '0.16em', lineHeight: '1.5' })")
    page.wait_for_function(f"() => document.querySelector('#ranked-block svg text').getBoundingClientRect().width !== {before}")
    page.wait_for_timeout(200)
    outside = page.evaluate("""() => [...document.querySelectorAll('.marin-chart svg text')].filter((t) => {
      const r = t.getBoundingClientRect(), c = t.closest('.marin-chart').getBoundingClientRect();
      return r.width && (r.left < c.left - 1 || r.right > c.right + 1);
    }).map((t) => t.textContent)""")
    require(not outside, f"With wider text spacing, every word stays inside its chart: {outside}")
    page.evaluate("Object.assign(document.documentElement.style, { letterSpacing: '', wordSpacing: '', lineHeight: '' })")

    # 320 px wide with 200% text: nothing scrolls sideways, every chart fits, and it was drawn again for the new size.
    before = page.eval_on_selector("#ranked-block svg", "s => s.getAttribute('width')")
    page.set_viewport_size({"width": 320, "height": 800})
    page.evaluate("document.documentElement.style.fontSize = '200%'")
    page.wait_for_function(f"() => document.querySelector('#ranked-block svg').getAttribute('width') !== '{before}'")
    page.wait_for_timeout(200)
    wide = page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]")
    require(wide[0] <= wide[1], f"No sideways scroll at 320 px and 200% text: {wide}")
    sizes = page.eval_on_selector_all(".marin-chart svg", "els => els.map((s) => [s.getBoundingClientRect().right, s.closest('.marin-chart').getBoundingClientRect().right])")
    require(all(right <= limit + 1 for right, limit in sizes), f"Every chart fits its card: {sizes}")
    names = page.eval_on_selector_all("#types-block svg text", "els => els.map((e) => e.textContent).join(' ')")
    require("Salaries" in names and "Benefits" in names, "Long names wrap, never cut")
    require(not violations, f"No content security policy violations: {violations}")


def forced(browser, seen):
    context = browser.new_context(forced_colors="active", viewport={"width": 1000, "height": 800})
    context.route(f"{ORIGIN}/**", handler(seen))
    page = context.new_page()
    load(page)
    read_canvas = "(() => { const p = document.createElement('p'); p.style.color = 'CanvasText'; document.body.append(p); const c = getComputedStyle(p).color; p.remove(); return c; })()"
    # Chromium can report no color for a moment after the page loads in this mode, for the system color as well as the
    # chart's; read both again until they settle, then check them.
    try:
        page.wait_for_function("() => { const c = " + read_canvas + "; return c && ['rect.marin-chart__mark', 'text.marin-chart__text-text'].every((s) => getComputedStyle(document.querySelector('#ranked-block ' + s)).fill === c); }", timeout=5000)
    except Exception:
        pass
    canvas_text = page.evaluate(read_canvas)
    fill = page.eval_on_selector("#ranked-block rect.marin-chart__mark", "e => getComputedStyle(e).fill")
    text = page.eval_on_selector("#ranked-block text.marin-chart__text-text", "e => getComputedStyle(e).fill")
    require(fill == canvas_text and text == canvas_text, f"High contrast: marks and words take the system text color ({fill}, {text}, {canvas_text})")
    context.close()


def main():
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for scheme in ("light", "dark"):
            seen, violations = [], []
            context = browser.new_context(color_scheme=scheme, viewport={"width": 1100, "height": 900}, accept_downloads=True)
            context.grant_permissions(["clipboard-read", "clipboard-write"], origin=ORIGIN)
            context.route(f"{ORIGIN}/**", handler(seen))
            page = context.new_page()
            page.on("console", lambda msg: msg.type == "error" and errors.append(msg.text))
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.expose_function("cspViolation", lambda detail: violations.append(detail))
            page.add_init_script("document.addEventListener('securitypolicyviolation', (e) => window.cspViolation(e.violatedDirective + ' ' + e.blockedURI))")
            run(page, scheme, seen, violations)
            context.close()
        forced(browser, [])
        browser.close()
    real = [e for e in errors if "favicon" not in e and "404" not in e and "catalog" not in e.lower() and "Failed to load resource" not in e]
    require(not real, f"No page errors: {real}")
    print("PASS: charts (light, dark, high contrast)")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
