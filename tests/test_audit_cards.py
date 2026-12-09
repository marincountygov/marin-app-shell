#!/usr/bin/env python3
"""Unit test of scripts/audit-cards.py: what it lists and what it lets through."""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("audit_cards", Path(__file__).resolve().parents[1] / "scripts/audit-cards.py")
audit_cards = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_cards)


class AuditCardsTests(unittest.TestCase):
    def audit(self, text: str, name: str = "app.css") -> list:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / name).write_text(text)
            return audit_cards.audit(root)

    def test_nothing_to_list_passes(self):
        self.assertEqual(self.audit(".logo-card-header { display: flex; gap: 1rem; } .app-card__icon svg { width: 1rem; }"), [])

    def test_a_copy_of_a_shared_rule_is_listed(self):
        for css in (".search-results-list { gap: 1rem; }", ".search-results-list > .app-card { margin-bottom: 0; }", ".app-card[data-card] { display: flex; }",
                    ".app-card__title { margin: 0; }", ".app-card__detail { font-size: 0.9375rem; }", ".app-card__figures { width: 9rem; }"):
            self.assertEqual(len(self.audit(css)), 1, css)

    def test_a_rule_in_a_media_query_is_listed(self):
        self.assertEqual(len(self.audit("@media (max-width: 480px) { .app-card__body { flex-direction: column; } }")), 1)

    def test_something_inside_a_shared_part_passes(self):
        self.assertEqual(self.audit(".app-card__detail time { font-style: italic; } .app-card__title a { color: red; }"), [])

    def test_a_redrawn_surface_is_listed(self):
        self.assertEqual(len(self.audit(".logo-card { padding: 1rem; border: 1px solid #ccc; border-radius: 4px; background: #fff; }")), 1)
        self.assertEqual(len(self.audit(".card { box-shadow: none; }")), 1)
        self.assertEqual(len(self.audit(".app-card { background: #eee; }")), 1)

    def test_layout_on_a_card_class_passes(self):
        self.assertEqual(self.audit(".logo-card { display: grid; gap: 0.5rem; } .app-card { margin-bottom: 0; }"), [])

    def test_a_part_of_a_card_may_have_a_surface(self):
        self.assertEqual(self.audit(".logo-card__preview { border: 1px solid #ccc; background: #fafafa; }"), [])

    def test_an_editor_card_is_not_left_out(self):
        self.assertEqual(len(self.audit(".editor-task-card { border: 1px solid #ccc; padding: 1.5rem; }")), 1)

    def test_an_exempt_comment_lets_a_rule_stay(self):
        self.assertEqual(self.audit("/* audit-cards: exempt (a brand's own logo card) */\n.logo-card { border: 1px solid #ccc; }"), [])
        self.assertEqual(len(self.audit("/* a note */\n.logo-card { border: 1px solid #ccc; }")), 1)

    def test_comments_are_ignored(self):
        self.assertEqual(self.audit("/* .app-card__body { display: flex; } */"), [])

    CARD = '<li class="app-card" data-card="1"><div class="app-card__body"><div class="app-card__head"><h3 class="app-card__title"><a href="?a=1">A</a></h3></div>{}</div></li>'

    def page(self, inside: str) -> list:
        return self.audit(self.CARD.format(inside), "index.html")

    def test_a_card_marin_card_draws_passes(self):
        self.assertEqual(self.page('<p class="app-card__text">Text</p><marin-actions context="card"></marin-actions>'), [])
        self.assertEqual(self.page('<div class="app-card__choice"><select><option>None</option></select></div>'), [])

    def test_what_a_card_may_not_hold_is_listed(self):
        for inside in ("<details><summary>More</summary></details>", '<span class="app-badge">Kind</span>', '<input type="checkbox">', "<select></select>"):
            self.assertEqual(len(self.page(inside)), 1, inside)

    def test_the_same_things_outside_a_card_pass(self):
        self.assertEqual(self.audit('<div class="app-card"><details></details><input><span class="app-badge">x</span></div>', "index.html"), [])

    def test_a_name_that_is_not_a_link_is_listed(self):
        self.assertEqual(len(self.audit('<li class="app-card" data-card="1"><h3 class="app-card__title">A</h3></li>', "index.html")), 1)

    def test_a_card_written_by_hand_is_listed(self):
        self.assertEqual(len(self.audit('<h3 class="app-card__title"><a href="#">A</a></h3>', "index.html")), 1)
        self.assertEqual(len(self.audit('const html = `<p class="app-card__text">${text}</p>`;', "app.js")), 1)
        self.assertEqual(len(self.audit('title.className = "app-card__title";', "app.js")), 1)
        self.assertEqual(self.audit('list.querySelector(".app-card__title a").focus();', "app.js"), [])

    def test_an_old_class_name_is_listed_once(self):
        for name, text in (("app.js", 'el("li", "app-card mm-card")'), ("index.html", '<article class="app-card directory-card">'), ("app.css", ".mm-card__source { color: red; }"),
                           ("a.js", 'make("div", "facts")'), ("app.css", ".facts { margin: 0; }")):
            self.assertEqual(len(self.audit(text, name)), 1, text)
        self.assertEqual(self.audit('const facts = { "facts": 1 }; // mm-cardinal', "app.js"), [])

    def test_an_exempt_line_passes(self):
        self.assertEqual(self.audit('// audit-cards: exempt (a test)\nconst a = "mm-card";', "app.js"), [])


if __name__ == "__main__":
    unittest.main()
