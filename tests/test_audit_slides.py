#!/usr/bin/env python3
"""Unit test of scripts/audit-slides.py: what it lists and what it lets through."""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("audit_slides", Path(__file__).resolve().parents[1] / "scripts/audit-slides.py")
audit_slides = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_slides)

OPEN = '<button type="button" data-slides-open="deck" hidden>Fullscreen</button>'
SLIDE = '<section id="{id}"><h2>{id}</h2><button type="button" data-slides-start hidden>x</button></section>'
DECK = '<div id="deck" data-slides>' + SLIDE.format(id="one") + SLIDE.format(id="two") + "</div>"


class AuditSlidesTests(unittest.TestCase):
    def audit(self, html: str = "", js: str = "") -> list:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "index.html").write_text(html)
            (root / "app.js").write_text(js)
            return audit_slides.audit(root)

    def test_a_deck_with_its_buttons_passes(self):
        self.assertEqual(self.audit(OPEN + DECK), [])

    def test_a_page_with_no_slides_passes(self):
        self.assertEqual(self.audit("<p>Hello</p>", "const a = 1;"), [])

    def test_a_deck_with_no_id_is_listed(self):
        self.assertEqual(len(self.audit('<div data-slides><section id="a"><h2>A</h2></section></div>')), 1)

    def test_a_slide_with_no_id_or_no_heading_is_listed(self):
        self.assertEqual(len(self.audit('<div id="d" data-slides><section><h2>A</h2></section></div>')), 1)
        self.assertEqual(len(self.audit('<div id="d" data-slides><section id="a"><h3>A</h3></section></div>')), 1)

    def test_a_heading_deeper_in_the_slide_counts(self):
        self.assertEqual(self.audit('<div id="d" data-slides><section id="a"><div><h2>A</h2></div></section></div>'), [])

    def test_a_fullscreen_button_for_a_missing_deck_is_listed(self):
        self.assertEqual(len(self.audit('<button data-slides-open="other" hidden>Fullscreen</button>' + DECK)), 1)

    def test_buttons_that_are_not_hidden_are_listed(self):
        self.assertEqual(len(self.audit('<button data-slides-open="deck">Fullscreen</button>' + DECK)), 1)
        shown = DECK.replace("data-slides-start hidden", "data-slides-start", 1)
        self.assertEqual(len(self.audit(shown)), 1)

    def test_a_start_button_outside_a_slide_is_listed(self):
        self.assertEqual(len(self.audit('<button data-slides-start hidden>x</button>' + DECK)), 1)

    def test_a_hand_written_slide_show_is_listed(self):
        self.assertEqual(len(self.audit("<p>Hi</p>", 'dialog.className = "slides-show";')), 1)


if __name__ == "__main__":
    unittest.main()
