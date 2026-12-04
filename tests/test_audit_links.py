#!/usr/bin/env python3
"""Unit test of scripts/audit-links.py: what it lists and what it lets through."""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("audit_links", Path(__file__).resolve().parents[1] / "scripts/audit-links.py")
audit_links = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_links)


class AuditLinksTests(unittest.TestCase):
    def audit(self, files: dict) -> list:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name, text in files.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text)
            return audit_links.audit(root)

    def test_plain_links_pass(self):
        page = ('<a href="tel:+14154736528">415-473-6528</a><a href="mailto:a@b.org">Email</a><a href="x.pdf">Plan</a>'
                '<a href="https://www.ca.gov/">State</a><a href="https://x.org/rss.xml" target="_blank">Feed</a>'
                '<a href="https://maps.google.com/?q=x" target="_blank">Map</a>')
        self.assertEqual(self.audit({"index.html": page}), [])

    def test_a_tel_address_must_be_plus_one_and_ten_digits(self):
        self.assertEqual(len(self.audit({"index.html": '<a href="tel:415-473-6528">415-473-6528</a>'})), 1)
        self.assertEqual(len(self.audit({"assets/app.js": 'const a = "tel:4154736528";'})), 1)
        self.assertEqual(self.audit({"assets/app.js": 'link.href = `tel:${phone}`;'}), [])

    def test_hand_written_new_tab_words_are_listed(self):
        page = '<a href="https://x.org/" aria-label="X (opens in a new tab)">X</a><a href="https://y.org/">Y (opens in new window)</a>'
        self.assertEqual(len(self.audit({"index.html": page})), 2)

    def test_a_button_may_say_it_opens_a_new_tab(self):
        page = '<a role="button" class="action-button" href="https://x.org/rss.xml" target="_blank" aria-label="RSS feed (opens in a new tab)"></a>'
        self.assertEqual(self.audit({"index.html": page}), [])

    def test_a_new_tab_on_an_outside_page_is_listed(self):
        self.assertEqual(len(self.audit({"index.html": '<a href="https://x.org/" target="_blank">X</a>'})), 1)

    def test_code_that_opens_a_new_tab_is_listed_unless_allowed(self):
        self.assertEqual(len(self.audit({"assets/app.js": 'link.target = "_blank";'})), 1)
        self.assertEqual(len(self.audit({"scripts/build.py": "out = '<a target=\"_blank\">'"})), 1)
        self.assertEqual(self.audit({"assets/app.js": 'link.target = "_blank"; // a map: audit-links: allow'}), [])

    def test_a_contact_or_file_link_with_its_own_icon_is_listed(self):
        page = '<a href="mailto:a@b.org"><svg></svg>Email</a><a href="report.pdf"><svg></svg>Report</a><a href="page.html"><svg></svg>Page</a>'
        self.assertEqual(len(self.audit({"index.html": page})), 2)

    def test_vendored_and_test_files_are_skipped(self):
        self.assertEqual(self.audit({"vendor/x.html": '<a href="https://x.org/" target="_blank">X</a>', "tests/a.js": 'a.target="_blank"'}), [])


if __name__ == "__main__":
    unittest.main(verbosity=0)
