#!/usr/bin/env python3
"""Unit test of scripts/check-advisories.py, with a fake advisory database (no network)."""
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("check_advisories", Path(__file__).resolve().parents[1] / "scripts/check-advisories.py")
check_advisories = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_advisories)

TODAY = "2026-12-14"


def advisory(ghsa: str, package: str, ranges: str, withdrawn: bool = False) -> dict:
    return {"ghsa_id": ghsa, "severity": "high", "summary": "A flaw", "html_url": f"https://github.com/advisories/{ghsa}",
            "withdrawn_at": "2026-01-01" if withdrawn else None,
            "vulnerabilities": [{"package": {"name": package}, "vulnerable_version_range": ranges, "first_patched_version": "9.9.9"}]}


LIST = {"dependencies": [
    {"name": "fast-xml-parser", "version": "5.12.1", "kind": "npm", "repos": ["marin-mentions"], "brings": [{"name": "strnum", "version": "2.1.1"}]},
    {"name": "PyYAML", "version": "6.0.3", "kind": "pypi", "repos": ["*"]},
    {"name": "actions/checkout", "version": "7.0.1", "kind": "action", "repos": ["*"]},
    {"name": "Chart.js", "version": "4.5.1", "kind": "file", "repos": ["marin-mentions"], "advisories": {"ecosystem": "npm", "package": "chart.js"}},
    {"name": "QR", "version": "copy", "kind": "file", "repos": ["marin-qr"], "advisories": {"ecosystem": "npm", "package": "qrcode-terminal", "version": "0.12.0"}},
    {"name": "Jost", "version": "3.710", "kind": "file", "repos": ["*"]},
    {"name": "api.github.com", "version": "v3", "kind": "service", "repos": ["*"]},
]}


class AdvisoryTests(unittest.TestCase):
    def run_check(self, database: dict, data: dict = LIST):
        asked = []

        def fetch(ecosystem, affects):
            asked.append((ecosystem, sorted(affects)))
            return database.get(ecosystem, [])
        problems, notes = check_advisories.check(data, TODAY, fetch, pause=0)
        return problems, notes, asked

    def test_one_request_per_ecosystem_with_exact_versions(self):
        problems, notes, asked = self.run_check({})
        self.assertEqual(problems, [])
        self.assertEqual(asked, [("actions", ["actions/checkout@7.0.1"]),
                                 ("npm", ["chart.js@4.5.1", "fast-xml-parser@5.12.1", "qrcode-terminal@0.12.0", "strnum@2.1.1"]),
                                 ("pip", ["PyYAML@6.0.3"])])
        self.assertEqual(notes, ["Note: not looked up, no package named: Jost"])

    def test_an_advisory_at_the_approved_version_is_listed(self):
        problems, _, _ = self.run_check({"npm": [advisory("GHSA-1", "chart.js", "< 4.6.0"), advisory("GHSA-2", "strnum", ">= 2.0.0, < 2.1.2")],
                                         "pip": [advisory("GHSA-3", "pyyaml", "<= 6.0.3")]})
        self.assertEqual(len(problems), 3, problems)
        self.assertTrue(problems[0].startswith("chart.js 4.5.1 (marin-mentions): GHSA-1, high: A flaw. Fixed in 9.9.9."), problems[0])
        self.assertIn("brought by fast-xml-parser", problems[2])
        self.assertTrue(problems[1].startswith("PyYAML 6.0.3"), problems[1])

    def test_a_version_outside_the_range_or_a_withdrawn_advisory_is_not_listed(self):
        problems, _, _ = self.run_check({"npm": [advisory("GHSA-1", "chart.js", "< 4.5.0"), advisory("GHSA-2", "chart.js", "< 5.0.0", withdrawn=True),
                                                 advisory("GHSA-4", "other", "< 9")]})
        self.assertEqual(problems, [])

    def test_an_accepted_advisory_is_listed_again_after_its_date(self):
        data = {"dependencies": [dict(LIST["dependencies"][3], acceptedAdvisories=[{"id": "GHSA-1", "reason": "not used", "until": "2027-01-31"}])]}
        database = {"npm": [advisory("GHSA-1", "chart.js", "< 4.6.0")]}
        self.assertEqual(self.run_check(database, data)[0], [])
        data["dependencies"][0]["acceptedAdvisories"][0]["until"] = "2026-12-01"
        problems = self.run_check(database, data)[0]
        self.assertEqual(len(problems), 2, problems)  # the advisory, and the acceptance that ended
        self.assertTrue(any("ended 2026-12-01" in p for p in problems), problems)

    def test_ranges(self):
        self.assertTrue(check_advisories.in_range("1.2.3", ">= 1.0.0, < 1.2.4"))
        self.assertFalse(check_advisories.in_range("1.2.4", ">= 1.0.0, < 1.2.4"))
        self.assertTrue(check_advisories.in_range("4.13.0.92", "< 4.13.0.93"))
        self.assertTrue(check_advisories.in_range("1.0.0", "= 1.0.0"))
        self.assertTrue(check_advisories.in_range("1.0.0", "something odd"))


if __name__ == "__main__":
    unittest.main()
