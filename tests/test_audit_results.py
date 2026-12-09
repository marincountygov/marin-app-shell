#!/usr/bin/env python3
"""Unit test of scripts/audit-results.py: what it lists and what it lets through."""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("audit_results", Path(__file__).resolve().parents[1] / "scripts/audit-results.py")
audit_results = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_results)


class AuditResultsTests(unittest.TestCase):
    def audit(self, html: str = "", js: str = "", css: str = "", extra: dict | None = None) -> list:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "index.html").write_text(html)
            (root / "app.js").write_text(js)
            (root / "app.css").write_text(css)
            for name, text in (extra or {}).items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text)
            return audit_results.scan(root)

    def test_the_component_passes(self):
        self.assertEqual(self.audit('<marin-results for="#list"></marin-results>', "column.setResults(items.length);", "marin-results { color: red; }"), [])

    def test_an_own_results_line_is_listed(self):
        self.assertEqual(len(self.audit(extra={"assets/results-line.js": "window.x = 1;"})), 1)
        self.assertEqual(len(self.audit(js="const node = window.marinResultsLine({ count });")), 1)

    def test_a_hand_written_count_line_is_listed(self):
        self.assertEqual(len(self.audit('<div class="mm-results-summary"><p></p></div>')), 1)
        self.assertEqual(len(self.audit('<p id="count" data-filter-results>Loading</p>')), 1)
        self.assertEqual(len(self.audit(css=".mm-results-summary { margin: 0; } .results-line__count { color: red; }")), 2)

    def test_words_given_to_set_results_are_listed(self):
        self.assertEqual(len(self.audit(js="column.setResults(matching.size, `${matching.size} of ${rows.length} jobs`);")), 1)
        self.assertEqual(len(self.audit(js="app.column.setResults(app.filtered.length, resultsLine());")), 1)
        self.assertEqual(self.audit(js="column.setResults(Math.max(a, b));"), [])

    def test_a_hand_written_last_updated_line_is_listed(self):
        self.assertEqual(len(self.audit(js="el.textContent = `Last updated: ${when}`;")), 1)
        # A fact named "Last updated" on a record's page is not the line above a list.
        self.assertEqual(self.audit(js='facts.push(["Last updated", when]);'), [])

    def test_an_allowed_line_passes(self):
        self.assertEqual(self.audit(js="// audit-results: allow (a printed report)\nel.textContent = `Last updated: ${when}`;"), [])

    def test_vendored_and_test_files_are_skipped(self):
        self.assertEqual(self.audit(extra={"vendor/marinos/marinos.js": "data-filter-results", "tests/x.js": "marinResultsLine"}), [])


if __name__ == "__main__":
    unittest.main()
