#!/usr/bin/env python3
"""Unit test of scripts/build-home.py: it writes the home cards from home.json and its --check finds a page that does not match."""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("build_home", Path(__file__).resolve().parents[1] / "scripts/build-home.py")
build_home = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build_home)

PAGE = ('<main><div class="directory-grid" id="collections">\n'
        '        <!-- BEGIN generated home: python3 vendor/marinos/build-home.py . -->\n'
        '        <!-- END generated home -->\n'
        '</div></main>\n')
CARD = {"id": "places", "label": "Places & areas", "href": "./places/", "description": "County places",
        "icon": {"lucide": "map-pin", "markup": '<circle cx="12" cy="10" r="3"/>'}}


class BuildHomeTests(unittest.TestCase):
    def app(self, home, page=PAGE) -> Path:
        root = Path(tempfile.mkdtemp())
        (root / "index.html").write_text(page)
        if home is not None:
            (root / "home.json").write_text(json.dumps(home))
        return root

    def test_writes_cards_in_order_then_check_passes(self):
        second = dict(CARD, id="people", href="./people/", label="People", badge="Beta")
        root = self.app({"schemaVersion": "1.0.0", "cards": [CARD, second]})
        self.assertEqual(build_home.run(root, check=True), ["index.html does not match home.json; run python3 vendor/marinos/build-home.py ."])
        self.assertEqual(build_home.run(root, check=False), [])
        page = (root / "index.html").read_text()
        self.assertLess(page.index("./places/"), page.index("./people/"))
        self.assertIn('<h2 class="app-card__title"><a href="./places/">Places &amp; areas</a></h2></div><p class="app-card__text">County places</p>', page)
        self.assertIn('<span class="app-status" data-status="beta">Beta</span>', page)
        self.assertIn('        <article class="app-card" data-card="places">', page)
        self.assertEqual(build_home.run(root, check=True), [])

    @unittest.skipUnless(shutil.which("node"), "Node is not installed")
    def test_a_home_card_is_the_card_marin_card_draws(self):
        card = dict(CARD, badge="Beta")
        record = {"id": card["id"], "name": card["label"], "href": card["href"], "text": card["description"], "icon": card["icon"], "status": {"label": "Beta", "kind": "beta"}}
        script = f'process.stdout.write(require("./vendor/marin-ui/card.js").marinCards([{json.dumps(record)}], {{ tag: "article", level: 2, icons: true, actions: false }}))'
        drawn = subprocess.run(["node", "-e", script], cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True, check=True).stdout
        self.assertEqual(build_home.card_html(card, "").strip(), drawn)

    def test_a_bad_file_is_listed(self):
        bad = dict(CARD, href="https://example.com/")
        found = build_home.run(self.app({"schemaVersion": "1.0.0", "cards": [bad, CARD]}), check=True)
        self.assertTrue(any("href" in f for f in found), found)
        self.assertTrue(any("used by more than one card" in f for f in found), found)

    def test_a_long_or_wordy_description_is_listed(self):
        cards = [dict(CARD, description="County places."), dict(CARD, id="b", href="./b/", description="Places of the County of Marin"),
                 dict(CARD, id="c", href="./c/", description="x" * 61)]
        found = build_home.run(self.app({"schemaVersion": "1.0.0", "cards": cards}), check=True)
        self.assertEqual(len(found), 3, found)
        self.assertTrue(any("longer than 60" in f for f in found), found)

    def test_a_page_with_no_markers_is_listed(self):
        found = build_home.run(self.app({"schemaVersion": "1.0.0", "cards": [CARD]}, page="<main></main>"), check=True)
        self.assertEqual(len(found), 1)
        self.assertIn("BEGIN generated home", found[0])

    def test_running_it_leaves_no_cache_beside_it(self):
        # Installed in an app, every file in vendor/marinos/ is checked against the release, so a __pycache__ there fails the app's check.
        root = self.app({"schemaVersion": "1.0.0", "cards": [CARD]})
        shell = root / "vendor/marinos"
        shell.mkdir(parents=True)
        here = Path(__file__).resolve().parents[1]
        for source in ("scripts/build-home.py", "scripts/audit-filter-column.py", "vendor/marin-ui/home.schema.json"):
            shutil.copy(here / source, shell)
        result = subprocess.run([sys.executable, str(shell / "build-home.py"), str(root)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(sorted(p.name for p in shell.iterdir()), ["audit-filter-column.py", "build-home.py", "home.schema.json"])

    def test_an_app_with_no_home_json_is_left_alone(self):
        self.assertEqual(build_home.run(self.app(None), check=True), [])


if __name__ == "__main__":
    unittest.main()
