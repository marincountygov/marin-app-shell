# Versioning and releases

Component names, required attributes, standard routes, and `vendor/marinos/`
remain the public API. Version 1.1.0 added installer-managed companion assets and
corrected shared presentation without requiring new component markup. Version
1.1.1 keeps that runtime API and presentation unchanged while making the installer
synchronize the consuming app's existing `marin.yml` `platform.shell` value with
the installed release. Version 1.2.0 adds catalog-backed Alpha/Beta/Live status
rendering and adopts the reviewed Marin UI 1.19.0 baseline. Version 1.11.0 refreshes that baseline to Marin UI 1.24.0 (1.12.1 to 1.25.0, 1.13.0 to 1.27.0, 1.14.0 to 1.28.1, and 1.17.0 to 1.29.0) and removes the shell's compatibility copies of fixes that Marin UI now contains. Version 1.5.0 adds
compatible footer-extension API for app-specific links and optional platform-link
suppression while making the four standard information destinations mandatory.

Version 2.0.0 is the first major release since 1.0: the filter column is drawn from an app's `filters.json`, so an app with a filter column removes its own markup in the same pull request that installs it.

Version 2.1.0 adds matching and counting to the filter column (`field`, `search.fields`, `filter`, `matchesRecord`, `updateCounts`) without changing anything an existing app relies on.

Version 2.2.0 adds the search-result helpers (`marinSearchWords`, `marinSearchSnippet`, `marinSearchRemember`, and a highlighter that runs when a page loads) and adopts the Marin UI 1.38.0 baseline, without changing anything an existing app relies on.

Version 2.3.0 adds the report core (`window.marinReports`) without changing anything an existing app relies on.

Version 3.19.0 adds the slide show (`[data-slides]`, `window.marinSlides`) and `audit-slides.py`, and takes Marin UI 2.8.0 (the Wrapped slide). Nothing changes for an app that does not use them.

Version 3.16.0 adds install, offline use and updates for an app that sets `pwa:` in `marin.yml`: install writes `sw.js`, `manifest.webmanifest` and icons, and `audit-pwa.py` and `browser-pwa.py` check them. Nothing changes for an app without `pwa:`.

Version 3.15.0 adds `window.marinSite(id)` and `data-marin-site` links, and lets `audit-hosts.py` accept files listed in `platform.catalog-built`. Nothing changes for an app that does not use them.

Version 3.14.0 reads every MarinOS address from the catalog: `CATALOG_URL` is the one written address, `dist/sites.json` is the built-in copy, install writes `security.json`'s MarinOS addresses from it, and `audit-hosts.py` lists hand-written ones. `marinSearchRemember` returns the address to open, which an app that calls it itself should use. Nothing else changes for an app.

Version 3.13.0 removes Chart.js support: every `[data-chart]` is drawn by `marincharts.js`, and `audit-charts.py` fails when an app carries a chart library. Each app adds `audit-charts.py` to its `scripts/check.sh`. It takes Marin UI 2.5.1.

Version 3.12.0 adds the shared charts: `marincharts.js` ships beside `marinos.js` and draws `[data-chart]` and `marinChart` as SVG, with a result sentence made from the numbers, a Data table and a readout, and takes Marin UI 2.5.0. An app changes nothing; each app moves its own Chart.js charts in its own pull request. A chart's buttons sit in its card, beside its heading.

Version 3.11.0 reads the Updates section from `updates/<repo>.json` at the data address, which marin-data saves every day, so no visitor's browser calls GitHub. Each app takes `https://api.github.com` out of `connect-src` and `data.externalDataSources` in `security.json`, runs `python3 scripts/sync-security-meta.py --write`, and mocks `**/data/updates/*.json` in browser tests in place of the GitHub API. Nothing else on the page changes.

Version 3.10.0 reads the Accessibility and Tech files from the data address, https://marincountygov.github.io/marin-data/data/, set once as `DATA_URL`. Each app lists that address in `connect-src` in `security.json`, in place of the two `marin-os/data/` files, then runs `python3 scripts/sync-security-meta.py --write`. Nothing else on the page changes. It also adds `check-advisories.py` and `sweep-apps.py --dependencies-only`, which marin-os runs every week.

Version 3.9.0 takes Marin UI 2.4.2 and moves the tab styles into Marin UI: the chosen tab is no longer bold and has an outline in high contrast mode. Marin Mentions removes its own tab styles when it installs this release; any other app changes nothing. It adds `audit-dependencies.py` and `scan-a11y.py`, which every repo runs from the shared workflows without a release.

