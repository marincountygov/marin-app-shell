#!/usr/bin/env python3
"""Unit test of scripts/build-text.py: it fills data-text places and tab lists from the word lists, writes the app's list
for marinText, and finds a key no list has, an app that changes shell wording, a label not in sentence case, a tab with no
panel and a translation that does not match its English. It draws form.json fields and finds a group drawn on no page or
twice, a field id used twice and a starting value that is not a choice."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("build_text", Path(__file__).resolve().parents[1] / "scripts/build-text.py")
build_text = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build_text)

PAGE = ('<!doctype html><html lang="en"><head>\n'
        '    <!-- BEGIN generated text: python3 vendor/marinos/build-text.py . -->\n'
        '    <!-- END generated text -->\n'
        '</head><body>\n'
        '<noscript><p data-text="page.noscript">old words</p></noscript>\n'
        '<h2 data-text="page.start"></h2>\n'
        '<button type="button" data-text-aria-label="action.clear" data-text-title="action.clear" title="x"></button>\n'
        '<p data-text="status.files" data-text-values=\'{"count": 1}\'></p>\n'
        '    <!-- BEGIN generated tabs: mode -->\n'
        '    <!-- END generated tabs -->\n'
        '<div id="panel-create" role="tabpanel" aria-labelledby="tab-create"></div>\n'
        '<div id="panel-extract" role="tabpanel" aria-labelledby="tab-extract" hidden></div>\n'
        '</body></html>\n')
TEXT = {"schemaVersion": "1.0.0", "lang": "en", "text": {
    "page.start": "Start here", "action.clear": "Clear files", "tabs.mode": "ZIP mode", "tabs.create": "Create ZIP",
    "tabs.extract": "Extract ZIP", "status.files": {"one": "{count} file", "other": "{count} files"}}}
TABS = {"schemaVersion": "1.0.0", "lists": [{"id": "mode", "label": "tabs.mode", "tabs": [
    {"id": "create", "text": "tabs.create", "icon": "file-archive"}, {"id": "extract", "text": "tabs.extract"}]}]}


class BuildTextTests(unittest.TestCase):
    def app(self, text=TEXT, tabs=TABS, page=PAGE, extra=None) -> Path:
        root = Path(tempfile.mkdtemp())
        (root / "index.html").write_text(page)
        (root / "marin.yml").write_text("schema: 1\nproject:\n  name: Marin Zipper\n  repo: marin-zipper\n")
        if text is not None:
            (root / "text.json").write_text(json.dumps(text, ensure_ascii=False))
        if tabs is not None:
            (root / "tabs.json").write_text(json.dumps(tabs))
        for name, data in (extra or {}).items():
            (root / name).write_text(json.dumps(data, ensure_ascii=False))
        return root

    def test_fills_words_tabs_and_list_then_check_passes(self):
        root = self.app()
        problems, _, _ = build_text.run(root, check=True)
        self.assertEqual(problems, ["index.html does not match the word lists; run python3 vendor/marinos/build-text.py ."])
        self.assertEqual(build_text.run(root, check=False)[0], [])
        page = (root / "index.html").read_text()
        self.assertIn('<p data-text="page.noscript">Turn on JavaScript to use Marin Zipper.</p>', page)
        self.assertIn('<h2 data-text="page.start">Start here</h2>', page)
        self.assertIn('title="Clear files"', page)
        self.assertIn('aria-label="Clear files"', page)
        self.assertIn(">1 file</p>", page)
        self.assertIn('<div class="tab-list" role="tablist" aria-label="ZIP mode" data-tabs="mode">', page)
        self.assertIn('id="tab-create" data-tab="create" aria-controls="panel-create" aria-selected="true" data-icon="file-archive">Create ZIP</button>', page)
        self.assertIn('aria-selected="false" tabindex="-1">Extract ZIP</button>', page)
        self.assertIn('<script type="application/json" id="marin-text">{"lang":"en","text":{"page.start":"Start here"', page)
        self.assertEqual(build_text.run(root, check=True)[0], [])

    def test_a_key_in_no_list_is_listed(self):
        root = self.app(page=PAGE.replace('"page.start"', '"page.missing"'))
        self.assertIn('index.html: data-text="page.missing" is in no word list', build_text.run(root, check=True)[0])

    def test_an_app_cannot_change_shell_wording_except_where_allowed(self):
        text = json.loads(json.dumps(TEXT))
        text["text"]["status.filtersReset"] = "Cleared."
        text["text"]["empty.things"] = "No {things} yet."
        problems = build_text.run(self.app(text=text), check=True)[0]
        self.assertIn('text.json: "status.filtersReset" is the shell\'s wording and cannot be changed by an app', problems)
        self.assertFalse(any("empty.things" in p for p in problems))

    def test_labels_are_in_sentence_case_and_have_no_period(self):
        text = json.loads(json.dumps(TEXT))
        text["text"]["action.clear"] = "Clear All Files"
        text["text"]["tabs.create"] = "Create."
        problems = build_text.run(self.app(text=text), check=True)[0]
        self.assertTrue(any('action.clear: "Clear All Files" is not in sentence case' in p for p in problems), problems)
        self.assertTrue(any("tabs.create" in p and "no period" in p for p in problems), problems)

    def test_a_tab_needs_a_panel_and_a_known_key(self):
        problems = build_text.run(self.app(page=PAGE.replace('id="panel-extract"', 'id="other"')), check=True)[0]
        self.assertTrue(any('the tab "extract" has no panel' in p for p in problems), problems)
        tabs = json.loads(json.dumps(TABS))
        tabs["lists"][0]["tabs"][1]["text"] = "tabs.unknown"
        self.assertIn('tabs.json: mode names "tabs.unknown", which is in no word list', build_text.run(self.app(tabs=tabs), check=True)[0])

    def test_a_translation_has_the_same_keys_and_slots(self):
        spanish = {"schemaVersion": "1.0.0", "lang": "es", "translationOf": "text.json", "text": {
            "page.start": {"text": "Empiece aquí", "from": build_text.fingerprint("Start here")},
            "action.clear": "Borrar archivos", "tabs.mode": "Modo ZIP", "tabs.create": "Crear ZIP",
            "status.files": {"one": "{n} archivo", "other": "{n} archivos"}, "page.extra": "Otro"}}
        problems, notes, _ = build_text.run(self.app(extra={"text.es.json": spanish}), check=True)
        self.assertIn('text.es.json: "tabs.extract" is in text.json but not translated', problems)
        self.assertIn('text.es.json: "page.extra" is not in text.json', problems)
        self.assertTrue(any('"status.files" has the slots' in p for p in problems), problems)
        self.assertFalse(any('"page.start"' in n for n in notes), notes)
        self.assertTrue(any('"action.clear" was translated from other English' in n for n in notes), notes)

    def test_without_text_json_the_shell_words_fill_the_page(self):
        page = '<html><body><p data-text="page.loading"></p></body></html>\n'
        root = self.app(text=None, tabs=None, page=page)
        self.assertEqual(build_text.run(root, check=False)[0], [])
        self.assertIn(">Loading Marin Zipper…</p>", (root / "index.html").read_text())

    def test_fills_the_item_a_marin_actions_acts_on(self):
        page = '<html><body><marin-actions context="section" data-text-item="page.start"></marin-actions></body></html>\n'
        root = self.app(text=None, tabs=None, page=page.replace("page.start", "page.thisApp"))
        self.assertEqual(build_text.run(root, check=False)[0], [])
        self.assertIn('data-text-item="page.thisApp" item="', (root / "index.html").read_text())

    def test_the_shell_word_list_passes(self):
        self.assertEqual(build_text.run(Path(__file__).resolve().parents[1], check=True)[0], [])


FORM_PAGE = ('<!doctype html><html lang="en"><head>\n'
             '    <!-- BEGIN generated text: python3 vendor/marinos/build-text.py . -->\n'
             '    <!-- END generated text -->\n'
             '</head><body><form novalidate>\n'
             '      <!-- BEGIN generated form: link -->\n'
             '      <!-- END generated form -->\n'
             '</form></body></html>\n')
FORM_TEXT = {"schemaVersion": "1.0.0", "lang": "en", "text": {
    "form.url.label": "Web address", "form.url.placeholder": "https://www.marincounty.gov/", "form.level.label": "Staff level",
    "form.level.more": "Moves between two pay rates.", "form.level.low": "Support", "form.level.high": "Director",
    "form.mode.label": "Mode", "form.mode.set.label": "Set duration", "form.mode.live.label": "Live timer",
    "form.hours.label": "Hours", "form.clear.label": "Transparent background", "form.clear.help": "Use it on a light page.",
    "form.rate.label": "Rate (%)"}}
FORM = {"schemaVersion": "1.0.0", "forms": [{"id": "link", "fields": [
    {"id": "url", "type": "url", "label": "form.url.label", "placeholder": "form.url.placeholder", "required": True, "error": True, "autocomplete": "url"},
    {"id": "level", "type": "range", "label": "form.level.label", "more": "form.level.more", "min": 0, "max": 100, "value": 50,
     "ends": {"min": "form.level.low", "max": "form.level.high"}},
    {"id": "mode", "type": "radio", "label": "form.mode.label", "value": "live", "choices": [
        {"value": "set", "label": "form.mode.set.label"}, {"value": "live", "label": "form.mode.live.label"}]},
    {"id": "hours", "type": "number", "label": "form.hours.label", "min": 0, "max": 999, "step": 1, "value": 1},
    {"id": "rate", "type": "number", "label": "form.rate.label", "min": 0, "step": 0.1, "value": 138},
    {"id": "clear", "type": "checkbox", "label": "form.clear.label", "help": "form.clear.help"}]}]}


class FormTests(unittest.TestCase):
    def app(self, form=FORM, page=FORM_PAGE) -> Path:
        root = Path(tempfile.mkdtemp())
        (root / "index.html").write_text(page)
        (root / "marin.yml").write_text("schema: 1\nproject:\n  name: Marin QR\n")
        (root / "text.json").write_text(json.dumps(FORM_TEXT))
        (root / "form.json").write_text(json.dumps(form))
        return root

    def test_draws_fields_then_check_passes(self):
        root = self.app()
        self.assertEqual(build_text.run(root, check=False)[0], [])
        self.assertEqual(build_text.run(root, check=True)[0], [])
        page = (root / "index.html").read_text()
        self.assertIn('<label for="url">Web address <span class="app-required" aria-hidden="true">required</span></label>', page)
        self.assertIn('<input id="url" name="url" type="url" autocomplete="url" placeholder="https://www.marincounty.gov/" '
                      'autocapitalize="none" spellcheck="false" aria-describedby="url-error" required>', page)
        self.assertIn('<p id="url-error" class="app-error" role="alert" hidden></p>', page)
        self.assertIn('aria-controls="level-more" aria-label="More about Staff level" title="More about Staff level" data-field-more>', page)
        self.assertIn('<input id="level" name="level" type="range" min="0" max="100" value="50">', page)
        self.assertIn('<div class="app-range__ends" aria-hidden="true"><span>Support</span> <span>Director</span></div>', page)
        self.assertIn('<div id="level-more" class="app-field__more-panel" hidden><p>Moves between two pay rates.</p></div>', page)
        self.assertIn('<fieldset class="app-field app-choices" data-field="mode">', page)
        self.assertIn('<legend>Mode</legend>', page)
        self.assertIn('<label class="app-choice" for="mode-live"><input id="mode-live" name="mode" type="radio" value="live" checked> <span>Live timer</span></label>', page)
        self.assertIn('<input id="hours" name="hours" type="number" min="0" max="999" step="1" inputmode="numeric" value="1">', page)
        self.assertIn('step="0.1" inputmode="decimal" value="138">', page)
        self.assertIn('<label class="app-check" for="clear"><input id="clear" name="clear" type="checkbox" aria-describedby="clear-help"> '
                      '<span>Transparent background</span></label>', page)
        self.assertIn("      <!-- END generated form -->", page)

    def test_a_group_on_no_page_or_twice_on_one(self):
        self.assertIn('form.json: the group "link" is drawn on no page (<!-- BEGIN generated form: link -->)',
                      build_text.run(self.app(page="<html><body></body></html>\n"), check=True)[0])
        twice = FORM_PAGE.replace("</form>", "<!-- BEGIN generated form: link -->\n<!-- END generated form -->\n</form>")
        self.assertIn('index.html: the group "link" is drawn twice, so its ids are on the page twice',
                      build_text.run(self.app(page=twice), check=True)[0])

    def test_finds_field_problems(self):
        form = json.loads(json.dumps(FORM))
        fields = form["forms"][0]["fields"]
        fields[1]["id"] = "url"
        fields[2]["value"] = "paused"
        fields[3]["label"] = "form.minutes.label"
        problems = build_text.run(self.app(form=form), check=True)[0]
        self.assertIn('form.json: the field id "url" is used more than once (a field id is the control\'s id on the page)', problems)
        self.assertIn('form.json: mode starts on "paused", which is not one of its choices', problems)
        self.assertIn('form.json names "form.minutes.label", which is in no word list', problems)


if __name__ == "__main__":
    unittest.main(verbosity=0)
