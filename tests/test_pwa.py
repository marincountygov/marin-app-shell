#!/usr/bin/env python3
"""Install, offline and updates (marin.yml pwa:): the settings reader, the file list, the icons, install.py and audit-pwa.py."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
from marin_errors import AssetError
from marin_manifest import parse_manifest, read_pwa, short_name_for
import marin_pwa
import install as installer
import test_release  # its setUp builds a shell with test fonts; imported as a module so its own tests do not run here

SPEC = importlib.util.spec_from_file_location("audit_pwa", ROOT / "scripts/audit-pwa.py")
audit_pwa = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_pwa)

YML = """schema: 1
project:
  name: Meeting Meter
  description: Estimate what County meetings cost
  repo: marin-meeting-meter
platform:
  shell: 1.0.1
"""
ICON = {"viewBox": "0 0 24 24", "markup": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/><rect x="3" y="3" width="6" height="6" rx="1"/><path d="M4 20a2 2 0 0 1 2-2h1a1 1 0 011 1"/>'}
PAGE = """<!doctype html><html><head>
<link rel="stylesheet" href="vendor/marinos/marinos.css"><link rel="stylesheet" href="assets/app.css">
<link rel="canonical" href="https://example.org/">
<script src="vendor/marinos/marinos.js" defer></script><script src="assets/app.js" defer></script>
<script src="https://example.org/outside.js"></script></head>
<body><main id="main"><img src="assets/logo.svg" alt=""></main></body></html>"""


def yml(extra: str = "") -> bytes:
    return (YML + extra).encode()


class SettingsTests(unittest.TestCase):
    def test_no_block_means_not_set_up(self):
        self.assertIsNone(read_pwa(yml()))

    def test_defaults(self):
        settings = read_pwa(yml("pwa:\n  offline: full\n"))
        self.assertEqual((settings.install, settings.offline, settings.short_name, settings.repo),
                         (True, "full", "Meter", "marin-meeting-meter"))
        settings = read_pwa(yml("pwa:\n  install: false\n"))
        self.assertEqual((settings.install, settings.offline), (False, "none"))

    def test_short_name(self):
        self.assertEqual(short_name_for("Marin Emergency"), "Emergency")
        self.assertEqual(short_name_for("Marin CSV"), "Marin CSV")
        self.assertEqual(short_name_for("Supercalifragilistic"), "Supercalifra")
        self.assertEqual(read_pwa(yml("pwa:\n  short_name: Meter Two\n")).short_name, "Meter Two")

    def test_bad_settings_are_refused(self):
        for extra in ("pwa:\n  offline: sometimes\n", "pwa:\n  install: yes\n", "pwa:\n  colour: blue\n",
                      "pwa:\n  short_name: Much Too Long Name\n", "pwa: full\n"):
            with self.subTest(extra=extra), self.assertRaises(AssetError):
                read_pwa(yml(extra))

    def test_shell_version_reading_is_unchanged(self):
        self.assertEqual(parse_manifest(yml("pwa:\n  offline: full\n")).version, "1.0.1")


class IconTests(unittest.TestCase):
    def test_brand_color_is_marin_blue(self):
        css = (ROOT / "vendor/marin-ui/app-brand.css").read_text(encoding="utf-8")
        self.assertEqual(re.search(r"--marin-blue:\s*(#[0-9a-f]{6})", css).group(1), marin_pwa.BRAND_COLOR)

    def test_icon_is_drawn_and_reads_back(self):
        data = marin_pwa.png(marin_pwa.draw_icon(ICON, 64, 0.625), 64)
        width, height, pixels = marin_pwa.read_png(data)
        self.assertEqual((width, height, len(pixels)), (64, 64, 64 * 64 * 3))
        self.assertIn(bytes([255, 255, 255]), pixels)  # the art
        self.assertEqual(pixels[:3], bytes([7, 119, 207]))  # the brand color in the corner
        self.assertTrue(marin_pwa.same_icon(data, data))
        self.assertFalse(marin_pwa.same_icon(data, marin_pwa.png(marin_pwa.draw_icon(ICON, 64, 0.5), 64)))

    def test_maskable_art_stays_in_the_safe_circle(self):
        size = 128
        rows = marin_pwa.draw_icon(ICON, size, 0.5)
        for y, row in enumerate(rows):
            for x, value in enumerate(row):
                if value:
                    self.assertLessEqual(((x + 0.5 - size / 2) ** 2 + (y + 0.5 - size / 2) ** 2) ** 0.5, size * 0.4)

    def test_every_path_command(self):
        lines = marin_pwa.path_lines("M1 1L2 2H3V3C4 4 5 5 6 6S7 7 8 8Q9 9 10 10T11 11A1 1 0 0 1 12 12Zm1 1l1 1h1v1c1 1 1 1 1 1s1 1 1 1q1 1 1 1t1 1a1 1 0 011 1z")
        self.assertTrue(lines and all(len(line) > 1 for line in lines))
        with self.assertRaises(AssetError):
            marin_pwa.path_lines("M1 1L2")


class AppTests(unittest.TestCase):
    """A small app on disk, with the shell's own dist/ as its installed vendor/marinos/."""

    def setUp(self):
        import tempfile, shutil
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.app = Path(self.temp.name)
        files = {
            "marin.yml": YML.replace("1.0.1", (ROOT / "SHELL_VERSION").read_text().strip()) + "pwa:\n  offline: full\n",
            "index.html": PAGE, "about.html": PAGE.replace("assets/app.js", "assets/about.js"),
            "assets/app.css": "body { background: url('img/back.png'); } .x { background: url(https://example.org/a.png) }",
            "assets/img/back.png": "png", "assets/logo.svg": "<svg/>",
            "assets/app.js": 'fetch("data/items.json"); const unused = "data/missing.json";',
            "assets/about.js": "import { a } from './util.js';\nimport { b } from '../lib/helper.js';",
            "assets/util.js": "", "lib/helper.js": "", "data/items.json": "[]",
            "catalog-entry.json": json.dumps({"icon": ICON}),
            "security.json": json.dumps({"csp": {"directives": {"default-src": ["'self'"]}}}),
            "tests/browser_smoke.py": "", "vendor/fonts/Jost-wght.ttf": "font",
        }
        for name, text in files.items():
            (self.app / name).parent.mkdir(parents=True, exist_ok=True)
            (self.app / name).write_text(text)
        shutil.copytree(ROOT / "dist", self.app / "vendor/marinos")

    def write_files(self):
        settings = read_pwa((self.app / "marin.yml").read_bytes())
        template = (self.app / "vendor/marinos/pwa-worker.js").read_text()
        version = json.loads((self.app / "vendor/marinos/manifest.json").read_text())["shellVersion"]
        for path, data in marin_pwa.generate(self.app, settings, template, version).items():
            (self.app / path).parent.mkdir(parents=True, exist_ok=True)
            (self.app / path).write_bytes(data)

    def config(self) -> dict:
        text = (self.app / "sw.js").read_text()
        return json.loads(text[text.index("const CONFIG = ") + 15:text.index(";\nconst PREFIX")])

    def test_file_list_is_what_the_pages_load(self):
        files = marin_pwa.file_list(self.app, "full")
        self.assertEqual(files[0], "./")
        for path in ("about.html", "assets/app.css", "assets/app.js", "assets/about.js", "assets/img/back.png",
                     "assets/logo.svg", "data/items.json", "vendor/marinos/marinos.css", "vendor/marinos/marinos.js",
                     "vendor/fonts/Jost-wght.ttf", "marin.yml", "assets/util.js", "lib/helper.js"):
            self.assertIn(path, files)
        for path in ("index.html", "sw.js", "data/missing.json", "tests/browser_smoke.py", "catalog-entry.json"):
            self.assertNotIn(path, files)
        # The page's outside script and the style's outside picture are not saved: every entry is a file in the app.
        self.assertTrue(all(f == "./" or (self.app / f).is_file() for f in files))
        self.assertNotIn("outside.js", [f.rsplit("/", 1)[-1] for f in files])
        shell = marin_pwa.file_list(self.app, "shell")
        self.assertNotIn("data/items.json", shell)
        self.assertNotIn("marin.yml", shell)
        self.assertIn("assets/app.js", shell)

    def test_generated_files(self):
        self.write_files()
        manifest = json.loads((self.app / "manifest.webmanifest").read_text())
        self.assertEqual((manifest["start_url"], manifest["scope"], manifest["display"], manifest["short_name"]),
                         ("./", "./", "standalone", "Meter"))
        self.assertEqual(sorted(i["sizes"] for i in manifest["icons"]), ["192x192", "512x512", "512x512"])
        self.assertTrue(all((self.app / i["src"]).is_file() for i in manifest["icons"]))
        config = self.config()
        self.assertEqual((config["repo"], config["mode"]), ("marin-meeting-meter", "full"))
        self.assertTrue(config["version"].startswith(json.loads((self.app / "vendor/marinos/manifest.json").read_text())["shellVersion"] + "-"))
        self.assertTrue((self.app / "sw.js").read_text().startswith(marin_pwa.GENERATED_MARK))
        self.assertEqual(marin_pwa.read_png((self.app / "pwa/apple-touch-icon.png").read_bytes())[:2], (180, 180))

    def test_the_version_changes_with_the_file_list_and_mode(self):
        self.write_files()
        first = self.config()["version"]
        self.write_files()
        self.assertEqual(self.config()["version"], first)
        (self.app / "assets/app.js").write_text('fetch("data/items.json"); fetch("data/more.json");')
        (self.app / "data/more.json").write_text("[]")
        self.write_files()
        self.assertNotEqual(self.config()["version"], first)

    def test_audit_passes_when_current(self):
        self.write_files()
        self.assertEqual(audit_pwa.audit(self.app), [])

    def test_the_apps_own_audit_leaves_vendor_unchanged(self):
        # An app runs the audit from vendor/marinos/, whose files must match the shell manifest.
        import subprocess
        self.write_files()
        result = subprocess.run([sys.executable, str(self.app / "vendor/marinos/audit-pwa.py"), str(self.app), "--fail"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse((self.app / "vendor/marinos/__pycache__").exists())

    def test_audit_lists_drift(self):
        self.write_files()
        (self.app / "assets/new.js").write_text("")
        (self.app / "index.html").write_text(PAGE.replace("</head>", '<script src="assets/new.js"></script></head>'))
        self.assertEqual(len(audit_pwa.audit(self.app)), 1)
        self.assertIn("sw.js: out of date", audit_pwa.audit(self.app)[0])

    def test_audit_lists_missing_and_edited_files(self):
        self.write_files()
        (self.app / "pwa/icon-192.png").unlink()
        (self.app / "manifest.webmanifest").write_text("{}")
        problems = audit_pwa.audit(self.app)
        self.assertTrue(any(p.startswith("pwa/icon-192.png: missing") for p in problems))
        self.assertTrue(any(p.startswith("manifest.webmanifest: out of date") for p in problems))

    def test_audit_lists_an_apps_own_worker(self):
        (self.app / "sw.js").write_text("self.addEventListener('fetch', () => {});")
        self.assertIn("the app's own worker", audit_pwa.audit(self.app)[0])

    def test_audit_lists_files_pwa_no_longer_asks_for(self):
        self.write_files()
        (self.app / "marin.yml").write_text((self.app / "marin.yml").read_text().replace("pwa:\n  offline: full\n", "pwa:\n  install: false\n  offline: full\n"))
        problems = audit_pwa.audit(self.app)
        self.assertIn("manifest.webmanifest: pwa: install is false, so remove it", problems)
        (self.app / "marin.yml").write_text(YML)
        self.assertIn("no longer has", audit_pwa.audit(self.app)[0])

    def test_audit_lists_a_policy_that_blocks(self):
        self.write_files()
        (self.app / "security.json").write_text(json.dumps({"csp": {"directives": {"default-src": ["'self'"], "worker-src": ["'none'"]}}}))
        (self.app / "about.html").write_text(PAGE.replace("<head>", "<head><meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; script-src 'self'\">"))
        problems = audit_pwa.audit(self.app)
        self.assertIn("security.json: the content policy blocks the worker (worker-src, or the script-src it falls back to, needs 'self')", problems)
        self.assertIn("about.html: the content policy blocks the manifest (manifest-src or default-src needs 'self')", problems)

    def test_app_without_pwa_has_nothing_to_check(self):
        (self.app / "marin.yml").write_text(YML)
        (self.app / "sw.js").write_text("// an app's own worker\n")
        self.assertEqual(audit_pwa.audit(self.app), [])

    def test_audit_needs_a_catalog_icon(self):
        (self.app / "catalog-entry.json").unlink()
        self.assertIn("catalog-entry.json", audit_pwa.audit(self.app)[0])


class InstallTests(unittest.TestCase):
    setUp = test_release.ReleaseTests.setUp
    run_install = test_release.ReleaseTests.run_install

    def prepare(self, extra: str):
        (self.app / "marin.yml").write_text(YML + extra)
        (self.app / "index.html").write_text(PAGE)
        (self.app / "catalog-entry.json").write_text(json.dumps({"icon": ICON}))

    def test_install_writes_the_files_and_the_audit_passes(self):
        self.prepare("pwa:\n  offline: shell\n")
        self.run_install(source=self.ui)
        for path in ("sw.js", "manifest.webmanifest", *marin_pwa.ICONS):
            self.assertTrue((self.app / path).is_file(), path)
        self.assertEqual(audit_pwa.audit(self.app), [])
        before = test_release.snapshot(self.app)
        self.run_install(source=self.ui)
        self.assertEqual(test_release.snapshot(self.app), before)

    def test_install_without_pwa_writes_none(self):
        self.prepare("")
        self.run_install(source=self.ui)
        self.assertFalse((self.app / "sw.js").exists() or (self.app / "manifest.webmanifest").exists())

    def test_install_false_writes_only_the_worker(self):
        self.prepare("pwa:\n  install: false\n  offline: full\n")
        self.run_install(source=self.ui)
        self.assertTrue((self.app / "sw.js").is_file())
        self.assertFalse((self.app / "manifest.webmanifest").exists() or (self.app / "pwa").exists())

    def test_an_apps_own_worker_is_never_overwritten(self):
        self.prepare("pwa:\n  offline: full\n")
        (self.app / "sw.js").write_text("// the app's own\n")
        before = test_release.snapshot(self.app)
        with self.assertRaises(AssetError), contextlib.redirect_stdout(io.StringIO()):
            installer.install(self.app, self.ui, root=self.root)
        self.assertEqual(test_release.snapshot(self.app), before)


if __name__ == "__main__":
    unittest.main()
