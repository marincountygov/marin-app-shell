#!/usr/bin/env python3
"""Unit tests of scripts/audit-hosts.py, install.py's security_with_sites and scripts/sync-sites.py."""
from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # dataclasses look the module up by name
    spec.loader.exec_module(module)
    return module


audit = load("audit_hosts", "audit-hosts.py")
install = load("install_for_hosts", "install.py")
sync = load("sync_sites", "sync-sites.py")

OLD = "https://marincountygov.github.io"  # audit-hosts: allow (test data)
SITES = [
    {"id": "marin-os", "name": "MarinOS", "url": f"{OLD}/marin-os/", "unlisted": True},
    {"id": "marin-data", "name": "Marin Data", "url": f"{OLD}/marin-data/", "unlisted": True},
    {"id": "marin-a", "name": "A", "url": f"{OLD}/marin-a/"},
    {"id": "marin-b", "name": "B", "url": "https://b.marincounty.gov/"},
]
MANIFEST = "schema: 1\nproject:\n  name: A\n  repo: marin-a\n"
BEGIN = "<!-- BEGIN generated security meta: python3 scripts/sync-security-meta.py --write -->"
END = "<!-- END generated security meta -->"


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.read_sites = audit.read_sites
        audit.read_sites = lambda: SITES

    def tearDown(self):
        audit.read_sites = self.read_sites

    def scan(self, files: dict) -> list:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name, text in {"marin.yml": MANIFEST, **files}.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text)
            return audit.scan(root)

    def test_another_sites_address_in_code_is_listed(self):
        found = self.scan({"assets/app.js": f'fetch("{OLD}/marin-data/data/x.json")\nlocation.href = "https://b.marincounty.gov/page";\n'})
        self.assertEqual([(f[0], f[1]) for f in found], [("assets/app.js", 1), ("assets/app.js", 2)])
        self.assertIn("marin-data", found[0][2])

    def test_the_security_settings_may_name_catalog_addresses(self):
        policy = json.dumps({"csp": {"directives": {"connect-src": ["'self'", f"{OLD}/marin-os/catalog.json", OLD]}}})
        page = f"<html><head>{BEGIN}<meta http-equiv=\"Content-Security-Policy\" content=\"connect-src {OLD}/marin-data/data/\">{END}</head></html>"
        self.assertEqual(self.scan({"security.json": policy, "index.html": page}), [])

    def test_an_address_the_catalog_does_not_have_is_listed_even_in_the_settings(self):
        policy = json.dumps({"csp": {"directives": {"connect-src": [f"{OLD}/marin-gone/data.json"]}}})
        found = self.scan({"security.json": policy})
        self.assertEqual(len(found), 1)
        self.assertIn("not in the MarinOS catalog", found[0][2])

    def test_own_address_data_ids_allow_comments_and_skipped_folders_pass(self):
        files = {
            "index.html": f'<link rel="canonical" href="{OLD}/marin-a/page.html">',
            "projects.json": json.dumps({"@id": f"{OLD}/marin-data/id/organization/fire"}),
            "assets/x.js": f'const u = "{OLD}/marin-b-old/"; // audit-hosts: allow (a test)\n',
            "tests/browser_smoke.py": f'"{OLD}/marin-data/data/"',
            "vendor/marinos/marinos.js": f'"{OLD}/marin-os/catalog.json"',
            "docs/x.json": f'"{OLD}/marin-os/"',
        }
        self.assertEqual(self.scan(files), [])

    def test_a_repo_outside_the_catalog_may_name_its_own_address(self):
        yml = "schema: 1\nproject:\n  repo: marin-ui\ndeployment:\n  target: github-pages\n  url: https://ui.example.gov/\n"
        self.assertEqual(self.scan({"marin.yml": yml, "index.html": '<link rel="canonical" href="https://ui.example.gov/x">'}), [])


    def test_files_built_from_the_catalog_may_name_catalog_addresses(self):
        yml = MANIFEST + "platform:\n  shell: 3.15.0\n  catalog-built: index.html pages/\n"
        files = {
            "marin.yml": yml,
            "index.html": f'<a href="{OLD}/marin-a/">A</a><a href="https://b.marincounty.gov/">B</a>',
            "pages/one.html": f'<div data-src="{OLD}/marin-data/data/x.json"></div>',
            "other.html": f'<a href="https://b.marincounty.gov/">B</a>',
        }
        found = self.scan(files)
        self.assertEqual([(f[0], f[1]) for f in found], [("other.html", 1)])

    def test_a_built_file_with_an_address_the_catalog_lost_is_listed(self):
        yml = MANIFEST + "platform:\n  catalog-built: pages/\n"
        found = self.scan({"marin.yml": yml, "pages/one.html": f'<a href="{OLD}/marin-gone/">Gone</a>'})
        self.assertEqual(len(found), 1)
        self.assertIn("not in the MarinOS catalog", found[0][2])

    def test_a_built_pattern_covers_only_what_it_matches(self):
        yml = MANIFEST + "platform:\n  catalog-built: pages/*.html nothing/*.html\n"
        files = {"marin.yml": yml, "pages/one.html": f'<a href="{OLD}/marin-data/">D</a>', "pages/links.json": f'"{OLD}/marin-data/"'}
        found = self.scan(files)
        self.assertEqual(sorted((f[0], f[1]) for f in found), [("marin.yml", 1), ("pages/links.json", 1)])

    def test_a_built_path_that_is_not_there_is_listed(self):
        yml = MANIFEST + "platform:\n  catalog-built: index.html missing/\n"
        found = self.scan({"marin.yml": yml, "index.html": "<p>Hi</p>"})
        self.assertEqual([(f[0], f[2]) for f in found], [("marin.yml", "platform.catalog-built names missing/, which is not in the repo")])

    def test_marin_yml_is_read_quickly_whatever_it_holds(self):
        import time
        self.assertEqual(audit.deployed_url("deployment:\n  target: x\n  url: 'https://a.example.gov/'\nother:\n  url: no\n"), "https://a.example.gov/")
        self.assertEqual(audit.deployed_url("other:\n  url: https://b.example.gov/\n"), "")
        started = time.monotonic()
        audit.deployed_url("deployment:\n" + "\t\t\n" * 50000 + "x")
        audit.REPO.search(" \n" * 50000 + "x")
        self.assertLess(time.monotonic() - started, 1)


