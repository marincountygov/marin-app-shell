#!/usr/bin/env python3
"""Unit test of scripts/audit-pr-text.py: what it lists for a pull request's title and body."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("audit_pr_text", ROOT / "scripts/audit-pr-text.py")
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)

GOOD_TITLE = "Search courses, software and jobs"
GOOD_BODY = "## Updates\n\n- Search now finds courses, software and jobs.\n- Each result says what it is.\n"


class AuditPrTextTests(unittest.TestCase):
    def test_a_good_pull_request_passes(self):
        self.assertEqual(audit.problems(GOOD_TITLE, GOOD_BODY), [])

    def test_a_point_can_wrap_onto_the_next_line(self):
        points, _ = audit.sections("## Updates\n\n- Search now finds\n  courses and jobs.\n- Each result says what it is.\n")
        self.assertEqual(points, ["Search now finds courses and jobs.", "Each result says what it is."])

    def test_title_rules(self):
        cases = {
            "Show " + "more " * 15 + "updates": "characters",
            "Charts copy and download their data too, and a …": "…",
            "Show more updates.": "period",
            "fix: show more updates": "prefix",
            "": "one plain sentence",
        }
        for title, words in cases.items():
            with self.subTest(title=title):
                self.assertTrue(any(words in p for p in audit.problems(title, GOOD_BODY)), audit.problems(title, GOOD_BODY))

    def test_the_unfilled_template_is_listed(self):
        body = "## Summary\n\nDescribe the change.\n\n## Content\n\n- [ ] Content reviewed for plain language.\n"
        found = audit.problems(GOOD_TITLE, body)
        self.assertTrue(any("template" in p for p in found))
        self.assertTrue(any("## Updates heading" in p for p in found))

    def test_body_rules(self):
        self.assertTrue(any("1 to 5 points" in p for p in audit.problems(GOOD_TITLE, "## Updates\n\n")))
        six = "## Updates\n\n" + "".join(f"- Point {n} is here.\n" for n in range(6))
        self.assertTrue(any("6 points" in p for p in audit.problems(GOOD_TITLE, six)))
        extra = GOOD_BODY + "\n## Testing\n\nRan the tests.\n"
        self.assertTrue(any("other sections" in p for p in audit.problems(GOOD_TITLE, extra)))
        long = "## Updates\n\n- " + "word " * 30 + "\n"
        self.assertTrue(any("30 words" in p for p in audit.problems(GOOD_TITLE, long)))

    def test_jargon_is_listed(self):
        for text, words in (
            ("Take the description from marin.yml", "file name"),
            ("Use App Shell 3.5.0", "version number"),
            ("Refactor the search", "refactor"),
            ("Fix the `results` line", "backticks"),
            ("Update the schema", "schema"),
        ):
            with self.subTest(text=text):
                self.assertTrue(any(words in p for p in audit.problems(text, GOOD_BODY)), audit.problems(text, GOOD_BODY))

    def test_format_names_a_reader_picks_are_fine(self):
        self.assertEqual(audit.problems("Download charts as CSV or JSON", GOOD_BODY), [])

    def test_ai_mentions_are_listed(self):
        for body in (GOOD_BODY + "\nGenerated with a tool\n", GOOD_BODY + "\nCo-Authored-By: Someone\n"):
            self.assertTrue(any("AI tools" in p for p in audit.problems(GOOD_TITLE, body)))

    def test_a_hard_reading_level_is_listed(self):
        body = "## Updates\n\n- Implementation of comprehensive accessibility enhancements facilitates considerably improved navigational functionality.\n"
        self.assertTrue(any("Reading level" in p for p in audit.problems("Improve the navigational functionality", body)))

    def test_the_reading_level_shows_one_decimal_place(self):
        def listed(level):
            with mock.patch.object(audit, "grade", return_value=(level, 20)):
                return [p for p in audit.problems(GOOD_TITLE, GOOD_BODY) if "Reading level" in p]
        self.assertEqual(listed(8.3), ["Reading level: grade 8.3. Use shorter words and sentences to reach grade 8."])
        self.assertIn("grade 12.0.", listed(12.04)[0])
        self.assertEqual(listed(8.0), [])
        self.assertEqual(listed(8.04), [])

    def test_the_command_reads_the_environment_and_fails(self):
        env = {"PR_TITLE": "fix: stuff.", "PR_BODY": "", "PATH": "/usr/bin:/bin"}
        result = subprocess.run([sys.executable, str(ROOT / "scripts/audit-pr-text.py"), "--fail"], env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("prefix", result.stdout)
        env = {"PR_TITLE": GOOD_TITLE, "PR_BODY": GOOD_BODY, "PATH": "/usr/bin:/bin"}
        result = subprocess.run([sys.executable, str(ROOT / "scripts/audit-pr-text.py"), "--fail"], env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout)


if __name__ == "__main__":
    unittest.main()
