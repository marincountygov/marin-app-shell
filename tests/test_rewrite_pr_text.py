#!/usr/bin/env python3
"""Unit test of scripts/rewrite-pr-text.py: how it reads a filled-in review file."""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("rewrite_pr_text", Path(__file__).resolve().parents[1] / "scripts/rewrite-pr-text.py")
rewrite = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(rewrite)

REVIEW = """# Pull request rewrites: a

## #12

https://github.com/o/a/pull/12

Current title: Take the description from marin.yml

New title: Show the same app description everywhere

New updates:

- The app's description is the same on every page.
- 

## #11

New title: 

New updates:

- 
"""


class RewriteTests(unittest.TestCase):
    def test_a_filled_in_review_is_read_and_empty_ones_skipped(self):
        self.assertEqual(rewrite.parse_review(REVIEW), [(12, "Show the same app description everywhere", ["The app's description is the same on every page."])])

    def test_the_new_body_passes_the_audit(self):
        (_, title, points), = rewrite.parse_review(REVIEW)
        self.assertEqual(rewrite.audit.problems(title, rewrite.body_for(points)), [])


if __name__ == "__main__":
    unittest.main()