class SecurityTests(unittest.TestCase):
    MOVED = [
        {"id": "marin-os", "name": "MarinOS", "url": "https://os.marincounty.gov/"},
        {"id": "marin-data", "name": "Marin Data", "url": "https://data.example.gov/marin/"},
        {"id": "marin-a", "name": "A", "url": f"{OLD}/marin-a/"},
    ]

    def test_addresses_follow_the_catalog_and_the_layout_is_kept(self):
        text = ('{\n  "csp": {\n    "directives": {\n      "connect-src": ["\'self\'", "' + OLD + '/marin-os/catalog.json", "' + OLD
                + '/marin-data/data/", "https://data.marincounty.gov"]\n    }\n  },\n  "data": {\n    "externalDataSources": ["' + OLD
                + '/marin-os/catalog.json"]\n  }\n}\n')
        changed = install.security_with_sites(text, self.MOVED)
        self.assertIn('["\'self\'", "https://os.marincounty.gov/catalog.json", "https://data.example.gov/marin/data/", "https://data.marincounty.gov"]', changed)
        self.assertIn('"externalDataSources": ["https://os.marincounty.gov/catalog.json"]', changed)
        self.assertEqual(install.security_with_sites(changed, self.MOVED), changed)

    def test_a_bare_marinos_domain_becomes_every_catalog_domain(self):
        text = json.dumps({"csp": {"directives": {"connect-src": ["'self'", OLD]}}})
        changed = json.loads(install.security_with_sites(text, self.MOVED))
        self.assertEqual(changed["csp"]["directives"]["connect-src"],
                         ["'self'", "https://os.marincounty.gov", "https://data.example.gov", OLD])

    def test_an_address_already_listed_is_not_repeated(self):
        text = json.dumps({"csp": {"directives": {"connect-src": [f"{OLD}/marin-os/catalog.json", "https://os.marincounty.gov/catalog.json"]}}})
        changed = json.loads(install.security_with_sites(text, self.MOVED))
        self.assertEqual(changed["csp"]["directives"]["connect-src"], ["https://os.marincounty.gov/catalog.json"])

    def test_other_addresses_and_unreadable_files_are_left_alone(self):
        text = json.dumps({"csp": {"directives": {"connect-src": ["https://data.marincounty.gov", f"{OLD}/marin-gone/x.json"]}}})
        self.assertEqual(install.security_with_sites(text, self.MOVED), text)
        self.assertEqual(install.security_with_sites("keep security", self.MOVED), "keep security")


class SyncTests(unittest.TestCase):
    def test_the_copy_keeps_ids_names_addresses_and_unlisted(self):
        catalog = [{"id": "marin-os", "name": "MarinOS", "url": f"{OLD}/marin-os/", "unlisted": True, "icon": {}, "status": "beta"},
                   {"id": "marin-data", "name": "Marin Data", "url": f"{OLD}/marin-data/", "unlisted": True}]
        self.assertEqual(sync.sites_from(catalog), [
            {"id": "marin-os", "name": "MarinOS", "url": f"{OLD}/marin-os/", "unlisted": True},
            {"id": "marin-data", "name": "Marin Data", "url": f"{OLD}/marin-data/", "unlisted": True}])

    def test_a_catalog_without_marinos_or_data_or_with_a_bad_address_fails(self):
        with self.assertRaises(SystemExit):
            sync.sites_from([{"id": "marin-os", "name": "MarinOS", "url": f"{OLD}/marin-os/"}])
        with self.assertRaises(SystemExit):
            sync.sites_from([{"id": "marin-os", "name": "MarinOS", "url": "http://x/"}, {"id": "marin-data", "name": "D", "url": f"{OLD}/d/"}])

    def test_the_shell_copy_matches_its_catalog_address(self):
        self.assertIsNone(sync.catalog_url_problem(json.loads((ROOT / "src/sites.json").read_text())))


if __name__ == "__main__":
    unittest.main()
