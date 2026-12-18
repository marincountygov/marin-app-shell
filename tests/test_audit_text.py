#!/usr/bin/env python3
"""Unit test of scripts/audit-text.py: it lists words typed into pages, scripts and build scripts, leaves out generated
blocks, data-text places, code-only strings and allowed lines, and holds an app to its baseline."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("audit_text", Path(__file__).resolve().parents[1] / "scripts/audit-text.py")
audit_text = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_text)

PAGE = """<!doctype html><html lang="en"><head><title>Marin Zipper | Marin County</title></head><body>
<noscript><p data-text="page.noscript">Turn on JavaScript to use Marin Zipper.</p></noscript>
<h2>Drop files anywhere on this page</h2>
<button type="button" aria-label="Clear files" data-icon="x"></button>
<button type="button" data-text-aria-label="action.copyLink" aria-label="Clear files"></button>
<!-- BEGIN generated tabs: mode -->
<div role="tablist"><button>Create ZIP</button></div>
<!-- END generated tabs -->
<!-- text-audit: allow (a sample the person copies) -->
<p>Sample text</p>
<svg aria-hidden="true"><text>Icon words</text></svg>
</body></html>
"""
SCRIPT = """const words = `${count} files selected.`;
if (event.key === "Escape") close();
console.warn("Something went wrong.");
throw new Error("Missing the table.");
status.textContent = "Couldn't read the file.";
element.querySelector(".tab-list");
const label = marinText("status.ready");
const pattern = /"Quoted words"/g;
const fine = `${value.replace(/"/g, '""')}`;
const note = `${name} home page`;
if (types.includes("Files")) drop();
throw new DOMException("The operation was aborted.", "AbortError");
"""
BUILD = '''"""Build the pages. A docstring is for developers."""
import sys
print("Wrote the pages.")
TITLE = "Mentions over time"
if kind == "Top sources":
    pass
'''


class AuditTextTests(unittest.TestCase):
    def app(self, files: dict) -> Path:
        root = Path(tempfile.mkdtemp())
        for name, text in files.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text(text)
        return root

    def test_finds_typed_words_and_skips_the_rest(self):
        found, missing = audit_text.audit(self.app({"index.html": PAGE, "assets/app.js": SCRIPT, "scripts/build-pages.py": BUILD}))
        texts = sorted(text for _, text in found)
        self.assertEqual(texts, sorted(["Drop files anywhere on this page", "Clear files", "{…} files selected.",
                                        "Couldn't read the file.", "{…} home page", "Mentions over time"]), texts)
        self.assertEqual(missing, [])

    def test_the_item_an_action_group_names_is_listed(self):
        page = '<marin-actions item="the meeting summary"></marin-actions><marin-actions data-text-item="page.loading" item="x"></marin-actions>'
        found, _ = audit_text.audit(self.app({"index.html": page}))
        self.assertEqual([text for _, text in found], ["the meeting summary"])

    def test_a_sentence_with_an_example_and_an_app_error_helper_are_listed(self):
        script = ('setFieldError(input, line, "Choose an image smaller than 2 MB.");\n'
                  'const bad = { error: "Enter a full web address, such as https://www.marincounty.gov/." };\n'
                  'const hex = "Enter six letters or numbers, such as #1f1f1f.";\n'
                  'throw new Error("Not shown to anyone.");\n'
                  'const pick = "a[href^=\'https://\']";\n')
        found, _ = audit_text.audit(self.app({"assets/app.js": script}))
        self.assertEqual(sorted(text for _, text in found), sorted(["Choose an image smaller than 2 MB.",
            "Enter a full web address, such as https://www.marincounty.gov/.", "Enter six letters or numbers, such as #1f1f1f."]))

    def test_a_data_text_key_in_no_list_is_listed(self):
        page = '<p data-text="page.nothing"></p><p data-text="page.loading"></p>'
        _, missing = audit_text.audit(self.app({"index.html": page}))
        self.assertEqual(missing, ['index.html: data-text key "page.nothing" is in no word list'])

    def test_the_baseline_only_goes_down(self):
        root = self.app({"index.html": "<p>Old words</p><p>More words</p>"})
        audit_text.write_baseline(root, audit_text.audit(root)[0])
        self.assertEqual(audit_text.problems(root)[0], [])
        (root / "index.html").write_text("<p>Old words</p><p>More words</p><p>New words</p>")
        self.assertEqual(audit_text.problems(root)[0], ['index.html: "New words"'])
        (root / "index.html").write_text("<p>Old words</p>")
        self.assertEqual(audit_text.problems(root)[0], ['text-baseline.json: "More words" in index.html is fixed; remove it from the baseline'])

    def test_the_shell_script_has_no_typed_words(self):
        shell = Path(__file__).resolve().parents[1]
        found = [*audit_text.audit_js(shell / "src/marinos.js", "src/marinos.js"),
                 *audit_text.audit_js(shell / "src/reports-core.js", "src/reports-core.js"),
                 *audit_text.audit_js(shell / "src/text-core.js", "src/text-core.js")]
        self.assertEqual(found, [])

    def test_patterns_stay_fast_on_long_runs(self):
        import time
        # The old pattern took seconds at 24 repeats and doubled with every one more.
        for line in ("ab" + " ," * 40 + " x", "ab" + "," * 40 + " ", "Ab" + " ," * 5000, "ab" + ", " * 5000 + "x"):
            start = time.monotonic()
            audit_text.SENTENCE.search(line)
            audit_text.PROSE.match(line)
            self.assertLess(time.monotonic() - start, 0.5, f"slow pattern on {line[:12]!r}…")


if __name__ == "__main__":
    unittest.main(verbosity=0)
