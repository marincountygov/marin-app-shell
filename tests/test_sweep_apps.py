#!/usr/bin/env python3
"""Unit test of scripts/sweep-apps.py: it lists audit problems and a check.sh that does not run the audits."""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("sweep_apps", Path(__file__).resolve().parents[1] / "scripts/sweep-apps.py")
sweep_apps = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sweep_apps)

GOOD = ('<html><head><title>A | Marin County</title></head><body><script src="vendor/marinos/marinos.js"></script><marin-app-header app-name="A"></marin-app-header>'
        '<main></main><marin-app-info app-name="A"></marin-app-info><marin-app-footer app-name="A"></marin-app-footer></body></html>')
CHECK = 'python3 vendor/marinos/audit-footer.py . --fail\npython3 vendor/marinos/audit-header.py . --fail\n'


class SweepTests(unittest.TestCase):
    def sweep(self, files: dict) -> dict:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name, text in files.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text)
            return sweep_apps.sweep(root)

    def test_a_clean_repo_is_not_listed(self):
        self.assertEqual(self.sweep({"a/marin.yml": "schema: 1\n", "a/index.html": GOOD, "a/scripts/check.sh": CHECK}), {})

    def test_a_missing_audit_line_and_old_code_are_listed(self):
        found = self.sweep({"a/marin.yml": "schema: 1\n", "a/index.html": GOOD, "a/scripts/check.sh": CHECK.splitlines()[0] + "\n",
                            "a/assets/app.css": "marin-app-feedback { display: none; }\n"})
        self.assertEqual(len(found["a"]), 2)


    def test_a_page_description_with_a_link_is_listed(self):
        page = GOOD.replace("<main></main>", '<main><h1>Places</h1><p class="lede">Marin <a href="./county.html">County</a> places</p></main>')
        found = self.sweep({"a/marin.yml": "schema: 1\n", "a/index.html": page, "a/scripts/check.sh": CHECK})
        self.assertEqual(found["a"], ["index.html: the page description has a link in it; write it as plain text"])
        plain = GOOD.replace("<main></main>", '<main><p class="lede">Marin County places</p></main>')
        self.assertEqual(self.sweep({"a/marin.yml": "schema: 1\n", "a/index.html": plain, "a/scripts/check.sh": CHECK}), {})

    def test_a_home_json_needs_its_cards_and_its_check_line(self):
        home = '{"schemaVersion": "1.0.0", "cards": [{"id": "a", "label": "A", "href": "./a/", "description": "A", "icon": {"lucide": "x", "markup": "<path d=\\"M1 1\\"/>"}}]}'
        found = self.sweep({"a/marin.yml": "schema: 1\n", "a/index.html": GOOD, "a/scripts/check.sh": CHECK, "a/home.json": home})
        self.assertEqual(len(found["a"]), 2, found)


if __name__ == "__main__":
    unittest.main()