Version 3.8.0 changes the Updates section to list merged pull requests, 10 at a time up to 100, and adds `audit-pr-text.py`. An app adds `.github/workflows/pr-text.yml` and the `## Updates` pull request template from the app template. Nothing else on the page changes.

Version 3.7.0 adds `audit-descriptions.py` and `description.js`. An app adds `project.description` to `marin.yml`, runs `audit-descriptions.py . --fix`, fixes what the audit lists and runs it with `--fail` in its `scripts/check.sh`. Nothing on the page changes until then.

Version 3.6.0 adds `<marin-results>`, the line above a list of results: "Last updated", the count (always "results") and the choices that narrow it, all from the filter column, with words for screen readers. A list's Copy starts with that line. The search page uses it too. An app with a list puts `<marin-results>` in place of its own count line, calls `setResults(count)` with the count only, deletes its `results-line.js`, its styles and its "Last updated" line, and runs `audit-results.py` in its `scripts/check.sh`. A page with `data-filter-results` and no `<marin-results>` keeps working as before.

Version 3.5.0 gives Copy and Download one standard set of formats: Markdown on every Copy with words, JSON on every Copy and Download with data, and a chart's CSV, JSON and Markdown from its Chart.js data. An app that lists its own `copy` or `download` formats drops the list, or marks a line `audit-actions: allow` when the thing has no such form.

Version 3.4.0 changes the footer: the app's links come first (About first, Data last, only the sections the app has), then one MarinOS link to the MarinOS homepage. It takes Marin UI 2.3.0. An app changes nothing; MarinOS lists its own links in the new order.

Version 3.3.0 returns focus to the card that was opened when a reader comes back to any list of cards, and takes Marin UI 2.2.0: a card may have a logo. An app changes nothing.

Version 3.2.0 adds `refresh()` to what `marinRecordPage` returns, and takes Marin UI 2.1.3: long words, tabs and buttons wrap on a narrow screen with large text. An app changes nothing.

Version 3.1.2 takes Marin UI 2.1.2: the header fits a narrow screen with large text. An app changes nothing.

Version 3.1.1 takes Marin UI 2.1.1 and gives every tab one H1 when a thing's page is open in another. An app changes nothing.

Version 3.1.0 takes Marin UI 2.1.0: links are 7:1 or more, card names and checkboxes are 44 by 44 pixel targets, and a card's messages are on the card. An app's test that reads a card's message from the list's status line reads it from the card; an app has nothing else to change.

Version 3.0.0 takes Marin UI 2.0.0: `marinCard` draws every card, `marinRecordPage` draws the page a card opens and the comparison, and the `.mm-card`, `.directory-card` and `.app-card--secondary` styles are gone. An app moves its cards to `marinCard` in the pull request that installs it, and runs `build-home.py` again if it has a `home.json`. An app stays on its pinned version until then.

Version 2.26.1 lists an app's own results first in a home page search. An app changes nothing.

Version 2.26.0 takes Marin UI 1.59.0 and adds `<marin-search>`, one search for every app, with `audit-search.py` and `search-sources.schema.json`. The `.home-search` styles are gone. An app with a search moves to `<marin-search>` in the pull request that installs this release ("Search" in `docs/components.md`); other apps change nothing.

Version 2.25.0 makes `audit-actions.py` list anything in a `.action-toolbar` that is not a button, and removes the unused `.action-search` styles. An app with a dropdown, checkbox, field or text in a toolbar moves it to its own line below. The filter column no longer adds a Reset filters button when nothing matches; an app test that looks for it is changed.

Version 2.24.1 makes the "On this page" links in the steps layout go to their part, without changing anything an existing app relies on.

Version 2.24.0 takes Marin UI 1.57.0. On a results page (a `.search-layout` with a count line) the page group belongs in the results toolbar with Sort, and a home page with a search box has no page group. The shell places a missing group that way, and adds none to a search home page. `audit-actions.py` lists the old layout, so an app moves its group into the toolbar (as `context="page"`, in place of any `context="results"` group) or removes it from its search home page in the same pull request that installs this release.

Version 2.23.0 takes Marin UI 1.56.0 and removes the older action pieces that 2.21.0 kept for one release: `data-action="share"`, `[data-copy-value]`, `.copy-button`, `.doc-actions` with `data-formats-for`, and `marinFormatMenus`. A button that still carries one does nothing. An app runs `python3 vendor/marinos/audit-actions.py . --fail`, which lists each, and moves it to `<marin-actions>`; a Copy of a value the app made uses an app format (`formats: { links: { label: "text", as: "text", make } }` with `copy="links"`). The Updates feed's cards get a card group (Copy and Share) in place of their Copy button, so a test that looked for `#updates [data-copy-value]` looks for `#updates marin-actions` instead.

