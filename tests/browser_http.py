#!/usr/bin/env python3
"""Separate real-HTTP app integration check. Requires a browser allowed to reach localhost."""
from __future__ import annotations
import argparse
import contextlib
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import shutil
import sys
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from assets import require
from install import install
from browser_smoke import launch_browser, platform_fonts


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font-source", type=Path)
    args = parser.parse_args()
    version = (ROOT / "SHELL_VERSION").read_text(encoding="utf-8").strip()
    with tempfile.TemporaryDirectory(prefix="marinos-http-") as temp:
        webroot = Path(temp)
        app = webroot / "test-app"
        app.mkdir()
        (app / "marin.yml").write_text(f"schema: 1\nproject:\n  audience: public\nplatform:\n  shell: {version}\n", encoding="utf-8")
        install(app, args.font_source)
        shutil.copytree(ROOT / "demo", app / "demo")
        shutil.copy2(ROOT / "security.json", app / "security.json")
        html = (ROOT / "index.html").read_text().replace('href="dist/', 'href="vendor/marinos/').replace('src="dist/', 'src="vendor/marinos/')
        (app / "index.html").write_text(html)
        # A page one folder down, with body[data-app-root], reads the app's marin.yml from the app root.
        (app / "inner").mkdir()
        inner = (html.replace('href="vendor/', 'href="../vendor/').replace('src="vendor/', 'src="../vendor/').replace('href="demo/', 'href="../demo/').replace('src="demo/', 'src="../demo/').replace('catalog-url="demo/', 'catalog-url="../demo/').replace('security-src="security.json"', 'security-src="../security.json"')
                 .replace("<body>", '<body data-app-root="../">', 1))
        (app / "inner" / "index.html").write_text(inner)
        handler = functools.partial(QuietHandler, directory=str(webroot))
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as pw:
                browser = launch_browser(pw)
                try:
                    page = browser.new_page(viewport={"width":1440,"height":1000})
                    errors, failures, font_responses = [], [], []
                    page.on("pageerror", lambda e: errors.append(str(e)))
                    page.on("requestfailed", lambda r: failures.append(r.url))
                    page.on("response", lambda r: font_responses.append((r.url, r.status)) if r.request.resource_type == "font" else None)
                    # Data/API calls are fixtures. All HTML, CSS, JS and fonts really load over local HTTP.
                    page.route("**/data/updates/*.json", lambda route: route.fulfill(status=200,
                        content_type="application/json", headers={"Access-Control-Allow-Origin":"*"}, body='{"updates":[]}'))
                    base = f"http://127.0.0.1:{server.server_port}/test-app/"
                    page.goto(base, wait_until="networkidle")
                    page.wait_for_function("version => window.MarinAppShell?.version === version", arg=version)
                    page.evaluate("document.fonts.ready")
                    for suffix in ("Jost-wght.ttf", "OpenSans-VariableFont_wdth,wght.woff2"):
                        require(any(suffix in url and status == 200 for url, status in font_responses), f"Local font not served: {suffix}")
                    for selector, family in ((".app-title","Jost"),(".demo-lede","Open Sans")):
                        fonts = platform_fonts(page,selector)
                        require(any(f["isCustomFont"] and f["glyphCount"] > 0 and family.replace(" ","").lower() in f["familyName"].replace(" ","").lower() for f in fonts),
                                f"Actual rendered font mismatch: {selector}: {fonts}")
                    page.locator(".app-footer__nav a[href='#about']").click()
                    page.wait_for_function("() => { const about = document.getElementById('about'); return Boolean(about) && !about.hidden; }")  # the section is built after the click, so it may not exist yet
                    page.evaluate("window.__homeNavigationProbe = true")
                    page.locator(".app-title__link").click()
                    page.wait_for_url(base)
                    page.wait_for_function("Boolean(window.MarinAppShell) && !document.getElementById('start').hidden")
                    require(page.evaluate("window.__homeNavigationProbe === undefined"), "Application name did not do a full home navigation")
                    # A page below the home page finds marin.yml at the app root (no 404) and shows the audience from it on the Security tab.
                    missing = []
                    page.on("response", lambda r: missing.append(r.url) if r.status >= 400 and r.url.endswith("marin.yml") else None)
                    page.goto(base + "inner/#security", wait_until="networkidle")
                    page.wait_for_function("() => document.getElementById('security') && document.getElementById('security').textContent.includes('Last reviewed')")
                    page.wait_for_function("() => document.getElementById('security').textContent.includes('Built for')")
                    require(not missing, f"marin.yml was not found from a page below the home page: {missing}")
                    require(page.locator(".app-title__link").first.get_attribute("href") == "../", f"The app name on a page below home did not link to the app root: {page.locator('.app-title__link').first.get_attribute('href')}")
                    require("Built for: The public" in page.inner_text("#security"), f"The Security tab did not use the audience in marin.yml: {page.inner_text('#security')[:300]}")
                    require(not errors and not failures, f"HTTP errors: {errors}; failed requests: {failures}")
                    print("browser_http.py: PASS (local HTTP assets/fonts, project subpath, full app-name-to-home navigation, marin.yml from the app root)")
                finally:
                    browser.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)


if __name__ == "__main__":
    main()
