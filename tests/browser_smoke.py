#!/usr/bin/env python3
"""In-memory browser fixture. Real pinned fonts; no claim of HTTP/deployment coverage."""
from __future__ import annotations
import argparse
import base64
import json
import re
import shutil
import sys
from pathlib import Path

from playwright.sync_api import Page, sync_playwright
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from assets import FONT_PATHS, SVG_ATTRIBUTES, require, resolve_fonts
from build import adapt_brand, icons, verify_distribution

ICON = (ROOT / "vendor/icons/lucide/layout-grid.svg").read_text().strip()
HTML = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Shell fixture</title></head><body>
<marin-os-banner catalog-url="catalog.json"></marin-os-banner>
<marin-app-header app-id="test-app" app-name="Test App" app-description="Test description">
<template data-icon>__ICON__</template>
<template data-navigation><a href="#about">About</a></template></marin-app-header>
<main id="main" class="container app-main">
<section id="start" data-tab-section="start"><h2 id="heading-sample">Start</h2>
<p id="body-sample">Ordinary interface copy.</p><label for="test-input">Test input</label><input id="test-input">
<button type="button" id="body-button">Test button</button>
<div class="app-card__icon">__LEGACY_ICON__</div>
<aside class="toc" aria-label="On this page"><h2>On this page</h2><ul><li><a href="#heading-sample">Start</a></li></ul></aside></section>
<marin-app-info app-name="Test App" repo="test-app" security-src="security.json">
<template data-about><p>Custom About content.</p></template>
<template data-accessibility><p>Custom accessibility content.</p></template></marin-app-info>
</main><marin-app-footer app-name="Test App"></marin-app-footer>
<div hidden id="footer-contract-fixtures">
<marin-app-footer id="custom-footer" app-name="MarinOS" hide-platform-link>
<template data-footer-links>
<a href="#data">Data</a><a href="#status">Status</a><a href="#projects">Projects</a>
<a href="#about">Duplicate About</a><a href="#projects">Duplicate Projects</a>
<span>Ignored non-link</span>
</template></marin-app-footer>
<marin-app-footer id="nested-footer" app-name="Nested Page" app-url="../"></marin-app-footer>
<marin-app-footer id="own-feedback" app-name="Own Form" feedback-url="https://example.test/own-form"></marin-app-footer>
<marin-app-footer id="blank-feedback" app-name="Blank Form" feedback-url="   "></marin-app-footer>
<marin-app-footer id="bad-feedback" app-name="Bad Form" feedback-url="javascript:alert(1)"></marin-app-footer>
<marin-app-footer id="http-feedback" app-name="Plain Http" feedback-url="http://example.test/form"></marin-app-footer>
</div>
</body></html>'''


def launch_browser(pw):
    """On Linux, run without a sandbox: a system Chromium if there is one, or else the one Playwright installs (as in
    Playwright's container on GitHub). Anywhere else, use Playwright's own Chromium: pointing Playwright at a system browser
    with those flags stalls on a Mac (no error, the page never loads)."""
    if sys.platform.startswith("linux"):
        path = shutil.which("chromium") or shutil.which("chromium-browser") or shutil.which("google-chrome")
        return pw.chromium.launch(executable_path=path, headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"])
    return pw.chromium.launch(headless=True)


def font_css(page: Page, css: str, fonts: dict[str, Path]) -> str:
    payload = [base64.b64encode(fonts[p].read_bytes()).decode("ascii") for p in FONT_PATHS[:2]]
    urls = page.evaluate('''values => values.map(value => {
      const bytes = Uint8Array.from(atob(value), c => c.charCodeAt(0));
      return URL.createObjectURL(new Blob([bytes]));
    })''', payload)
    # Deliberate test-only URL substitution. Production URL contracts are checked separately.
    for relative, url in zip(("../fonts/Jost-wght.ttf", "../fonts/open-sans/OpenSans-VariableFont_wdth,wght.woff2"), urls):
        css = css.replace(relative, url)
    return css


def platform_fonts(page: Page, selector: str) -> list[dict]:
    client = page.context.new_cdp_session(page)
    try:
        client.send("DOM.enable")
        client.send("CSS.enable")
        node = client.send("DOM.getDocument")["root"]["nodeId"]
        selected = client.send("DOM.querySelector", {"nodeId": node, "selector": selector})["nodeId"]
        return client.send("CSS.getPlatformFontsForNode", {"nodeId": selected})["fonts"]
    finally:
        client.detach()


def check_fonts(page: Page) -> None:
    page.evaluate('''async () => {
      await document.fonts.load('16px "Open Sans"');
      await document.fonts.load('600 24px "Jost"');
      await document.fonts.ready;
    }''')
    for selector, expected in (("#body-sample", "Open Sans"), (".app-title", "Jost"),
                               ("#heading-sample", "Jost"), ("#body-button", "Open Sans"),
                               ("#test-input", "Open Sans"), (".marinos-menu__toggle", "Open Sans"),
                               (".app-footer__nav a", "Open Sans")):
        family = page.locator(selector).first.evaluate("el => getComputedStyle(el).fontFamily")
        require(family.split(",")[0].strip(' "') == expected, f"Wrong computed font on {selector}: {family}")
    for selector, expected in (("#body-sample", "Open Sans"), (".app-title", "Jost"), ("#body-button", "Open Sans")):
        rendered = platform_fonts(page, selector)
        require(any(f["isCustomFont"] and f["glyphCount"] > 0 and expected.replace(" ", "").lower() in f["familyName"].replace(" ", "").lower() for f in rendered),
                f"Required font did not actually render on {selector}: {rendered}")
    faces = page.evaluate("Array.from(document.fonts).map(f => ({family:f.family,status:f.status}))")
    require(all(any(f["family"].strip('"') == name and f["status"] == "loaded" for f in faces) for name in ("Open Sans", "Jost")),
            f"Fonts did not decode: {faces}")


def prepare(page: Page, fonts: dict[str, Path], legacy: bool = False) -> list[str]:
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    legacy_icon = re.sub(r'<svg[^>]*>', '<svg viewBox="0 0 24 24">', ICON, count=1)
    page.set_content(HTML.replace("__ICON__", legacy_icon if legacy else ICON).replace("__LEGACY_ICON__", legacy_icon))
    page.add_style_tag(content=font_css(page, (ROOT / "dist/marinos.css").read_text(), fonts))
    catalog = [{"id":"test-app", "name":"Test App", "url":"https://example.test/test-app/", "status":"beta", "icon":{"viewBox":"0 0 24 24", "markup":icons(ROOT)["layout-grid"]}},
               {"id":"another-app", "name":"Another App", "url":"https://example.test/other/", "status":"alpha", "icon":{"viewBox":"0 0 24 24", "markup":icons(ROOT)["layout-grid"]}},
               {"id":"live-app", "name":"Live App", "url":"https://example.test/live/", "status":"live"},
               {"id":"invalid-app", "name":"Invalid App", "url":"https://example.test/invalid/", "status":"active"},
               {"id":"untrusted", "name":"Untrusted icon", "url":"https://example.test/untrusted/", "status":"beta", "icon":{"viewBox":"0 0 24 24", "markup":'<script>window.badIcon=true</script><path d="M0 0" onload="window.badIcon=true"/>'}}]
    security = json.loads((ROOT / "security.json").read_text())
    # The day's saved updates file, given out of order, plus one with no merge date: it is not listed.
    commits = [{"number": n, "url": f"https://github.com/marincountygov/test/pull/{n}", "title": f"Change number {n}", "mergedAt": f"2026-10-{n:02d}T12:00:00Z",
                "body": "## Updates\n\n- First point.\n- Second point.\n\n<!-- note -->"} for n in range(1, 24)]
    commits.reverse()
    commits.insert(5, commits.pop(0))
    commits += [{"number": 98, "url": "https://github.com/marincountygov/test/pull/98", "title": "No merge date", "mergedAt": None, "body": ""},
                {"number": 99, "url": "https://example.test/pull/99", "title": "Not a GitHub link", "mergedAt": "2026-09-01T12:00:00Z", "body": ""}]
    commits = {"repo": "marin-test", "generatedAt": "2026-10-24T12:00:00Z", "updates": commits}
    manifest = "schema: 1\nproject:\n  name: Test App\n  status: beta\n"
    page.evaluate('''([catalog, security, commits, manifest, omitManifest]) => {
      window.fetch = async input => {
        const url = String(input);
        if (url.includes('marin.yml')) {
          return new Response(omitManifest ? '' : manifest, {
            status: omitManifest ? 404 : 200,
            headers:{'Content-Type':'text/yaml'}
          });
        }
        const data = url.includes('catalog.json') ? catalog : url.includes('security.json') ? security : url.includes('/updates/') ? (window.updatesUrl = url, commits) : null;
        return new Response(JSON.stringify(data), {status: data ? 200 : 404, headers:{'Content-Type':'application/json'}});
      };
    }''', [catalog, security, commits, manifest, legacy])
    page.add_script_tag(content=(ROOT / "dist/marinos.js").read_text())
    page.wait_for_function("Boolean(window.MarinAppShell)")
    return errors


def updates_check(page: Page) -> None:
    """Updates lists merged pull requests newest first, 10 at a time, with the title linked and the points as a list."""
    cards = page.locator("#updates [data-updates-list] > article.app-card")
    require(cards.count() == 10, f"Updates should show 10 cards first, showed {cards.count()}")
    first = cards.first
    require(first.locator("h3 a").inner_text().startswith("Change number 23"), f"Updates are not newest first: {cards.locator('h3').all_text_contents()}")
    require(first.locator("h3 a").get_attribute("href") == "https://github.com/marincountygov/test/pull/23", "Updates title does not link to the pull request")
    require(re.search(r"/data/updates/[a-z0-9-]+\.json$", page.evaluate("window.updatesUrl") or ""), f"Updates did not read the data address: {page.evaluate('window.updatesUrl')}")
    require(first.locator("ul li").all_text_contents() == ["First point.", "Second point."], "Updates points are not the ## Updates list")
    button = page.locator("#updates [data-updates-more] button")
    require(button.inner_text().startswith("Show more (10 of 14 left)"), f"Updates button reads {button.inner_text()!r}")
    button.click()
    require(cards.count() == 20, "Show more did not add 10 updates")
    require(page.evaluate("document.activeElement.textContent").startswith("Change number 13"), "Show more did not move focus to the first new update")
    require(button.inner_text().startswith("Show all 24"), f"Updates button reads {button.inner_text()!r}")
    button.click()
    require(cards.count() == 24 and page.locator("#updates [data-updates-more]").count() == 0, "Show all did not list every merged update")
    require(page.locator("#updates a[href$='/pull/98']").count() == 0, "An update with no merge date is listed")
    require(page.locator("#updates a[href='https://example.test/pull/99']").count() == 0, "A link that is not on GitHub is used")
    parsed = page.evaluate("""() => [
      marinUpdatePoints("Charts copy their data too, and a …", "…report copies as Text.\\n\\n## Summary\\n\\nDescribe the change.\\n\\n- [ ] Checked."),
      marinUpdatePoints("fix: tidy the list", "The list is shorter. It loads faster.\\n\\n## Summary\\n\\nDescribe the change.\\n\\n- [ ] Keyboard tested."),
      marinUpdatePoints("Add search", "- Search finds `jobs`\\n  and courses.\\n- See [the guide](https://example.test).\\n\\nCo-Authored-By: Someone"),
      marinUpdatePoints("Add search", "Describe the change.\\n\\n- [ ] Checked."),
      marinUpdatePoints("Add search", "- One <!-- hidden --> point.\\n- Two <!-- never closed\\n- Three"),
    ]""")
    require(parsed[0] == {"title": "Charts copy their data too, and a report copies as Text.", "points": []}, f"A cut-off title is not joined: {parsed[0]}")
    require(parsed[1] == {"title": "Tidy the list", "points": ["The list is shorter.", "It loads faster."]}, f"Prose or the prefix is wrong: {parsed[1]}")
    require(parsed[2] == {"title": "Add search", "points": ["Search finds jobs and courses.", "See the guide."]}, f"Bullets are wrong: {parsed[2]}")
    require(parsed[3]["points"] == [], f"The template shows as an update: {parsed[3]}")
    require(parsed[4]["points"] == ["One point.", "Two"], f"HTML comments are not removed: {parsed[4]}")


def header_parity(page: Page, fonts: dict[str, Path]) -> None:
    properties = ["paddingTop", "paddingBottom", "marginTop", "marginBottom", "gap", "display"]
    selectors = [".app-header", ".app-header__inner", ".app-title-row", ".app-title-copy"]
    def measure(p):
        return p.evaluate('''([selectors, properties]) => Object.fromEntries(selectors.map(selector => {
          const style=getComputedStyle(document.querySelector(selector));
          return [selector,Object.fromEntries(properties.map(key=>[key,style[key]]))];
        }))''', [selectors, properties])
    current = measure(page)
    reference = page.context.new_page()
    try:
        reference.set_content("<!doctype html><html><body>" + page.locator(".app-header").evaluate("el=>el.outerHTML") + "</body></html>")
        baseline = (ROOT / "vendor/pico.min.css").read_text() + "\n" + adapt_brand((ROOT / "vendor/marin-ui/app-brand.css").read_text())
        reference.add_style_tag(content=font_css(reference, baseline, fonts))
        expected = measure(reference)
        require(current == expected, f"Header geometry differs from direct-child UI baseline: {current} != {expected}")
    finally:
        reference.close()


def run_test(source: Path | None, screenshots: Path | None) -> None:
    manifest = verify_distribution()
    fonts, label = resolve_fonts(ROOT, source)
    print(f"Browser fixture font source: {label}")
    with sync_playwright() as pw:
        browser = launch_browser(pw)
        try:
            for width, scheme in ((1440,"light"), (1440,"dark"), (390,"light"), (390,"dark"), (320,"light")):
                context = browser.new_context(viewport={"width":width,"height":900}, color_scheme=scheme)
                try:
                    page = context.new_page()
                    errors = prepare(page, fonts, legacy=width==320)
                    check_fonts(page)
                    header_parity(page, fonts)
                    require(page.evaluate("window.MarinAppShell.version") == manifest["shellVersion"], "Wrong runtime version")
                    app_label = page.locator("marin-app-info").get_attribute("app-name")
                    require(page.evaluate("window.MarinAppShell.loadingMessage()") == f"Loading {app_label}\u2026", "Loading message should name the app")
                    shell_source = (ROOT / "src/marinos.js").read_text(encoding="utf-8")
                    require(not any(old in shell_source for old in ("Loading security information", "Loading accessibility score", "Loading technology information", "Loading recent commits", "Loading latest commits")),
                            "A section still uses its own loading wording")
                    require(page.locator(".skip-link").count()==1 and page.locator("#app-status-message").count()==1, "Shared accessibility infrastructure missing")
                    require(page.locator("#start").is_visible() and page.locator("#about").is_hidden(), "Default route broken")
                    require(page.locator(".app-identity > .app-title-row").count()==1, "Identity title row missing")
                    require(page.locator(".app-title-row > .app-icon").count()==1, "Identity icon placement drift")
                    require(page.locator(".app-title .app-title__link[href='./']").count()==1, "Application name home link missing")
                    require(page.locator(".app-icon").evaluate("el=>el.closest('a')===null"), "Application icon must not be part of the home link")
                    require(page.locator(".app-subtitle").evaluate("el=>el.closest('a')===null"), "Application subtitle must not be part of the home link")
                    # A phone's header is one short row: a 32px icon, the name and the Menu button, with no description.
                    if width <= 720:
                        icon = page.locator(".app-icon").bounding_box()
                        require(round(icon["width"]) == 32 and round(icon["height"]) == 32, f"Phone header icon should be 32px: {icon}")
                        require(page.locator(".app-subtitle").count() == 1 and page.locator(".app-subtitle").is_hidden(), "Phone header must leave the description out")
                        menu = page.locator(".app-menu-toggle").bounding_box()
                        title = page.locator(".app-title").bounding_box()
                        require(abs((menu["y"] + menu["height"] / 2) - (title["y"] + title["height"] / 2)) < 20, "Phone Menu button must sit on the title's row")
                        require(menu["width"] < width / 2, "Phone Menu button must not fill the row")
                        require(page.locator(".app-header").bounding_box()["height"] <= 110, "Phone header is too tall")
                    else:
                        require(page.locator(".app-subtitle").is_visible(), "Wide header shows the description")
                    # "On this page" starts closed on a phone and opens from the keyboard; on a wide screen it is a plain open list.
                    toc_toggle = page.locator(".toc .toc__toggle")
                    toc_list = page.locator(".toc ul")
                    require(page.locator(".toc .toc__label").inner_text() == "On this page", "The list's heading keeps its words")
                    if width <= 850:
                        require(toc_toggle.is_visible() and toc_list.is_hidden(), "Phone On this page starts closed")
                        require(toc_toggle.get_attribute("aria-controls") == toc_list.get_attribute("id"), "The toggle names the list it opens")
                        require(toc_toggle.bounding_box()["height"] >= 24, "The toggle is at least 24px tall")
                        toc_toggle.focus()
                        page.keyboard.press("Enter")
                        require(toc_toggle.get_attribute("aria-expanded") == "true" and toc_list.is_visible(), "Enter opens On this page")
                        page.keyboard.press("Enter")
                        require(toc_toggle.get_attribute("aria-expanded") == "false" and toc_list.is_hidden(), "Enter closes On this page")
                    else:
                        require(toc_toggle.is_hidden() and toc_list.is_visible(), "Wide On this page is an open list with no button")
                    require(page.locator(".app-title__status[data-status='beta']").count()==1, "Current app status badge missing")
                    expected_status_source = "catalog" if width == 320 else "manifest"
                    require(page.locator(".app-title__status").get_attribute("data-marinos-status")==expected_status_source, f"Wrong local status source: expected {expected_status_source}")
                    require(page.locator(".app-title__status").get_attribute("href").endswith("/marin-os/#status"), "Current app status link is wrong")
                    require(page.locator(".marinos-banner__status[data-status='alpha']").count()==1, "MarinOS banner status badge missing")
                    if scheme == "dark":
                        alpha = page.locator(".marinos-banner__status[data-status='alpha']")
                        require(alpha.evaluate("el=>getComputedStyle(el).backgroundColor") == "rgb(229, 181, 59)", "Dark-mode Alpha background is not County gold")
                        require(alpha.evaluate("el=>getComputedStyle(el).color") == "rgb(0, 0, 0)", "Dark-mode Alpha text is not black")
                    default_footer = page.locator("marin-app-footer:not(#custom-footer):not(#nested-footer):not(#own-feedback):not(#blank-feedback):not(#bad-feedback):not(#http-feedback)")
                    MARINOS = "https://marincountygov.github.io/marin-os/"
                    # The app's links come first, About first; then one MarinOS link to the homepage on the row below.
                    require(default_footer.locator(".app-footer__inner > *").evaluate_all("els=>els.map(e=>e.className)") == ["app-footer__group","app-footer__platform"], "Footer rows are not app links, then MarinOS")
                    require(default_footer.locator(".app-footer__list a").all_text_contents() == ["About","Security","Accessibility","Tech","Updates"], "App footer links or order drift")
                    require(default_footer.locator(".app-footer__platform a").all_text_contents() == ["MarinOS"], "MarinOS footer link drift")
                    require(default_footer.locator(".app-footer__platform a").get_attribute("href") == MARINOS, "MarinOS footer link does not go to the MarinOS homepage")
                    require(default_footer.locator(".app-footer__app-name").all_text_contents() == ["Test App"], "App footer name drift")
                    require(default_footer.locator("nav").count() == 1, "Footer should have one navigation landmark")
                    require(default_footer.locator("nav").evaluate("n=>document.getElementById(n.getAttribute('aria-labelledby'))?.textContent") == "Test App", "Footer navigation is not named by the visible app name")
                    require(default_footer.locator("ul[role='list']").count() == 1, "Footer links are not a list")
                    require(default_footer.locator(".app-footer a[aria-label]").count() == 0, "A footer link's spoken name differs from its text")
                    require(default_footer.locator(".app-footer__list a").first.evaluate("el=>getComputedStyle(el).textDecorationLine") == "underline", "Footer links are not underlined")
                    require(default_footer.locator(".app-footer__platform a").evaluate("el=>getComputedStyle(el).textDecorationLine") == "underline", "MarinOS footer link is not underlined")
                    require(min(default_footer.locator(".app-footer a").evaluate_all("els=>els.map(a=>a.getBoundingClientRect().height)")) >= 44, "Footer links are shorter than 44px")
                    require(page.locator("#custom-footer .app-footer__list a").all_text_contents() == ["About","Status","Projects","Security","Accessibility","Tech","Updates","Data"], "Extra footer links are not after About with Data last")
                    require(page.locator("#custom-footer .app-footer__platform").count() == 0, "hide-platform-link did not leave out the MarinOS link")
                    require(page.locator("#custom-footer .app-footer__app-name").all_text_contents() == ["MarinOS"], "Custom footer app name drift")
                    require(page.locator("#custom-footer template[data-footer-links]").count() == 0, "Footer template remained after render")
                    require(len(set(page.locator(".app-footer__app-name").evaluate_all("els=>els.map(e=>e.id)"))) == page.locator(".app-footer__app-name").count(), "Footer name ids are not unique")
                    require(page.locator("#nested-footer .app-footer__list a").evaluate_all("els=>els.map(a=>a.getAttribute('href'))") == ["../#"+x for x in ("about","security","accessibility","tech","updates")], "app-url did not point the app links at the home page")
                    # Feedback: one link per footer, in flow, named for the app, with the default or the app's own https form.
                    DEFAULT_FORM = "https://form.asana.com/?k=qVUT83d5DBmlDiIyi-WAyQ&d=23133298259496"
                    require(page.locator("a.app-feedback").count() == 7 - 2, f"Expected a feedback link in every footer except the two invalid ones: {page.locator('a.app-feedback').count()}")
                    require(default_footer.locator("a.app-feedback").get_attribute("href") == DEFAULT_FORM, "Default feedback form drift")
                    require(default_footer.locator("a.app-feedback").inner_text().strip() == "Share your Test App feedback", "Feedback label drift")
                    require(default_footer.locator("a.app-feedback svg").get_attribute("aria-hidden") == "true", "Feedback icon is not hidden from assistive technology")
                    require(default_footer.locator("a.app-feedback").get_attribute("target") is None, "Feedback opens a new tab")
                    require(page.locator("#own-feedback a.app-feedback").get_attribute("href") == "https://example.test/own-form", "feedback-url did not override the default")
                    require(page.locator("#blank-feedback a.app-feedback").get_attribute("href") == DEFAULT_FORM, "Blank feedback-url did not use the default")
                    require(page.locator("#bad-feedback a.app-feedback").count() == 0 and page.locator("#http-feedback a.app-feedback").count() == 0, "An invalid feedback-url still drew a link")
                    require(default_footer.locator("a.app-feedback").evaluate("el=>getComputedStyle(el).position") == "static", "Feedback is fixed or sticky")
                    box = default_footer.locator("a.app-feedback").bounding_box()
                    top = default_footer.locator(".app-footer").bounding_box()["y"]
                    require(0 <= top - (box["y"] + box["height"]) < 48, "Feedback is not directly above the footer border")
                    for selector in (".app-icon svg", ".app-card__icon svg", ".marinos-banner__icon svg", ".menu-toggle__caret"):
                        svg = page.locator(selector).first
                        for key, value in SVG_ATTRIBUTES.items():
                            require(svg.get_attribute(key)==value, f"Wrong Lucide attribute {key} on {selector}")
                        require(svg.evaluate("el=>getComputedStyle(el).strokeWidth")=="2px", f"Wrong rendered stroke: {selector}")
                    # Late app-rendered legacy icons must not regress to filled black shapes.
                    page.evaluate("markup => { const x=document.createElement('div'); x.className='app-card__icon'; x.id='late-icon'; x.innerHTML=markup; document.getElementById('start').append(x); }",
                                  re.sub(r'<svg[^>]*>', '<svg viewBox="0 0 24 24">', ICON, count=1))
                    require(page.locator("#late-icon svg").evaluate("el=>getComputedStyle(el).strokeWidth")=="2px", "Late legacy icon fallback failed")
                    require(page.locator("#late-icon svg").evaluate("el=>getComputedStyle(el).fill")=="none", "Late legacy icon filled unexpectedly")
                    require(page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), f"Horizontal overflow at {width}")
                    # Each standards link appears once, so scanners do not report a redundant link.
                    for route in ("security", "accessibility"):
                        page.evaluate(f"location.hash = '#{route}'")
                        page.wait_for_timeout(200)
                    sec = page.locator("#security a[href$='security.txt']").count()
                    wcag = page.locator("#accessibility a[href*='WCAG22']").count()
                    require(sec <= 1 and wcag == 1, f"Repeated standards links: security.txt x{sec}, WCAG x{wcag}")
                    page.evaluate("location.hash = ''")
                    page.wait_for_timeout(100)
                    # Feedback does not follow the reader: its place on the page is the same at the top and the bottom.
                    page.evaluate("document.getElementById('start').style.minHeight = '2400px'; window.scrollTo(0, 0)")
                    page.wait_for_timeout(100)
                    fb = default_footer.locator("a.app-feedback")
                    y0 = fb.evaluate("el=>el.getBoundingClientRect().top + scrollY")
                    page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
                    page.wait_for_timeout(100)
                    require(abs(fb.evaluate("el=>el.getBoundingClientRect().top + scrollY") - y0) < 2, "Feedback moves with the scroll")
                    fb.focus()
                    require(fb.evaluate("el=>getComputedStyle(el).outlineStyle") != "none", "Feedback focus is invisible")
                    # Put keyboard navigation back at the start of the page for the checks below.
                    page.evaluate("document.activeElement.blur(); document.body.setAttribute('tabindex','-1'); document.body.focus(); document.body.removeAttribute('tabindex')")
                    page.evaluate("document.getElementById('start').style.minHeight = ''; window.scrollTo(0, 0)")
                    page.wait_for_timeout(150)
                    # Keyboard focus remains visible on the application-name home link.
                    page.keyboard.press("Tab"); page.keyboard.press("Tab"); page.keyboard.press("Tab")
                    require(page.locator(".app-title__link").evaluate("el=>el===document.activeElement"), "Application name is not the third keyboard stop")
                    require(page.locator(".app-title__link").evaluate("el=>getComputedStyle(el).outlineStyle") != "none", "Application name focus is invisible")
                    if width < 721:
                        require(page.locator("#app-nav").is_hidden(), "Mobile menu should be collapsed")
                        page.locator("#menu-toggle").click()
                        require(page.locator("#app-nav").is_visible(), "Mobile menu failed to open")
                        page.keyboard.press("Escape")
                        require(page.locator("#app-nav").is_hidden(), "Escape failed to close mobile menu")
                    for route in ("about","security","accessibility","tech","updates"):
                        default_footer.locator(f".app-footer__nav a[href='#{route}']").click()
                        page.wait_for_function("id=>!document.getElementById(id).hidden",arg=route)
                        page.wait_for_function("id=>document.getElementById(id).contains(document.activeElement)",arg=route)
                        require(default_footer.locator(f".app-footer__nav a[href='#{route}']").get_attribute("aria-current") == "location", f"Footer link for the open {route} section is not marked")
                        require(default_footer.locator(".app-footer__nav a[aria-current]").count() == 1, "More than one footer link is marked")
                    card = page.locator("#updates article.app-card").first
                    card.locator("marin-actions [data-marin-action]").first.wait_for()
                    require(card.locator("marin-actions [data-marin-action]").evaluate_all("els=>els.map(el=>el.dataset.marinAction)") == ["copy", "share"], "Updates card should have Copy then Share")
                    for action in ("copy", "share"):
                        svg = card.locator(f"[data-marin-action='{action}'] svg").first
                        require(svg.evaluate("el=>getComputedStyle(el).strokeWidth")=="2px", f"Updates {action} icon is not Lucide stroke 2")
                        require(svg.get_attribute("fill")=="none", f"Updates {action} icon fill incorrect")
                    updates_check(page)
                    page.locator(".marinos-menu__toggle").click()
                    page.get_by_text("Another App",exact=True).wait_for()
                    require(page.locator("#marinos-menu-panel .marinos-menu__status[data-status='alpha']").count()==1, "Alpha menu status missing")
                    require(page.locator("#marinos-menu-panel .marinos-menu__status[data-status='beta']").count()==2, "Beta menu statuses missing")
                    require(page.locator("#marinos-menu-panel .marinos-menu__status[data-status='live']").count()==1, "Live menu status missing")
                    require(page.locator("#marinos-menu-panel a[href='https://example.test/invalid/'] .marinos-menu__status").count()==0, "Invalid status should be omitted")
                    require(page.locator("#marinos-menu-panel .marinos-menu__name").count()==5, "Menu names are not wrapped consistently")
                    require(page.locator("#marinos-menu-panel script, #marinos-menu-panel [onload]").count()==0, "Catalog sanitizer regression")
                    require(page.evaluate("!window.badIcon"), "Untrusted catalog script executed")
                    page.keyboard.press("Escape")
                    require(page.locator("#marinos-menu-panel").is_hidden(), "Catalog Escape regression")
                    if screenshots:
                        screenshots.mkdir(parents=True, exist_ok=True)
                        default_footer.locator(".app-footer__nav a[href='#about']").click()
                        page.wait_for_function("!document.getElementById('about').hidden")
                        page.screenshot(path=str(screenshots / f"{width}-{scheme}.png"),full_page=True)
                    require(not errors, f"Uncaught browser errors: {errors}")
                    print(f"  PASS: {width}px {scheme}; rendered fonts, geometry, icons, routing, menus, focus")
                finally:
                    context.close()
        finally:
            browser.close()


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font-source",type=Path)
    parser.add_argument("--screenshots",type=Path)
    args=parser.parse_args()
    run_test(args.font_source,args.screenshots)
    print("browser_smoke.py: PASS (in-memory fixtures; HTTP loading/navigation not exercised)")
