#!/usr/bin/env python3
"""Unit test of scripts/audit-a11y.py: what it lists and what it lets through."""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("audit_a11y", Path(__file__).resolve().parents[1] / "scripts/audit-a11y.py")
audit_a11y = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_a11y)

HEADER = "<marin-app-header app-name='A'></marin-app-header>"


class AuditA11yTests(unittest.TestCase):
    def audit(self, html: str = "", css: str = "") -> tuple:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "index.html").write_text(html)
            (root / "app.css").write_text(css)
            return audit_a11y.audit(root)

    def problems(self, body: str) -> list:
        return self.audit(f"{HEADER}<main>{body}</main>")[0]

    def test_headings_in_order_pass(self):
        self.assertEqual(self.problems("<h2>a</h2><h3>b</h3><h2>c</h2>"), [])

    def test_a_skipped_level_is_listed(self):
        self.assertEqual(len(self.problems("<h3>a</h3>")), 1)

    def test_a_card_list_directly_under_the_title_is_listed(self):
        self.assertEqual(len(self.problems("<ul class='search-results-list'></ul>")), 1)
        self.assertEqual(self.problems("<h2 class='visually-hidden'>Results</h2><ul class='search-results-list'></ul>"), [])
        self.assertEqual(self.problems("<section><h2>Catalog</h2><ul class='search-results-list'></ul></section>"), [])

    def test_cards_already_in_the_page_are_judged_by_their_own_headings(self):
        card = "<ul class='search-results-list'><li class='app-card' data-card='a'><{0}>A</{0}></li></ul>"
        self.assertEqual(self.problems(card.format("h2")), [])
        self.assertEqual(len(self.problems(card.format("h3"))), 1)

    def test_the_first_heading_may_be_any_level(self):
        page = "<marin-app-header title-heading='false'></marin-app-header><main><aside><h2>Menu</h2></aside><h1>a</h1></main>"
        self.assertEqual(self.audit(page)[0], [])

    def test_a_page_with_its_own_title_starts_at_h1(self):
        page = "<marin-app-header title-heading='false'></marin-app-header><main><h1>a</h1><h2>b</h2></main>"
        self.assertEqual(self.audit(page)[0], [])

    def test_headings_in_a_template_are_ignored(self):
        self.assertEqual(self.problems("<template><h4>a</h4></template>"), [])

    def test_a_field_with_no_name_is_listed(self):
        self.assertEqual(len(self.problems("<input id='f' type='file' class='visually-hidden'>")), 1)
        self.assertEqual(len(self.problems("<select></select>")), 1)

    def test_named_and_hidden_fields_pass(self):
        self.assertEqual(self.problems(
            "<label for='a'>A</label><input id='a'><label>B <input></label><input aria-label='C'>"
            "<input type='hidden'><input type='file' hidden><input id='later'><label for='later'>D</label>"), [])

    def test_a_shell_page_with_no_main_is_listed(self):
        self.assertEqual(len(self.audit(HEADER)[0]), 1)
        self.assertEqual(self.audit("<p>A redirect page</p>")[0], [])

    def head(self, scripts: str) -> tuple:
        return self.audit(f"<html><head>{scripts}</head><body>{HEADER}<main><h2>a</h2></main></body></html>")

    def test_a_script_in_the_head_that_blocks_is_a_note(self):
        problems, notes = self.head('<script src="vendor/zip.js"></script>')
        self.assertEqual((problems, len(notes)), ([], 1))
        self.assertIn("vendor/zip.js", notes[0])

    def test_scripts_that_run_later_or_on_purpose_are_not_listed(self):
        problems, notes = self.head('<script src="a.js" defer></script><script src="b.js" async></script><script src="c.js" type="module"></script>'
                                    '<script src="gate.js" data-blocks-on-purpose></script><script type="application/json">{}</script>')
        self.assertEqual((problems, notes), ([], []))

    def test_a_blocking_script_is_one_note_however_many_pages_have_it(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("index.html", "other.html", "third.html"):
                (root / name).write_text(f"<html><head><script src='x.js'></script></head><body>{HEADER}<main><h2>a</h2></main></body></html>")
            problems, notes = audit_a11y.audit(root)
        self.assertEqual((problems, len(notes)), ([], 1))
        self.assertIn("and 2 more pages", notes[0])

    def test_an_import_is_a_note_and_not_a_problem(self):
        problems, notes = self.audit(css='@import url("other.css");')
        self.assertEqual((problems, len(notes)), ([], 1))


if __name__ == "__main__":
    unittest.main()
