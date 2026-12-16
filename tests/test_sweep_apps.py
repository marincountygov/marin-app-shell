#!/usr/bin/env python3
"""Unit test of scripts/sweep-apps.py: it lists audit problems and a check.sh that does not run the audits."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("sweep_apps", Path(__file__).resolve().parents[1] / "scripts/sweep-apps.py")
sweep_apps = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sweep_apps)

MANIFEST = "schema: 1\nproject:\n  name: A\n  description: Find County things\n"
GOOD = ('<html><head><title>A | Marin County</title><meta name="description" content="Find County things"></head><body><script src="vendor/marinos/marinos.js"></script><marin-app-header app-name="A"></marin-app-header><marin-actions></marin-actions>'
        '<main></main><marin-app-info app-name="A" sections="about security"></marin-app-info><marin-app-footer app-name="A"></marin-app-footer></body></html>')
CHECK = 'python3 vendor/marinos/audit-footer.py . --fail\npython3 vendor/marinos/audit-header.py . --fail\npython3 vendor/marinos/audit-links.py . --fail\npython3 vendor/marinos/audit-actions.py . --fail\npython3 vendor/marinos/audit-descriptions.py . --fail\npython3 vendor/marinos/audit-cards.py . --fail\npython3 vendor/marinos/audit-charts.py . --fail\npython3 vendor/marinos/audit-hosts.py . --fail\n'
# The security tags sync-security-meta.py writes; audit-hosts.py allows the MarinOS addresses inside them.
BEGIN = "<!-- BEGIN generated security meta: python3 scripts/sync-security-meta.py --write -->"
END = "<!-- END generated security meta -->"


class SweepTests(unittest.TestCase):
    def sweep(self, files: dict) -> dict:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name, text in files.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text)
            return sweep_apps.sweep(root)

    def test_a_clean_repo_is_not_listed(self):
        self.assertEqual(self.sweep({"a/marin.yml": MANIFEST, "a/index.html": GOOD, "a/scripts/check.sh": CHECK}), {})

    def test_a_missing_audit_line_and_old_code_are_listed(self):
        found = self.sweep({"a/marin.yml": MANIFEST, "a/index.html": GOOD, "a/scripts/check.sh": CHECK.splitlines()[0] + "\n",
                            "a/assets/app.css": "marin-app-feedback { display: none; }\n"})
        # The header, links, actions, descriptions, charts and hosts lines are missing from check.sh, and the CSS names the retired tag.
        self.assertEqual(len(found["a"]), 8)

    def test_a_chart_library_is_listed(self):
        found = self.sweep({"a/marin.yml": MANIFEST, "a/index.html": GOOD, "a/scripts/check.sh": CHECK, "a/vendor/chart.min.js": "x"})
        self.assertEqual(found["a"], ["  vendor/chart.min.js:1: a chart library's file; delete it and draw it with the shell's [data-chart] or marinChart"])


    def test_an_updates_page_needs_the_pr_text_workflow_and_template(self):
        page = GOOD.replace('sections="about security"', 'sections="about updates"')
        base = {"a/marin.yml": MANIFEST, "a/index.html": page, "a/scripts/check.sh": CHECK}
        found = self.sweep({**base, "a/.github/pull_request_template.md": "## Summary\n\n- [ ] Tested.\n"})
        self.assertEqual(len(found["a"]), 2, found)
        self.assertIn("pr-text.yml", found["a"][0])
        good = {"a/.github/workflows/pr-text.yml": "run: python3 vendor/marinos/audit-pr-text.py --fail\n",
                "a/.github/pull_request_template.md": "## Updates\n\n- \n"}
        self.assertEqual(self.sweep({**base, **good}), {})
        default = GOOD.replace(' sections="about security"', "")
        self.assertEqual(len(self.sweep({**base, "a/index.html": default})["a"]), 2)

    def test_a_page_description_with_a_link_is_listed(self):
        page = GOOD.replace("<main></main>", '<main><h1>Places</h1><p class="lede">Marin <a href="./county.html">County</a> places</p></main>')
        found = self.sweep({"a/marin.yml": MANIFEST, "a/index.html": page, "a/scripts/check.sh": CHECK})
        self.assertEqual(found["a"], ["index.html: the page description has a link in it; write it as plain text"])
        plain = GOOD.replace("<main></main>", '<main><p class="lede">Marin County places</p></main>')
        self.assertEqual(self.sweep({"a/marin.yml": MANIFEST, "a/index.html": plain, "a/scripts/check.sh": CHECK}), {})

    def test_a_home_json_needs_its_cards_and_its_check_line(self):
        home = '{"schemaVersion": "1.0.0", "cards": [{"id": "a", "label": "A", "href": "./a/", "description": "A", "icon": {"lucide": "x", "markup": "<path d=\\"M1 1\\"/>"}}]}'
        found = self.sweep({"a/marin.yml": MANIFEST, "a/index.html": GOOD, "a/scripts/check.sh": CHECK, "a/home.json": home})
        self.assertEqual(len(found["a"]), 2, found)

    def test_a_steps_app_must_run_the_steps_audit(self):
        steps = GOOD.replace("<main></main>", '<main><nav class="steps" data-steps><ol><li><a href="#a">1. A</a></li></ol></nav><section id="a" class="step"><h2>A</h2></section></main>')
        found = self.sweep({"a/marin.yml": MANIFEST, "a/index.html": steps, "a/scripts/check.sh": CHECK})
        self.assertEqual(found["a"], ["scripts/check.sh does not run vendor/marinos/audit-steps.py (the pages use the steps layout)"])
        self.assertEqual(self.sweep({"a/marin.yml": MANIFEST, "a/index.html": steps, "a/scripts/check.sh": CHECK + "python3 vendor/marinos/audit-steps.py . --fail\n"}), {})

    def test_steps_audit_problems_are_listed(self):
        page = GOOD.replace("<main></main>", '<main><nav class="spec-steps"><ol></ol></nav></main>')
        found = self.sweep({"a/marin.yml": MANIFEST, "a/index.html": page, "a/scripts/check.sh": CHECK})
        self.assertEqual(len(found["a"]), 1, found)
        self.assertIn("hand-written step list", found["a"][0])

    def test_search_code_and_a_missing_search_check_are_listed(self):
        found = self.sweep({"a/marin.yml": MANIFEST, "a/index.html": GOOD, "a/scripts/check.sh": CHECK, "a/home-search.js": 'find("home-search")', "a/search-sources.json": "{}"})
        self.assertEqual(len(found["a"]), 2, found)

    def test_browser_workflows_run_in_the_playwright_container(self):
        base = {"a/marin.yml": MANIFEST, "a/index.html": GOOD, "a/scripts/check.sh": CHECK, "a/tests/requirements.txt": "playwright==1.65.2\n"}
        old = "jobs:\n  check:\n    runs-on: ubuntu-latest\n    steps:\n      - run: python -m playwright install --with-deps chromium\n"
        found = self.sweep({**base, "a/.github/workflows/check.yml": old})
        self.assertEqual(len(found["a"]), 1, found)
        self.assertIn("--with-deps", found["a"][0])
        good = ("jobs:\n  check:\n    runs-on: ubuntu-latest\n    timeout-minutes: 20\n"
                "    container: mcr.microsoft.com/playwright/python:v1.65.2-noble\n")
        self.assertEqual(self.sweep({**base, "a/.github/workflows/check.yml": good}), {})
        found = self.sweep({**base, "a/.github/workflows/check.yml": good.replace("v1.65.2", "v1.57.0").replace("    timeout-minutes: 20\n", "")})
        self.assertEqual(len(found["a"]), 2, found)
        self.assertTrue(any("no timeout-minutes" in line for line in found["a"]))
        self.assertTrue(any("v1.57.0 but the repo pins playwright==1.65.2" in line for line in found["a"]))
        cached = good + "    steps:\n      - uses: actions/setup-python@v7\n        with:\n          python-version: '3.13'\n          cache: pip\n"
        self.assertIn("cache: pip", self.sweep({**base, "a/.github/workflows/check.yml": cached})["a"][0])
        unpinned = {**base, "a/.github/workflows/check.yml": good + "      - run: python -m pip install playwright\n"}
        del unpinned["a/tests/requirements.txt"]
        self.assertIn("not pinned", self.sweep(unpinned)["a"][0])
        unpinned["a/.github/workflows/check.yml"] = good + "      - run: python -m pip install playwright==1.65.2\n"
        self.assertEqual(self.sweep(unpinned), {})

    def test_every_repo_is_checked_for_outside_code(self):
        approved = {"dependencies": [{"name": "playwright", "version": "1.65.2", "kind": "pypi", "type": "test", "repos": ["*"], "use": "u", "source": "s",
                                      "license": "MIT", "owner": "o", "reason": "r", "approved": "2026-12-11", "review": "2099-12-11"}]}
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "list.json").write_text(json.dumps(approved))
            repo = root / "apps/marin-a"
            (repo / ".git").mkdir(parents=True)
            (repo / "tests").mkdir()
            (repo / "tests/requirements.txt").write_text("playwright==1.0.0\n")
            found = sweep_apps.sweep(root / "apps", root / "list.json")["marin-a"]
            self.assertEqual(len(found), 2, found)  # the old version, and no shared checks
            (repo / "tests/requirements.txt").write_text("playwright==1.65.2\n")
            (repo / ".github/workflows").mkdir(parents=True)
            (repo / ".github/workflows/shared-checks.yml").write_text("    uses: marincountygov/marin-app-shell/.github/workflows/dependencies.yml@main\n")
            self.assertEqual(sweep_apps.sweep(root / "apps", root / "list.json"), {})
            self.assertIn("did not run", sweep_apps.sweep(root / "apps", root / "gone.json")["marin-a"][0])

    def test_the_old_data_files_in_a_content_policy_are_listed(self):
        old = GOOD.replace("<head>", '<head>' + BEGIN + '<meta http-equiv="Content-Security-Policy" content="connect-src https://marincountygov.github.io/marin-os/data/tech.json">' + END)
        found = self.sweep({"a/marin.yml": MANIFEST, "a/index.html": old, "a/scripts/check.sh": CHECK, "a/security.json": '{"connect-src": ["https://marincountygov.github.io/marin-os/data/lighthouse.json"]}'})
        self.assertEqual(len(found["a"]), 1, found)
        self.assertIn("2 file(s)", found["a"][0])
        new = GOOD.replace("<head>", '<head>' + BEGIN + '<meta http-equiv="Content-Security-Policy" content="connect-src https://marincountygov.github.io/marin-data/data/">' + END)
        self.assertEqual(self.sweep({"a/marin.yml": MANIFEST, "a/index.html": new, "a/scripts/check.sh": CHECK}), {})

    def test_the_github_api_in_a_page_policy_doc_or_browser_test_is_listed(self):
        old = GOOD.replace("<head>", '<head><meta http-equiv="Content-Security-Policy" content="connect-src \'self\' https://api.github.com">')
        found = self.sweep({"a/marin.yml": MANIFEST, "a/index.html": old, "a/scripts/check.sh": CHECK, "a/tests/browser_smoke.py": "route('https://api.github.com/**')",
                            "a/plans/PLAN.md": "api.github.com", "a/CHANGELOG.md": "api.github.com", "a/tests/test_other.py": "api.github.com"})
        self.assertEqual(len(found["a"]), 1, found)
        self.assertIn("2 file(s)", found["a"][0])
        self.assertIn("index.html, tests/browser_smoke.py", found["a"][0])

    def test_a_shell_version_in_the_notices_is_listed(self):
        found = self.sweep({"a/marin.yml": MANIFEST, "a/index.html": GOOD, "a/scripts/check.sh": CHECK, "a/THIRD_PARTY_NOTICES.md": "This app vendors Marin App Shell 1.12.2 under vendor/marinos/."})
        self.assertEqual(len(found["a"]), 1, found)
        self.assertIn('"App Shell 1.12.2"', found["a"][0])
        manifest = "This app vendors the Marin App Shell. Its version is recorded in vendor/marinos/manifest.json."
        self.assertEqual(self.sweep({"a/marin.yml": MANIFEST, "a/index.html": GOOD, "a/scripts/check.sh": CHECK, "a/THIRD_PARTY_NOTICES.md": manifest}), {})

    def test_dependencies_only_skips_the_release_audits_and_named_repos(self):
        approved = {"dependencies": [{"name": "playwright", "version": "1.65.2", "kind": "pypi", "type": "test", "repos": ["*"], "use": "u", "source": "s",
                                      "license": "MIT", "owner": "o", "reason": "r", "approved": "2026-12-11", "review": "2099-12-11"}]}
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "list.json").write_text(json.dumps(approved))
            for name in ("marin-a", "marin-b"):
                repo = root / "apps" / name
                (repo / ".github/workflows").mkdir(parents=True)
                (repo / "marin.yml").write_text(MANIFEST)
                (repo / "index.html").write_text("<html><body></body></html>")  # no header or footer: the release audits list it
                (repo / ".github/workflows/shared-checks.yml").write_text(
                    "    uses: marincountygov/marin-app-shell/.github/workflows/dependencies.yml@main\n"
                    "    uses: marincountygov/marin-app-shell/.github/workflows/accessibility.yml@main\n")
            (root / "apps/marin-b/vendor").mkdir()
            (root / "apps/marin-b/vendor/lib.min.js").write_text("x")
            self.assertIn("marin-a", sweep_apps.sweep(root / "apps", root / "list.json"))
            found = sweep_apps.sweep(root / "apps", root / "list.json", dependencies_only=True)
            self.assertEqual(list(found), ["marin-b"], found)
            self.assertEqual(sweep_apps.sweep(root / "apps", root / "list.json", True, frozenset({"marin-b"})), {})



if __name__ == "__main__":
    unittest.main()
