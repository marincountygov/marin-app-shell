#!/usr/bin/env python3
"""Unit test of scripts/audit-search.py: what it lists and what it lets through."""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("audit_search", Path(__file__).resolve().parents[1] / "scripts/audit-search.py")
audit_search = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_search)

SOURCES = '{"schemaVersion": "1.0.0", "app": "Marin Pulse", "lists": [{"src": "list.json"}]}'
GOOD = {"index.html": '<marin-search for="#cards"></marin-search>', "search.html": '<marin-search mode="page"></marin-search>',
        "search-sources.json": SOURCES, "list.json": "{}"}


class AuditSearchTests(unittest.TestCase):
    def audit(self, files: dict) -> list:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            for name, text in files.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text)
            return audit_search.audit(root)

    def one(self, files: dict, words: str):
        found = self.audit(files)
        self.assertEqual(len(found), 1, found)
        self.assertIn(words, found[0])

    def test_the_shared_search_passes(self):
        self.assertEqual(self.audit(GOOD), [])

    def test_an_app_with_no_search_or_a_filter_passes(self):
        self.assertEqual(self.audit({"index.html": '<div class="search-side" data-filter-column="filters.json"></div><input type="search">'}), [])

    def test_a_search_of_the_apps_own_is_listed(self):
        for name, text in (("index.html", '<search class="home-search"></search>'), ("a.js", 'document.getElementById("home-search")'), ("a.css", "#home-search { margin: 0 }"),
                           ("scripts/nav.js", "`<search data-doc-search>`"), ("b.js", "window.marinSearchSnippet(text, words)")):
            self.one({name: text}, "of the app's own")

    def test_comments_vendored_code_and_tests_are_skipped(self):
        self.assertEqual(self.audit({"a.js": "// home-search\n/* home-search */", "vendor/marinos/marinos.js": "marinSearchSnippet()", "tests/a.py": "home-search"}), [])

    def test_restyling_the_shared_search_is_listed(self):
        self.one({"a.css": ".app-search__group { margin: 0 }"}, "styled by Marin UI")

    def test_a_missing_or_wrong_sources_file_is_listed(self):
        self.one({k: v for k, v in GOOD.items() if k != "search-sources.json"}, "does not exist")
        self.one({**GOOD, "search-sources.json": "nope"}, "not JSON")
        self.one({**GOOD, "search-sources.json": SOURCES.replace("list.json", "gone.json")}, "gone.json does not exist")
        self.one({**GOOD, "search-sources.json": SOURCES.replace('"app"', '"placeholder": "x", "app"')}, "not allowed")

    def test_a_home_search_needs_a_results_page(self):
        self.one({k: v for k, v in GOOD.items() if k != "search.html"}, "no results page")

    def test_modes(self):
        self.one({"a.html": '<marin-search mode="sidebar"></marin-search>'}, "unknown mode")
        self.one({"a.html": '<marin-search mode="set"></marin-search>'}, "needs a src")
        self.assertEqual(self.audit({"a.html": '<marin-search mode="nav" src="search.json"></marin-search>'}), [])


if __name__ == "__main__":
    unittest.main()
