#!/usr/bin/env python3
"""Unit test of scripts/audit-descriptions.py and src/description.js: what they list, fix and write."""
from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("audit_descriptions", ROOT / "scripts/audit-descriptions.py")
audit_descriptions = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_descriptions)

DESCRIPTION = "Find County things"


def page(meta: str | None = DESCRIPTION, header: str | None = DESCRIPTION, body: str = "") -> str:
    meta_tag = f'<meta name="description" content="{meta}">' if meta is not None else ""
    header_tag = f'<marin-app-header app-name="A" app-description="{header}"></marin-app-header>' if header is not None else ""
    return f"<!doctype html><html><head>{meta_tag}</head><body>{header_tag}<main>{body}</main></body></html>"


class AuditDescriptionsTests(unittest.TestCase):
    def audit(self, files: dict, description: str | None = DESCRIPTION, fix: bool = False):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest = "schema: 1\n\nproject:\n  name: A\n" + (f"  description: {description}\n" if description is not None else "") + "\nplatform:\n  shell: 3.7.0\n"
            (root / "marin.yml").write_text(manifest)
            for name, text in files.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text)
            problems, _ = audit_descriptions.audit(root, fix)
            written = {name: (root / name).read_text() for name in files}
            return problems, written

    def test_a_clean_app_passes(self):
        self.assertEqual(self.audit({"index.html": page()})[0], [])

    def test_a_missing_app_description_is_listed(self):
        problems, _ = self.audit({"index.html": page()}, description=None)
        self.assertEqual(len(problems), 1)
        self.assertIn("no project.description", problems[0])

    def test_the_app_description_rules(self):
        for bad in ("Find " + "x" * 60, "Find County things.", "County things", "Find County of Marin things", "Find a CMS", "Open, view and edit files"):
            problems, _ = self.audit({"index.html": page(bad, bad)}, description=bad)
            self.assertTrue(problems, bad)

    def test_a_quoted_app_description_is_read(self):
        problems, _ = self.audit({"index.html": page("Find County's things", "Find County's things")}, description="\"Find County's things\"")
        self.assertEqual(problems, [])

    def test_a_home_meta_or_header_that_differs_is_listed_and_fixed(self):
        problems, _ = self.audit({"index.html": page("Other words", "Other words"), "sub/page.html": page("A page", "Other words")})
        self.assertEqual(len(problems), 3)
        problems, written = self.audit({"index.html": page("Other words", "Other words"), "sub/page.html": page("A page", "Other words")}, fix=True)
        self.assertEqual(problems, [])
        self.assertIn(f'content="{DESCRIPTION}"', written["index.html"])
        self.assertIn('content="A page"', written["sub/page.html"])

    def test_a_page_with_no_meta_or_a_long_meta_is_listed(self):
        self.assertEqual(len(self.audit({"index.html": page(), "a.html": page(meta=None)})[0]), 1)
        self.assertEqual(len(self.audit({"index.html": page(), "a.html": page(meta="x" * 161)})[0]), 1)

    def test_a_redirect_page_and_vendored_pages_are_skipped(self):
        redirect = '<html><head><meta http-equiv="refresh" content="0; url=x"></head><body></body></html>'
        self.assertEqual(self.audit({"index.html": page(), "old.html": redirect, "vendor/x/a.html": page(meta=None)})[0], [])

    def test_a_home_card_must_match_the_page_it_opens(self):
        home = json.dumps({"cards": [{"id": "p", "label": "P", "href": "./places/", "description": "County places"}]})
        good = page("County places", body='<h1>Places</h1><p class="lede">County places</p>')
        self.assertEqual(self.audit({"index.html": page(), "home.json": home, "places/index.html": good})[0], [])
        bad = page("Places in the County", body='<h1>Places</h1><p class="lede">The County of Marin places</p>')
        self.assertEqual(len(self.audit({"index.html": page(), "home.json": home, "places/index.html": bad})[0]), 2)

    def test_the_template_placeholder_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "TEMPLATE_VERSION").write_text("1.0.0\n")
            (root / "marin.yml").write_text("project:\n  name: APP_NAME\n  description: APP_DESCRIPTION\n")
            (root / "index.html").write_text(page("APP_DESCRIPTION", "APP_DESCRIPTION"))
            self.assertEqual(audit_descriptions.audit(root)[0], [])
            # An app made from the template, its name filled in, still has to write its description.
            (root / "marin.yml").write_text("project:\n  name: Marin Thing\n  description: APP_DESCRIPTION\n")
            self.assertTrue(audit_descriptions.audit(root)[0])

    def test_the_reading_grade_is_a_note(self):
        long = "Comprehensive organizational infrastructure facilitates interdepartmental administrative coordination throughout municipal jurisdictions everywhere."
        problems, _ = self.audit({"index.html": page(), "a.html": page(meta=long)})
        self.assertEqual(problems, [])


@unittest.skipUnless(shutil.which("node"), "Node is not installed")
class MetaDescriptionTests(unittest.TestCase):
    def meta(self, text: str, built: str = "Built line.") -> str:
        script = "const {metaDescription}=require(process.argv[1]);process.stdout.write(metaDescription(process.argv[2],process.argv[3]))"
        return subprocess.run(["node", "-e", script, str(ROOT / "src/description.js"), text, built], capture_output=True, text=True, check=True).stdout

    def test_whole_sentences_that_fit(self):
        text = "The office keeps records. " + "It also does a great many other things for people across the County every single day of the year. " * 3
        self.assertEqual(self.meta(text), "The office keeps records. It also does a great many other things for people across the County every single day of the year.")

    def test_a_first_sentence_that_is_too_long_gives_the_built_line(self):
        self.assertEqual(self.meta("word " * 40 + "end."), "Built line.")
        self.assertEqual(self.meta(""), "Built line.")

    def test_the_app_description_is_read_from_marin_yml(self):
        with tempfile.TemporaryDirectory() as temp:
            Path(temp, "marin.yml").write_text("schema: 1\nproject:\n  name: A\n  description: \"Find the County's things\"\nplatform:\n  shell: 3.7.0\n")
            script = "const {appDescription}=require(process.argv[1]);process.stdout.write(appDescription(process.argv[2]))"
            out = subprocess.run(["node", "-e", script, str(ROOT / "src/description.js"), temp], capture_output=True, text=True, check=True).stdout
            self.assertEqual(out, "Find the County's things")

    def test_an_initial_is_not_the_end_of_a_sentence(self):
        self.assertEqual(self.meta("It follows U.S. Department of Labor rules. More."), "It follows U.S. Department of Labor rules. More.")


if __name__ == "__main__":
    unittest.main()