Version 2.22.3 lists more hand-built Copy and Download buttons in `audit-actions.py`.

Version 2.22.2 keeps a card group's messages inside a dialog, in the dialog.

Version 2.22.1 keeps a `<marin-actions>` link that cannot be resolved as written instead of failing to draw.

Version 2.22.0 takes Marin UI 1.55.0 and adds `<marin-sort>`, `marinSort` and `marinSortTable`, which draw every list's Sort buttons and sort table headers, without changing anything an existing app relies on. Every action button is now an icon only: the page and list groups lose the word beside each icon, and `.action-button__label` is gone. A table header marked `aria-sort="ascending"` now sorts the other way on its first press, and the only sortable table on a page with no `<marin-sort>` keeps its column in the address. An app moves its hand-written Sort group to `<marin-sort>` and its own header code to the shell's; `audit-actions.py` lists both.

Version 2.21.2 lets an app describe its own action formats (`{ label, as, fileName, make }`) without changing anything an existing app relies on.

Version 2.21.1 takes Marin UI 1.54.1: every tinted state (focused and hovered menu items, pressed buttons and chips, the current tab, topic and step, the status badges) meets 7:1, and every `.menu` closes when focus leaves it. An app that mixed its own accent tint uses `var(--app-tint)` or `var(--app-tint-soft)` instead.

Version 2.21.0 takes Marin UI 1.54.0 and adds `<marin-actions>` and `marinActions`, which draw every Copy, Download, Share, Bookmark, Print, RSS and Expand button. Every page now has an action group below its H1: the shell adds one with Share, Bookmark and Print to a page that has none (and none of the older hand-built ones). Every `.action-group` now shows separate 44-pixel buttons 8 pixels apart instead of one joined bar, and `.action-button` is 44 pixels tall (it was 36). The older pieces (`data-action="share"`, `[data-copy-value]`, `.doc-actions` with `data-formats-for`, `marinFormatMenus`) keep working until the next minor release. An app adds `python3 vendor/marinos/audit-actions.py . --fail` to `scripts/check.sh` and moves what it lists to `<marin-actions>`; an app that draws its page group with script marks `<main data-page-actions="script">`.

Version 2.20.0 takes Marin UI 1.53.0: every link says what it does with an icon and words (phone, email, file type and size, another site). Links to other sites now open in the same tab; only feeds and maps keep a new tab. An app adds `python3 vendor/marinos/audit-links.py . --fail` to `scripts/check.sh` and fixes what it lists: its own "opens in a new tab" words, `target="_blank"` on outside links, hand-drawn icons in phone, email and file links, and `tel:` links in HTML that are not `+1` and ten digits. Review each app's pages once: an icon now sits beside its phone, email, file and outside links. A browser test that finds an outside link by its exact text (the Updates feed's commit title, "Shell integration smoke test") no longer matches, because the link now ends in "(external site)": find it by role and full name, `get_by_role("link", name="Shell integration smoke test (external site)")`. App code that compares a link's text (to keep cards already on the page, for example) leaves out what the shell adds: `.link-context-type` and `.visually-hidden[data-link-context-part]`.

Version 2.19.0 takes Marin UI 1.52.0: a steps nav with `data-steps-complete="app"` lets the app mark each step completed (`marinSteps(nav).setComplete(id)`), and a step with `data-step-needs` shows its `.step-empty` message until those steps are completed. `marinSteps(nav)` called on a started nav now returns its object instead of nothing. `audit-steps.py` checks the new markup. Nothing changes for a nav without the attribute (Marin Spec).

Version 2.18.0 makes `audit-header.py` list a home page whose `<title>` does not end in " | Marin County". An app whose home page title says something else changes it before it installs this release.

Version 2.17.0 adds `build-home.py` and `home.schema.json` (Marin UI 1.51.0). Nothing changes for an app with no `home.json`. An app whose home page is a grid of cards moves them to `home.json`, puts the generated-home lines in its `.directory-grid`, and adds `python3 vendor/marinos/build-home.py . --check` to `scripts/check.sh`.

Version 2.12.0 makes `main#main` at least a screen tall and adds `data-loading` for a block that data fills. It is compatible in markup; on a short page the footer moves below the first screen, so each app needs a visual review.

