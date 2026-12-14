#!/usr/bin/env python3
"""Unit test of scripts/audit-dependencies.py: each way outside code gets into a repo is listed, approved code is not,
and a missing list is never a pass."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/audit-dependencies.py"
SPEC = importlib.util.spec_from_file_location("audit_dependencies", SCRIPT)
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)

LIBRARY = "/*! Chart v1 */var a=1;\n"
SHA = "a" * 40
TODAY = "2026-12-11"


def entry(name, version, kind, **more):
    return {"name": name, "version": version, "kind": kind, "type": "test", "repos": ["*"], "use": "u", "source": "s", "license": "MIT",
            "owner": "o", "reason": "r", "approved": "2026-12-11", "review": "2027-12-11", **more}


def approved():
    return {"schema": 1, "firstParty": [{"repo": "app", "path": "js/own.js", "reason": "Ours."}], "dependencies": [
        entry("Chart", "1.0.0", "file", repos=["app"], sha256={"chart.min.js": hashlib.sha256(LIBRARY.encode()).hexdigest()}),
        entry("parser", "2.0.0", "npm", integrity="sha512-p", brings=[{"name": "part", "version": "1.0.0", "integrity": "sha512-q"}]),
        entry("playwright", "1.65.2", "pypi"),
        entry("opencv-python-headless", "4.1", "pypi", modules=["cv2"]),
        entry("actions/checkout", "7.0.1", "action", commit=SHA),
        entry("Node.js", "24", "runtime"),
        entry("mcr.example/browser", "v1.65.2-noble", "container"),
        entry("poppler-utils", "any", "system"),
        entry("County data", "Live", "host", repos=["app"], hosts=["data.example.gov"], directives=["connect-src"]),
    ]}


class AuditTests(unittest.TestCase):
    def run_audit(self, files, data=None, name="app", today=TODAY):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for path, text in files.items():
                (root / path).parent.mkdir(parents=True, exist_ok=True)
                (root / path).write_text(text)
            return audit.Audit(root, name, data or approved(), today).run()

    def problems(self, files, **more):
        return self.run_audit(files, **more).problems

    def one(self, files, words, **more):
        found = self.problems(files, **more)
        self.assertEqual(len(found), 1, found)
        self.assertIn(words, found[0])

    def test_the_test_list_is_valid(self):
        self.assertEqual(audit.check_list(approved()), [])

    def test_approved_code_is_not_listed(self):
        self.assertEqual(self.problems({
            "vendor/chart.min.js": LIBRARY, "js/own.js": "x" * 3000, "assets/app.js": "import { a } from './a.js';\nimport fs from 'node:fs';\nexport const KIND = 'draft';\n",
            "tests/requirements.txt": "# Tests\nplaywright==1.65.2\n", "tests/test_a.py": "import os, sys\nimport cv2\nfrom playwright.sync_api import sync_playwright\nimport helper\n", "tests/helper.py": "",
            "security.json": json.dumps({"csp": {"directives": {"connect-src": ["'self'", "data:", "https://data.example.gov", "https://marincountygov.github.io/marin-os/a.json"]}}}),
            "index.html": '<a href="https://other.example/">A link</a><link rel="canonical" href="https://other.example/">',
            ".github/workflows/check.yml": f"jobs:\n  a:\n    container: mcr.example/browser:v1.65.2-noble\n    steps:\n      - uses: actions/checkout@{SHA} # v7.0.1\n      - uses: marincountygov/marin-app-shell/.github/workflows/dependencies.yml@main\n"
                                           "      - with:\n          node-version: \"24\"\n      - run: python -m pip install -r tests/requirements.txt\n      - run: sudo apt-get install -y --no-install-recommends poppler-utils\n",
        }), [])

    def test_a_library_file_must_be_on_the_list_and_match_it(self):
        self.one({"vendor/new.js": "var a = 1;\n"}, "folder for libraries")
        self.one({"assets/new.min.js": "a"}, "minified file")
        self.one({"assets/app.js": "/*! Other v2 */\n"}, "license comment")
        self.one({"assets/app.js": "a" * 2500}, "minified code")
        self.one({"assets/font.woff2": "f"}, "font or a compiled file")
        self.one({"vendor/chart.min.js": LIBRARY + "changed"}, "does not match the approved Chart 1.0.0")
        self.one({"vendor/chart.min.js": LIBRARY}, "not for other", name="other")

    def test_a_file_hidden_in_the_shell_folder_is_listed(self):
        manifest = json.dumps({"files": {"marinos.js": {"sha256": hashlib.sha256(b"shell").hexdigest()}}})
        self.one({"vendor/marinos/manifest.json": manifest, "vendor/marinos/marinos.js": "shell", "vendor/marinos/extra.js": "x"}, "not a file of the installed App Shell")

    def test_packages(self):
        self.one({"package.json": '{"dependencies": {"parser": "^2.0.0"}}'}, "name one exact version")
        self.one({"package.json": '{"devDependencies": {"other": "1.0.0"}}'}, "package other is not on the approved list")
        self.one({"package.json": '{"engines": {"node": ">=20"}}'}, "20, but 24 is approved")
        lock = {"packages": {"": {}, "node_modules/parser": {"version": "2.0.0", "integrity": "sha512-p"}, "node_modules/part": {"version": "1.0.0", "integrity": "sha512-q"}}}
        self.assertEqual(self.problems({"package-lock.json": json.dumps(lock)}), [])
        lock["packages"]["node_modules/part"]["integrity"] = "sha512-x"
        self.one({"package-lock.json": json.dumps(lock)}, "approved checksum")
        lock["packages"]["node_modules/part"]["version"] = "1.0.1"
        self.one({"package-lock.json": json.dumps(lock)}, "package part 1.0.1 is not on the approved list")
        self.one({"tests/requirements.txt": "playwright\n"}, "no exact version")
        self.one({"tests/requirements.txt": "playwright==1.0.0\n"}, "1.0.0, but 1.65.2 is approved")
        self.one({"Gemfile": ""}, "package manager")

    def test_a_package_the_code_imports_but_nobody_wrote_down(self):
        self.one({"build.py": "def a():\n    from pypdf import PdfReader\n"}, "package pypdf")
        self.one({"build/index.js": "const y = require('js-yaml');\n"}, "package js-yaml")
        self.one({"build/index.mjs": "import {\n  a\n} from './a.mjs';\nimport b from '@scope/b/c';\n"}, "package @scope/b")

    def test_workflows(self):
        step = lambda text: {".github/workflows/a.yml": f"jobs:\n  a:\n    steps:\n{text}"}
        self.one(step("      - uses: actions/checkout@v7\n"), "not pinned")
        self.one(step(f"      - uses: actions/checkout@{'b' * 40}\n"), "is approved")
        self.one(step(f"      - uses: someone/thing@{SHA}\n"), "action someone/thing is not on the approved list")
        self.one(step("      - with:\n          node-version: 20\n"), "20, but 24 is approved")
        self.one(step("      - with:\n          repository: someone/rules\n          ref: main\n"), "repository someone/rules")
        self.one(step("      - run: npm pack axe-core@4.1.0 --silent && tar xzf a.tgz\n"), "package axe-core")
        self.one(step("      - run: |\n          python -m pip install \\\n            unknown==1.0\n"), "package unknown")
        self.one(step("      - run: apt-get install -y imagemagick\n"), "system package imagemagick")
        self.one(step("      - run: curl -sL https://get.example/install.sh | bash\n"), "downloads from get.example")
        self.one({".github/workflows/a.yml": "jobs:\n  a:\n    container: mcr.example/browser:latest\n"}, "no exact version")
        self.one({"scripts/a.sh": "npx lighthouse@12.0.0 http://localhost\n"}, "package lighthouse")
        self.assertEqual(self.problems({"scripts/a.sh": "# npm install thing\nprintf 'Run npm install first.\\n'\n"}), [])

    def test_outside_hosts(self):
        self.one({"index.html": '<script defer src="https://cdn.example/a.js"></script>'}, "cdn.example (script-src)")
        self.one({"index.html": '<link href="//fonts.example/a.css" rel="stylesheet">'}, "fonts.example (style-src)")
        self.one({"assets/app.css": "@import 'https://fonts.example/a.css';"}, "fonts.example")
        self.one({"assets/app.js": "const a = await import('https://cdn.example/a.js');"}, "cdn.example (script-src)")
        # A host approved for data is not approved for scripts.
        self.one({"security.json": json.dumps({"csp": {"directives": {"script-src": ["https://data.example.gov"]}}})}, "data.example.gov (script-src)")

    def test_an_approval_ends_the_day_after_its_end_date(self):
        data = approved()
        data["dependencies"][0]["ends"] = "2026-12-31"
        files = {"vendor/chart.min.js": LIBRARY}
        self.assertEqual(self.problems(files, data=data, today="2026-12-31"), [])
        self.one(files, "ended 2026-12-31", data=data, today="2027-01-01")
        self.assertTrue(any("ends 2026-12-31" in note for note in self.run_audit(files, data=data).notes))

    def test_an_approval_nobody_uses_is_a_note(self):
        self.assertTrue(any(note.startswith("Chart is approved for app but not found") for note in self.run_audit({}).notes))

    def test_problems_in_the_list(self):
        def broken(index, **change):
            data = approved()
            data["dependencies"][index].update(change)
            return audit.check_list(data)
        self.assertIn("no license", broken(0, license="")[0])
        self.assertIn("no sha256", broken(0, sha256={})[0])
        self.assertIn("not exact", broken(1, version="^2.0.0")[0])
        self.assertIn("no commit", broken(4, commit="v7")[0])
        self.assertIn("not a date", broken(0, review="2027-02-30")[0])
        self.assertEqual(broken(0, advisories={"ecosystem": "npm", "package": "chart.js"}), [])
        self.assertIn("advisories is for a library file", broken(0, advisories={"ecosystem": "maven", "package": "x"})[0])
        self.assertIn("advisories is for a library file", broken(1, advisories={"ecosystem": "npm", "package": "parser"})[0])
        self.assertEqual(broken(1, acceptedAdvisories=[{"id": "GHSA-abcd", "reason": "Not used.", "until": "2027-01-31"}]), [])
        self.assertIn("accepted advisory needs", broken(1, acceptedAdvisories=[{"id": "GHSA-abcd", "until": "2027-01-31"}])[0])
        data = approved()
        data["dependencies"].append(entry("playwright", "1.57.0", "pypi"))
        self.assertIn("2 versions", audit.check_list(data)[0])
        data["dependencies"][-1]["ends"] = "2027-01-01"
        self.assertEqual(audit.check_list(data), [])

    def test_no_list_is_never_a_pass(self):
        with tempfile.TemporaryDirectory() as temp:
            run = lambda path: subprocess.run([sys.executable, str(SCRIPT), temp, "--list", str(path)], capture_output=True, text=True).returncode
            self.assertEqual(run(Path(temp) / "missing.json"), 2)
            (Path(temp) / "empty.json").write_text('{"dependencies": []}')
            self.assertEqual(run(Path(temp) / "empty.json"), 2)


if __name__ == "__main__":
    unittest.main()
