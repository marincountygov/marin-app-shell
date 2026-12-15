#!/usr/bin/env python3
"""Unit test of scripts/audit-actions.py: what it lists and what it lets through."""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("audit_actions", Path(__file__).resolve().parents[1] / "scripts/audit-actions.py")
audit_actions = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_actions)

PAGE = '<html><head><script src="vendor/marinos/marinos.js" defer></script></head><body><main id="main">{}</main></body></html>'


class AuditActionsTests(unittest.TestCase):
    def audit(self, html: str = "", js: str = "", css: str = "") -> list:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "index.html").write_text(html)
            (root / "app.js").write_text(js)
            (root / "app.css").write_text(css)
            return [problem for _, _, problem in audit_actions.audit(root)]

    def test_a_page_with_its_group_passes(self):
        self.assertEqual(self.audit(PAGE.format('<h1>Roads</h1><marin-actions context="page" for="main"></marin-actions>')), [])
        self.assertEqual(self.audit(PAGE.format('<h1>Roads</h1><marin-actions></marin-actions>')), [])

    def test_a_page_without_a_group_is_listed(self):
        found = self.audit(PAGE.format("<h1>Roads</h1>"))
        self.assertEqual(len(found), 1)
        self.assertIn("no page actions", found[0])

    def test_a_page_that_draws_its_group_in_script_passes(self):
        html = '<script src="vendor/marinos/marinos.js"></script><main id="main" data-page-actions="script"><h1>Roads</h1></main>'
        self.assertEqual(self.audit(html), [])

    def test_hand_built_pieces_are_listed(self):
        html = PAGE.format('<marin-actions></marin-actions>'
                           '<button class="action-button" data-action="share">Link</button>'
                           '<button class="copy-button" data-copy-value="1">Copy</button>'
                           '<div class="doc-actions" data-formats-for="main"></div>'
                           '<button class="action-button" data-fullscreen-target="#t">Full</button>'
                           '<div class="action-group action-group--spaced"></div>')
        found = self.audit(html)
        for words in ("Copy link", ".copy-button", "Copy or Download menu", "Fullscreen", "action-group--spaced"):
            self.assertTrue(any(words in problem for problem in found), f"{words} not listed: {found}")

    def test_a_copy_value_and_the_old_group_are_listed(self):
        html = PAGE.format('<marin-actions></marin-actions>'
                           '<button class="action-button" data-copy-value="" data-copy-announce="Link copied">Link</button>'
                           '<div class="doc-actions"></div><p class="doc-action-status"></p><script src="doc-actions.js"></script>')
        found = self.audit(html, js='refs.copy.dataset.copyValue = url;\n')
        self.assertEqual(sum("[data-copy-value]" in problem for problem in found), 2, found)
        self.assertEqual(sum(".doc-actions" in problem for problem in found), 1, found)

    def test_script_that_prints_shares_or_expands_is_listed(self):
        js = "window.print();\nnavigator.share({ url });\nel.requestFullscreen();\nstatus.textContent = 'Link copied.';\n"
        found = self.audit(js=js)
        self.assertEqual(len(found), 4, found)

    def test_bookmark_tricks_and_grey_rss_are_listed(self):
        js = "window.external.AddFavorite(url, title);\nlocalStorage.setItem('bookmarks', x);\nrssLink.setAttribute('aria-disabled', 'true');\n"
        self.assertEqual(len(self.audit(js=js)), 3)
        self.assertEqual(len(self.audit(PAGE.format('<marin-actions></marin-actions><a id="rss-feed" aria-disabled="true">RSS</a>'))), 1)

    def test_print_as_a_menu_item_is_listed(self):
        found = self.audit(PAGE.format('<marin-actions></marin-actions><button data-button-kind="menu-item">Print or save as PDF</button>'))
        self.assertTrue(any("Print" in problem for problem in found))

    def test_css_that_resizes_action_buttons_is_listed(self):
        self.assertEqual(len(self.audit(css=".tools .action-button { min-height: 2rem; }")), 1)
        self.assertEqual(self.audit(css=".tools .action-button { color: red; }"), [])

    def test_unknown_context_and_action_are_listed(self):
        found = self.audit(PAGE.format('<marin-actions context="page"></marin-actions><marin-actions context="box" actions="copy fax"></marin-actions>'))
        self.assertEqual(found, ['<marin-actions> has an unknown context "box"', '<marin-actions> has an unknown action "fax"'])

    def test_a_value_a_generator_fills_in_is_not_listed(self):
        js = "const group = (page) => `<marin-actions context=\"${page ? 'page' : 'table'}\" actions=\"${list}\"></marin-actions>`;\n"
        self.assertEqual(self.audit(js=js), [])

    def test_a_list_that_leaves_out_standard_formats_is_listed(self):
        found = self.audit(PAGE.format('<marin-actions></marin-actions><marin-actions context="chart" expand="main" copy="image text" download="png"></marin-actions>'))
        self.assertEqual(len(found), 2)
        self.assertIn("copy leaves out markdown, json", found[0])
        self.assertIn("download leaves out csv, json", found[1])
        js = "marinActions(h('div', {}), {\n  context: 'section', actions: ['copy'], copy: ['text'],\n  formats: { text },\n});\n"
        self.assertIn("copy leaves out html, markdown", self.audit(js=js)[0])

    def test_a_list_with_the_standard_formats_or_its_own_passes(self):
        html = PAGE.format('<marin-actions copy="text html markdown citation" download="csv json"></marin-actions>'
                           '<marin-actions context="section" actions="copy" copy="prompt"></marin-actions>'
                           '<marin-actions context="section" actions="share" copy="text"></marin-actions>'
                           '\n<marin-actions context="section" copy="text"></marin-actions> <!-- audit-actions: allow -->\n')
        self.assertEqual(self.audit(html), [])
        self.assertEqual(self.audit(js="marinActions(card, { context: 'section', copy: ['text'] }); // audit-actions: allow\n"), [])

    def test_a_chart_without_the_full_set_of_buttons_is_listed(self):
        found = self.audit(PAGE.format('<h1>Roads</h1><marin-actions context="page"></marin-actions>'
                                       '<div id="c"><marin-actions context="chart" for="#c" actions="copy download" expand="#c"></marin-actions></div>'
                                       '<div id="d"><marin-actions context="chart" for="#d"></marin-actions></div>'),
                           "window.marinActions(card, { context: 'chart', for: card, actions: ['copy', 'download'] });\n")
        chart = [p for p in found if "chart's buttons" in p]
        self.assertEqual(len(chart), 3, found)
        self.assertTrue(all("expand" in p for p in chart), chart)

    def test_a_chart_with_the_full_set_of_buttons_passes(self):
        found = self.audit(PAGE.format('<h1>Roads</h1><marin-actions context="page"></marin-actions>'
                                       '<div id="c"><marin-actions context="chart" for="#c" expand="#c"></marin-actions></div>'),
                           "window.marinActions(card, { context: 'chart', for: card, expand: card });\n")
        self.assertEqual(found, [])

    def test_hand_built_sort_is_listed(self):
        html = PAGE.format('<marin-actions></marin-actions><div class="action-group" role="group" aria-label="Sort by date">'
                           '<button class="action-button" aria-pressed="true"><svg><path d="m3 16 4 4 4-4"/></svg></button></div>')
        found = self.audit(html)
        self.assertTrue(any("Sort group written by hand" in problem for problem in found), found)
        self.assertTrue(any("inline sort icon" in problem for problem in found), found)
        js = "th.setAttribute('aria-sort', 'ascending');\nel.setAttribute('aria-label', 'Sort');\n"
        self.assertEqual(len(self.audit(js=js)), 2)

    def test_a_hand_built_copy_or_download_menu_is_listed_once(self):
        toggle = '<button type="button" class="action-button menu-toggle" data-icon="{}" aria-controls="p" aria-label="{}, choose a format"></button>'
        found = self.audit(PAGE.format('<marin-actions></marin-actions>' + toggle.format("copy", "Copy") + "\n" + toggle.format("download", "Download")))
        self.assertEqual(found, ["a hand-built Copy or Download menu (use <marin-actions>)"] * 2)

    def test_a_hand_built_copy_button_and_its_messages_are_listed(self):
        html = PAGE.format('<marin-actions></marin-actions><button type="button" class="action-button" data-icon="copy" data-copy-prompt="p">Copy prompt</button>')
        js = "status.textContent = ok ? 'Copied. Paste it into your AI tool.' : 'Copy did not work. Select it by hand.';\n"
        found = self.audit(html, js=js)
        self.assertIn("a hand-built Copy button (use <marin-actions>)", found)
        self.assertEqual(sum("a message the shell writes" in problem for problem in found), 2)

    def test_a_tool_download_button_is_not_listed(self):
        html = PAGE.format('<marin-actions></marin-actions><button id="download-png" type="button" class="primary" data-icon="download">Download PNG</button>')
        self.assertEqual(self.audit(html), [])

    def test_an_id_that_ends_in_copy_button_is_not_listed(self):
        html = PAGE.format('<marin-actions></marin-actions><button id="csv-recovery-copy-button" class="action-button">Create independent copy</button>')
        self.assertEqual(self.audit(html, js='get("csv-recovery-copy-button");\n'), [])

    def test_the_shell_sort_passes(self):
        html = PAGE.format('<marin-actions></marin-actions><marin-sort for="#list" choices="az za" label="Sort by name"></marin-sort>'
                           '<table><thead><tr><th aria-sort="none"><button class="sort-button" data-sort-key="name">Name</button></th></tr></thead></table>')
        self.assertEqual(self.audit(html), [])

    RESULTS = ('<div class="search-layout"><div class="search-results"><div class="mm-results-summary">'
               '<p data-filter-results></p></div>{}<ul class="search-results-list"></ul></div></div>')

    def test_a_results_page_with_one_toolbar_passes(self):
        bar = '<div class="action-toolbar"><marin-sort></marin-sort><div><input type="file"></div><marin-actions context="page"></marin-actions></div>'
        self.assertEqual(self.audit(PAGE.format(self.RESULTS.format(bar))), [])

    def test_anything_but_buttons_in_a_toolbar_is_listed(self):
        bar = ('<div class="action-toolbar"><marin-sort></marin-sort><span><select><option>News</option></select></span><label><input type="checkbox"> All</label>'
               '<input type="search"><p>Words</p><button class="action-button"></button><marin-actions context="page"></marin-actions></div><select></select>')
        found = self.audit(PAGE.format(self.RESULTS.format(bar)))
        self.assertEqual([problem.split(" among")[0] for problem in found], ["a dropdown", "a checkbox", "a field", "text"])

    def test_the_old_results_layout_is_listed(self):
        html = PAGE.format('<marin-actions context="page"></marin-actions>' + self.RESULTS.format(
            '<div class="action-toolbar"><marin-sort></marin-sort><marin-actions context="results"></marin-actions></div>'))
        found = self.audit(html)
        self.assertEqual(len(found), 2, found)
        self.assertIn("on their own line", found[0])
        self.assertIn("a second group", found[1])

    def test_sort_apart_from_the_buttons_is_listed(self):
        bars = ('<div class="action-toolbar"><marin-sort></marin-sort></div>'
                '<div class="action-toolbar"><marin-actions></marin-actions></div><select id="job-sort"></select>')
        found = self.audit(PAGE.format(self.RESULTS.format(bars)))
        self.assertEqual(len(found), 2, found)
        self.assertIn("not in the same toolbar", found[0])
        self.assertIn("Sort dropdown", found[1])

    def test_a_side_column_without_a_count_is_not_a_results_page(self):
        html = PAGE.format('<marin-actions></marin-actions><div class="search-layout"><div class="search-results"></div></div>')
        self.assertEqual(self.audit(html), [])

    def test_a_search_home_page_has_no_page_group(self):
        search = "<marin-search></marin-search>"
        self.assertEqual(self.audit(PAGE.format(search)), [])
        found = self.audit(PAGE.format('<marin-actions></marin-actions>' + search))
        self.assertEqual(len(found), 1, found)
        self.assertIn("search box", found[0])
        page = '<marin-search mode="page"></marin-search>'  # the shell draws a results page's group
        self.assertEqual(self.audit(PAGE.format(page)), [])
        self.assertEqual(len(self.audit(PAGE.format('<marin-actions></marin-actions>' + page))), 1)
        self.assertEqual(self.audit(PAGE.format('<marin-actions></marin-actions><marin-search mode="set"></marin-search>')), [])

    def test_comments_and_allowed_lines_are_skipped(self):
        js = "// window.print();\n/* navigator.share() */\nwindow.print(); // audit-actions: allow\n"
        self.assertEqual(self.audit(js=js), [])


if __name__ == "__main__":
    unittest.main()
