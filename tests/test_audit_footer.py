#!/usr/bin/env python3
"""Unit test of scripts/audit-footer.py: what it lists and what it lets through."""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("audit_footer", Path(__file__).resolve().parents[1] / "scripts/audit-footer.py")
audit_footer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_footer)

HOME = '<html><body><script src="vendor/marinos/marinos.js"></script><main id="main"></main><marin-app-info app-name="A"></marin-app-info><marin-app-footer app-name="A"></marin-app-footer></body></html>'


class AuditFooterTests(unittest.TestCase):
    def audit(self, files: dict) -> list:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name, text in files.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text)
            return audit_footer.audit(root)

    def test_the_shared_footer_passes(self):
        self.assertEqual(self.audit({"index.html": HOME}), [])

    def test_a_page_below_home_needs_app_url_or_its_own_info(self):
        page = '<html><script src="marinos.js"></script><main></main><marin-app-footer app-name="A"></marin-app-footer></html>'
        self.assertEqual(len(self.audit({"index.html": HOME, "places/x.html": page})), 1)
        ok = '<html><script src="marinos.js"></script><main></main><marin-app-footer app-name="A" app-url="../"></marin-app-footer></html>'
        self.assertEqual(self.audit({"index.html": HOME, "places/x.html": ok}), [])
        own = '<html><script src="marinos.js"></script><main></main><marin-app-info app-name="A"></marin-app-info><marin-app-footer app-name="A"></marin-app-footer></html>'
        self.assertEqual(self.audit({"index.html": HOME, "docs-pages/x.html": own}), [])

    def test_a_hand_built_footer_and_feedback_are_listed(self):
        page = '<html><script src="marinos.js"></script><main></main><footer class="site-footer"></footer><a class="app-feedback" href="https://x.test">Feedback</a></html>'
        found = self.audit({"places/x.html": page})
        self.assertTrue(any("no <marin-app-footer>" in p for p in found))
        self.assertTrue(any("own footer" in p for p in found))

    def test_a_footer_inside_a_dialog_or_article_is_not_a_page_footer(self):
        page = HOME.replace("</body>", "<dialog><article><footer><button>Close</button></footer></article></dialog></body>")
        self.assertEqual(self.audit({"index.html": page}), [])
        own = HOME.replace("</body>", '<footer role="contentinfo"></footer></body>')
        self.assertEqual(len(self.audit({"index.html": own})), 1)

    def test_the_retired_feedback_tag_is_listed(self):
        self.assertEqual(len(self.audit({"index.html": HOME.replace("</body>", "<marin-app-feedback></marin-app-feedback></body>")})), 1)

    def test_a_feedback_url_must_be_https(self):
        bad = HOME.replace('app-name="A"></marin-app-footer>', 'app-name="A" feedback-url="http://x.test/f"></marin-app-footer>')
        self.assertEqual(len(self.audit({"index.html": bad})), 1)
        good = HOME.replace('app-name="A"></marin-app-footer>', 'app-name="A" feedback-url="https://x.test/f"></marin-app-footer>')
        self.assertEqual(self.audit({"index.html": good}), [])

    def test_platform_name_and_hide_platform_link_outside_marinos_are_listed(self):
        named = HOME.replace('app-name="A"></marin-app-footer>', 'app-name="A" platform-name="X"></marin-app-footer>')
        self.assertIn("platform-name", " ".join(self.audit({"index.html": named})))
        hidden = HOME.replace('app-name="A"></marin-app-footer>', 'app-name="A" hide-platform-link></marin-app-footer>')
        self.assertIn("hide-platform-link", " ".join(self.audit({"index.html": hidden})))
        marinos = HOME.replace('app-name="A"></marin-app-footer>', 'app-name="MarinOS" hide-platform-link></marin-app-footer>')
        self.assertEqual(self.audit({"index.html": marinos}), [])

    def test_a_page_without_main_and_vendored_files_are_skipped(self):
        self.assertEqual(self.audit({"redirect.html": "<html>moved</html>", "stub.html": "<html><main>moved</main></html>", "vendor/x/index.html": "<main></main>"}), [])

    def test_a_generator_that_writes_retired_footer_markup_is_listed(self):
        old = 'const f = `<footer class="site-footer"></footer>`;'
        found = self.audit({"index.html": HOME, "scripts/build.js": old + "\n"})
        self.assertEqual(len(found), 1)
        self.assertIn("scripts/build.js:1", found[0])
        self.assertEqual(self.audit({"index.html": HOME, "scripts/build.js": old + " // audit-footer: allow\n"}), [])
        self.assertEqual(self.audit({"index.html": HOME, "scripts/build.js": "const f = `<marin-app-footer></marin-app-footer>`;\n"}), [])

    def test_app_code_that_names_the_retired_feedback_tag_is_listed(self):
        found = self.audit({"index.html": HOME, "assets/app.css": "body > marin-app-feedback[hidden] { display: none; }\n"})
        self.assertEqual(len(found), 1)
        self.assertIn("assets/app.css:1", found[0])
        self.assertEqual(self.audit({"index.html": HOME, "tests/x.js": "marin-app-feedback\n", "vendor/x.css": "marin-app-feedback\n"}), [])


if __name__ == "__main__":
    unittest.main()
