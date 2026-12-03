#!/usr/bin/env python3
"""Unit test of scripts/audit-header.py: what it lists and what it lets through."""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("audit_header", Path(__file__).resolve().parents[1] / "scripts/audit-header.py")
audit_header = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_header)

HOME = '<html><head><title>A | Marin County</title></head><body><script src="vendor/marinos/marinos.js"></script><marin-app-header app-name="A"></marin-app-header><main id="main"></main></body></html>'
INNER = '<html><body data-app-root="../"><script src="../marinos.js"></script><marin-app-header app-name="A"></marin-app-header><main></main></body></html>'


class AuditHeaderTests(unittest.TestCase):
    def audit(self, files: dict) -> list:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name, text in files.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text)
            return audit_header.audit(root)

    def test_the_shared_header_passes(self):
        self.assertEqual(self.audit({"index.html": HOME, "places/x.html": INNER}), [])

    def test_the_home_page_tab_title_ends_in_marin_county(self):
        for title in ("A | County of Marin", "Dashboard | A"):
            found = self.audit({"index.html": HOME.replace("A | Marin County", title)})
            self.assertEqual(found, [f"index.html: the browser tab title is {title!r}; write \"{{app name}} | Marin County\""])
        self.assertEqual(self.audit({"index.html": HOME.replace("<title>A | Marin County</title>", "")}), ['index.html: no <title>; write "{app name} | Marin County"'])
        # A page below the home page is "{page} | {app name}", so it is not checked.
        self.assertEqual(self.audit({"index.html": HOME, "places/x.html": INNER.replace("<html>", "<html><title>X | A</title>")}), [])

    def test_a_page_with_no_shared_header_is_listed(self):
        page = '<html><body><script src="marinos.js"></script><main></main></body></html>'
        self.assertTrue(any("no <marin-app-header>" in p for p in self.audit({"index.html": page})))

    def test_a_hand_built_header_breadcrumb_or_banner_is_listed(self):
        page = '<html><body><script src="marinos.js"></script><marin-app-header></marin-app-header><header class="site-header"><nav class="breadcrumb-nav"></nav></header><main></main></body></html>'
        self.assertTrue(any("own header" in p for p in self.audit({"index.html": page})))
        banner = HOME.replace("<main", '<div class="marinos-banner"></div><main')
        self.assertTrue(any("own header" in p for p in self.audit({"index.html": banner})))

    def test_a_page_below_home_needs_data_app_root(self):
        page = INNER.replace(' data-app-root="../"', "")
        self.assertEqual(len(self.audit({"index.html": HOME, "places/x.html": page})), 1)

    def test_a_generator_that_writes_the_old_header_is_listed(self):
        old = 'const h = `<header class="site-header"></header>`;'
        found = self.audit({"index.html": HOME, "scripts/build.js": old + "\n"})
        self.assertEqual(len(found), 1)
        self.assertIn("scripts/build.js:1", found[0])
        self.assertEqual(self.audit({"index.html": HOME, "scripts/build.js": old + " // audit-header: allow\n"}), [])

    def test_a_page_without_main_and_vendored_files_are_skipped(self):
        self.assertEqual(self.audit({"redirect.html": "<html>moved</html>", "vendor/x/index.html": '<main></main><script src="marinos.js"></script>'}), [])

    def test_app_code_and_pages_with_a_breadcrumb_are_listed(self):
        found = self.audit({"index.html": HOME, "js/crumbs.js": "export const nav = () => '<nav class=\"viewer-breadcrumb\"></nav>';\n", "assets/app.css": ".site-header { color: red; }\n"})
        self.assertEqual(len(found), 2)
        page = HOME.replace("<main", '<nav aria-label="Breadcrumb"></nav><main')
        self.assertTrue(any("own header" in p for p in self.audit({"index.html": page})))
        self.assertEqual(self.audit({"index.html": HOME, "js/x.js": "// no breadcrumb here  audit-header: allow\n"}), [])


if __name__ == "__main__":
    unittest.main()