Version 2.11.0 adopts the Marin UI 1.45.0 baseline, holds the page back until the header is drawn, hides the status line the shell adds, and adds `audit-a11y.py`. An app whose people read messages in that line adds the element to its own HTML.

Version 2.10.0 adopts the Marin UI 1.44.0 baseline: the shared home page layout (`.home-search`, `.directory-grid`, `.directory-card`). An app that keeps its own copy of those rules keeps working, but should delete it.

Version 2.9.0 adds the optional `title-heading="false"` attribute on `<marin-app-header>`, which draws the app name as plain text so a page with its own title has one h1. Nothing changes without it.

Version 2.8.0 adopts the Marin UI 1.43.0 baseline: `.app-card` takes its background, edge color and shadow from three custom properties with the usual look as the default. It changes nothing for an app that does not set them.

Version 2.7.0 adds the shared card list and record card (`.search-results-list`, `.mm-card` and its parts) at the sizes the standard states, adopts the Marin UI 1.42.0 baseline, and adds `audit-cards.py`. An app that still carries its own copy of these rules keeps working, but its cards may differ slightly from the shared ones, so each app should delete its copy and review its cards.

Version 2.6.0 takes About and Updates out of the default header (`standard-links` now defaults to none), draws no Menu button when the header has no links, opens the MarinOS menu as a wide panel on large screens, leaves unlisted apps out of that menu, and adds `audit-h1.py`. It is compatible in markup, but every app's header looks different, so each needs a visual review.

Version 2.5.0 adds the steps layout (`nav[data-steps]`, `window.marinSteps`) and adopts the Marin UI 1.40.0 baseline without changing anything an existing app relies on.

Version 2.4.0 adopts the Marin UI 1.39.0 baseline (a checked checkbox shows in Windows forced colors) without changing anything an existing app relies on.

Patch releases fix compatible defects. Minor releases add compatible capabilities
or intentionally change presentation and therefore still require visual review.
Major releases change required component markup, routes, or deployment paths.

## Release procedure

1. Review source changes and any explicit `sync-ui.sh` input refresh.
2. Update `SHELL_VERSION`; review `MARIN_UI_VERSION`, `marin.yml`, docs and demo when changing the UI baseline.
3. Keep the UI input lock and icon/font hashes consistent; do not edit vendor input files independently.
4. Update the changelog and root demo release display, then run `bash scripts/build.sh` and `bash scripts/check.sh`.
5. Run `bash scripts/check.sh --browser --font-source ../marin-ui` and the separate HTTP check in an environment that permits it when runtime/browser behavior changes.
6. Review the root demo and a consuming app in light/dark and narrow/desktop layouts when presentation changes. Compare actual loaded fonts, not just token definitions.
7. Review the demo header/favicon/catalog icon parity and any separate real catalog update when brand/icon inputs change.
8. Commit source and generated distribution together; tag `vX.Y.Z` after review.
9. Open one shell update PR per consumer. A source handoff requires a matching local UI checkout or verified font cache; apps are standalone after install. After they merge, run `bash scripts/check.sh --apps`: it fails for each app checked out next to this repo that is on an older shell, and prints the install command for it. Apps do not run this themselves, so a new release never fails an app's own check.

## Consumer changes

For a compatible 1.2.0 install, expected managed changes are:

```text
vendor/marinos/**
vendor/fonts/Jost-wght.ttf
vendor/fonts/open-sans/OpenSans-VariableFont_wdth,wght.woff2
vendor/fonts/open-sans/OFL.txt
vendor/icons/lucide/{layout-grid,chevron-down,copy,check,panel-left-open,panel-right-open}.svg
vendor/icons/lucide/LICENSE
marin.yml -> platform.shell only
```

The installer updates the existing `platform.shell` scalar to the release being
installed and validates that it matches `vendor/marinos/manifest.json`. Supported
unrelated manifest content, comments, quoting, line endings, and permissions are
preserved. Missing or duplicate `platform.shell` keys and unsupported YAML
structures are rejected rather than rewritten.

The installer does not stage, commit, or push application changes; delete unrelated
fonts/icons; or rewrite app code, CSS, or other manifest fields. It does write the
MarinOS addresses in `security.json` from the catalog (`docs/integration.md`, "MarinOS
addresses"), then runs the app's `scripts/sync-security-meta.py --write`.
Font and icon companions are part of the release contract, so copying only `dist/`
is not a sufficient installation procedure.
