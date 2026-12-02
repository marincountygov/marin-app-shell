# Marin App Shell

Marin App Shell is the pinned, locally installed runtime for independent MarinOS
apps. It owns the banner, header, standard information sections, footer, navigation,
shared styling, and shared behavior. Apps own their workflows, content, security
configuration, and app-specific CSS/JavaScript.

## Version 2.12.0

Version 2.12.0 stops content that loads later from pushing the page. The main area is at least a screen tall, so the footer starts below the first screen, on short pages too. A block that data fills, with more after it inside `main`, carries `data-loading` until it is filled. Nothing else changes for an app.

## Version 2.11.0

Version 2.11.0 stops pages jumping as they load and adds an accessibility check. What follows the header is held back until the header exists, a hidden home page search keeps its place, and the status line the shell adds is no longer seen. An app that shows people messages in `#app-status-message` writes that element in its own HTML. `audit-a11y.py` lists skipped heading levels, fields with no name, pages with no `main` and `@import` style sheets. The pinned Marin UI baseline moves from 1.44.0 to 1.45.0: a card title can be an `h2` and look like an `h3`, and Open Sans is 160 KB instead of 280 KB.

## Version 2.10.0

Version 2.10.0 brings the home page layout into the shell: the search box (`.home-search`), the card grid (`.directory-grid`, the same grid as `.docs-grid`) and the directory card, with `main.container.app-main` as the home page. MarinOS, Marin Docs and Marin Pulse each carried their own copy and the copies had drifted, so the search box and the cards sat 8px apart from one app's home page to the next. An app that carried its own copy should delete it. The pinned Marin UI baseline moves from 1.43.0 to 1.44.0. It is compatible with 2.9.0. See "Home page" in Marin UI's `docs/components.md`.

## Version 2.9.0

Version 2.9.0 adds `title-heading="false"` to `<marin-app-header>`. A page below the home page that has its own title (a guide, a regulation, a procedure) uses it so the page's title is the one h1 and the app name is plain text that still links home. It looks the same. Without the attribute nothing changes. It is compatible with 2.8.0. See "Heading sizes" in Marin UI's `docs/components.md`.

## Version 2.8.0

Version 2.8.0 lets a card change its colors through three custom properties, `--app-card-bg`, `--app-card-border` and `--app-card-shadow`, which default to the usual card look. A card with a state, such as Meeting Meter's summary, sets them on itself instead of redrawing its surface, so every card in every app is the shared `.app-card`. The pinned Marin UI baseline moves from 1.42.0 to 1.43.0. Nothing changes where the properties are not set, and it is compatible with 2.7.0. See "Cards" in Marin UI's `docs/components.md`.

## Version 2.7.0

Version 2.7.0 brings the card into the shell. The list of cards (`.search-results-list`) and the record card (`.mm-card` and its parts) now come from the shared styles, at the sizes the standard states: the name 1.25rem and bold, the text 1rem, the small lines 0.875rem. Seven apps each carried their own copy of these rules, and the copies had drifted, so a card looked a little different from app to app. It also ships `audit-cards.py`, which lists an app's copies of the shared card rules and any card whose border, radius, background or shadow an app redraws. The pinned Marin UI baseline moves from 1.41.0 to 1.42.0. **Small differences in every app's cards:** the small lines are a little smaller and the title margin is the same everywhere; review each app's cards after installing, and delete the app's own copy of the card rules. It is compatible with 2.6.0. See "Cards" in Marin UI's `docs/components.md`.

## Version 2.6.0

Version 2.6.0 takes About and Updates out of the header of every app. The header holds only an app's own tabs, and the footer, which already lists About, Security, Accessibility, Tech and Updates, is where people find the standard pages. An app with no tabs of its own has no Menu button. The MarinOS menu opens as a wide, horizontal panel on large screens, and an app marked `"unlisted": true` in the MarinOS catalog is left out of it. It also ships `audit-h1.py`, which lists CSS that sets an h1 size, and moves the pinned Marin UI baseline from 1.40.0 to 1.41.0: two h1 sizes, more room below the page, and the wide menu. **A presentation change for every app: review each app's header after installing.** An app that names `standard-links` keeps what it names. See "Standard app nav" in Marin UI's `docs/components.md`.

## Version 2.5.0

Version 2.5.0 adds the steps layout: a workflow of steps listed in the collapsible left column, one step shown at a time. Every step ends with Previous and Next buttons the shell makes. Each step says "Completed", "Current" or "Up next" in words, the page shows "Step 2 of 6" with a progress bar and an "On this page" list for the current step, and any step can be opened at any time. An app marks up `nav[data-steps]` and the shell does the rest, so the app needs no step code of its own. It also ships `audit-steps.py`, which lists steps an app wrote by hand instead of using the layout, and moves the pinned Marin UI baseline from 1.39.0 to 1.40.0. It is compatible with 2.4.0. See "Steps layout" in `docs/components.md`.

## Version 2.4.0

Version 2.4.0 refreshes the pinned Marin UI baseline from 1.38.0 to 1.39.0. In Windows forced colors (high contrast), a checked checkbox or radio, including every one in a filter column, is now drawn by the browser so a person can see that it is checked. Nothing else changes, and it is compatible with 2.3.0.

## Version 2.3.0

Version 2.3.0 adds the report core, `window.marinReports`. A report is plain data, and the core makes the preview HTML, text, Markdown, a standalone page, CSV rows and the report file from it, and reads a report file back. It has no DOM access. A table cell can carry a margin of error and a one-sided bound, so a CSV keeps both. It is compatible with 2.2.0. See `docs/reports.md`.

## Version 2.2.0

Version 2.2.0 adds search results that show where the words are: `marinSearchWords`, `marinSearchSnippet`, `marinSearchRemember` and a highlighter that runs by itself on the page a result opens. An app's search shows a line of the text under each result with the matched words marked, and the same words are marked on the page that opens, with nothing added to the address. The look (`mark.search-hit`, `.search-snippet`) comes with the Marin UI 1.38.0 baseline. It is compatible with 2.1.0: nothing an existing app relies on changes. See "Search results that show where the words are" in `docs/components.md`.

## Version 2.1.0

Version 2.1.0 lets a filter column do the matching and counting: name the record field for each group (`field`) and the search (`search.fields`) in `filters.json`, then use `column.filter(records)`, `column.matchesRecord(record)` and `column.updateCounts(records)` instead of writing the same code in the app. It is compatible with 2.0.0: an app that keeps its own matching works unchanged. The pinned Marin UI baseline moves from 1.36.0 to 1.37.0.

## Version 2.0.0

Version 2.0.0 draws every filter column from the app's own `filters.json`, so the words, order, spacing, scrolling and accessibility are the same in every app. **Breaking for every app that has a filter column.** An app now lists its filters in a `filters.json` and the shell draws the column; hand-written filter markup and the app's own code that builds it are removed in the same pull request that installs this release. Installing 2.0.0 without that change, or the change without 2.0.0, is not supported, and the app's check fails: `python3 vendor/marinos/audit-filter-column.py . --fail`. See "Filter column" in `docs/components.md` and "Moving to 2.0.0" in `docs/migration.md`. The pinned Marin UI baseline moves from 1.35.1 to 1.36.0.

## Version 1.25.1

Version 1.25.1 refreshes the pinned Marin UI baseline from 1.35.0 to 1.35.1. In the scrolling filter column, the Filter title and Reset button sit on the page background and no longer let a checkbox show above them. Component names, markup and paths are unchanged.

## Version 1.25.0

Version 1.25.0 refreshes the pinned Marin UI baseline from 1.34.0 to 1.35.0. On a wide screen the filter column now scrolls on its own, as tall as the window at most, with the Filter title and Reset button kept at the top, so a long list of filters no longer needs the whole page to scroll. Checkbox rows and group names in the filter column have more room around them. The filter button is named "Filter" (or "Filter, 3 active") instead of "Filters", the same word as the panel title; a button can still set its own name with `data-filter-label`. Component names, markup and paths are unchanged.

## Version 1.24.0

Version 1.24.0 adds the record list, key numbers and charts: elements with `data-record-list`, `data-key-numbers` and `data-chart` load a JSON file the first time they become visible and draw it as the source app's result, stat and chart cards, so one app's records can appear on another app's page without a copy of that app's code. See "Record list" in `docs/components.md`. Existing apps keep working. Version 1.23.0 is described below.

## Version 1.23.0

Version 1.23.0 refreshes the pinned Marin UI baseline from 1.31.0 to 1.33.0, so a solid button (the main action of a screen, `.primary`) is Marin Blue with white text, and the light accent with dark text in dark mode, instead of Pico's stock blue. It also sizes the icon the shell draws on a solid button (`data-icon` and `data-icon-end`, such as the arrow on a step flow's Next button) at 1rem beside the words, and makes the Feedback component a named landmark (`role="complementary"`) so it is not outside every landmark. Version 1.22.1 is described below.

## Version 1.22.1

Version 1.22.1 keeps a `<br>` as a line break in the Markdown and text that `marinContentFormats` makes from a paragraph. Version 1.22.0 is described below.

## Version 1.22.0

Version 1.22.0 makes every Copy and Download offer the same three formats in the same order: Text, HTML and Markdown. `marinContentFormats(root)` reads a page (headings, paragraphs, lists, tables, links) and returns `{ text, html, markdown }` with no classes, styles or scripts. `marinFormatMenus(container, provider, { fileName })` wires the buttons inside a container (`data-copy-format` and `data-download-format`, each `text`, `html` or `markdown`) to those strings and to the shell's copy and download helpers. A page can wire itself with no script: put `data-formats-for="<selector>"` and `data-file-name` on the container of the buttons. Existing apps keep working. Version 1.21.1 is described below.

## Version 1.21.1

Version 1.21.1 changes only the shared-helpers audit: it no longer lists third-party libraries (a `libs/` or `lib/` folder, or a `.min.js` file), because that code is not the app's own. Version 1.21.0 is described below.

## Version 1.21.0

Version 1.21.0 adds shared helpers for the things many apps do the same way: `marinCopyRich(text, html)` and `marinCopyText(text)` for the clipboard, `marinDownload({content, name})` for saving a file, `marinReadText(file)` and `marinDecodeText(bytes)` for reading a file, `marinCleanText(value)` for plain characters, and `marinUpload({...})` for a Browse files button with drop anywhere on the page. Rich copy now puts only the HTML you give it on the clipboard, so a CMS no longer turns a heading into bold text; the shell's own copy buttons use the same route. A CSV download starts with a byte-order mark so Excel reads accents and apostrophes. Files that are not UTF-8 are read as Windows-1252. `vendor/marinos/audit-shared-helpers.py` lists the places an app still does its own copy, download, file reading or upload; it only reports. Existing apps keep working. Version 1.20.0 is described below.

## Version 1.20.0

Version 1.20.0 refreshes the pinned Marin UI baseline from 1.30.0 to 1.31.0. The "On this page" list is now a bordered box with a ruled heading and a stacked list of links, the same as the Marin Learn notes reader, and the page content is a plain bordered box with no shadow. An app that added its own rules for `.toc` or for the shadow on `.content` can delete them. A lone action button (not inside an action group), such as Browse files or Copy HTML, now has a visible border; buttons in a group are unchanged. Version 1.19.0 is described below.

## Version 1.19.0

Version 1.19.0 refreshes the pinned Marin UI baseline from 1.29.2 to 1.30.0. The filter column's search field, filter groups, row spacing and checkbox size now come from the shell, so an app can delete its own copies of `.search-input-field`, `.search-facet-group`, `.search-facet-list`, `.search-facet-count` and `.mm-facet-group`. The search box in the panel is a rounded rectangle like the selects, not a pill. Pages that do not use these classes look and behave as before. Version 1.18.0 is described below.

## Version 1.18.0

Version 1.18.0 refreshes the pinned Marin UI baseline from 1.29.1 to 1.29.2, fixes the contrast of pressed and hovered quiet buttons, and ships the button audit with the release as `vendor/marinos/audit-buttons.py`. Pressed buttons and chips, and hovered grouped buttons, are slightly darker in light mode. Version 1.17.3 is described below.

## Version 1.17.3

Version 1.17.3 keeps a visually hidden form control at 1 px, so a hidden file input no longer makes the page scroll sideways. Nothing else changes. Version 1.17.2 is described below.

## Version 1.17.2

Version 1.17.2 refreshes the pinned Marin UI baseline from 1.29.0 to 1.29.1 and makes the narrow-screen Menu button quiet (a border, no fill) instead of solid. Nothing else changes. Version 1.17.1 is described below.

## Version 1.17.1

Version 1.17.1 adds `.chip-group` for a row of filter chips, so chips in a `role="group"` keep their own size. Nothing else changes. Version 1.17.0 is described below.

## Version 1.17.0

Version 1.17.0 gives every button kind a home in the shell. Buttons can draw their own icon with `data-icon` (35 more Lucide icons are bundled, from Marin UI 1.29.0). New classes cover tabs (`.tab-list`, `.tab-button`), filter chips (`.chip-button`), sortable headers (`.sort-button`), dialog buttons (`.dialog-actions`) and deleting actions (`.is-danger`). `scripts/audit-buttons.py` lists the buttons in an app that do not follow the standard. Pages that use none of these look and behave as before. See `docs/components.md`.

## Version 1.16.0

Version 1.16.0 adds `.action-group--spaced`: a group of action buttons that are separate, bordered, 44 px targets with a gap between them, for pairs such as Previous and Next that people press often or on touch. A joined group puts small targets edge to edge, which is hard for people with limited fine motor control or wide fingers. Nothing changes for pages that do not use it. See `docs/components.md`.

## Version 1.15.0

Version 1.15.0 adds action buttons and tidies the filter panel. A button that does something other than submit a form (Copy, Link, CSV, RSS, Reset, PNG) now has one quiet look, `.action-button`: an icon with no visible text (named by `aria-label` and `title`), no fill, a border on hover, the same as the Copy button on a listing. A row of them is a `.action-toolbar` of `.action-group` clusters, with an optional `.action-search` text filter at the end of the row. On narrow screens the filter button sits beside the first element of the results instead of on a row of its own. A `.search-panel-header` puts the panel's visible name and its Reset button on one line. Pages that do not use these classes look and behave as before. See `docs/components.md`.

## Version 1.14.0

Version 1.14.0 refreshes the pinned Marin UI baseline from 1.27.0 to 1.28.1 and adds the collapsible filter panel: a `button[data-filter-toggle]` at the top of a filter column hides and shows the panel it controls, with the Lucide `panel-right-open` and `panel-left-open` icons, no per-page JavaScript, a remembered wide-screen choice, a "Filters, N active" name and a `marin-filters-change` event. The two icons join the shell's managed Lucide icons (now six). Pages that do not use the button look and behave as before. See `docs/components.md`.

## Version 1.13.0

Version 1.13.0 refreshes the pinned Marin UI baseline from 1.25.0 to 1.27.0 and adds the matching "On this page" behavior. Every table of contents on a page now marks the section being read, the last section is marked at the bottom of the page, and `window.marinOnThisPage(nav)` starts a list that an app adds after the page loads. Nothing looks different. Version 1.12.2 is described below.

## Version 1.12.2

Version 1.12.2 makes every loading message in the shell's own sections say "Loading {app name}…" (for example "Loading Marin Reach…") instead of naming the kind of information. Version 1.12.1 is described below.

## Version 1.12.1

Version 1.12.1 refreshes the pinned Marin UI baseline from 1.24.0 to 1.25.0. Marin UI now has the banner colors that the shell was carrying as its own copy in 1.12.0, so that copy is removed. Nothing looks different. Version 1.12.0 is described below.

## Version 1.12.0

Version 1.12.0 gives the MarinOS banner the same background and text colors as the footer in light and dark mode, instead of solid black. Version 1.11.1 is described below.

## Version 1.11.1

Version 1.11.1 links `security.txt` and the WCAG 2.2 standard once each in the Security and Accessibility sections instead of twice. `scripts/check.sh` also warns when Marin UI has a newer version than the pinned baseline. Version 1.11.0 is described below.

## Version 1.11.0

Version 1.11.0 refreshes the pinned Marin UI baseline from 1.19.0 to 1.24.0. The shell no longer carries its own copies of the score gauge, the accent-text-on-tint colors, the lighter page background, the form control border, or the dark-mode Alpha badge, because Marin UI now has all of them. Nothing should look different, except the dark-mode Beta badge, which now uses the lighter blue text Marin UI intended. The floating Feedback button also hides while the footer is on screen so it cannot cover footer links. Version 1.10.1 raises the border of form controls (text and date inputs, selects, checkboxes, radio buttons) to 3:1 contrast in light and dark mode. Version 1.10.0 shows license names (MIT License), links Marin App Shell and Marin UI to their Tech details on MarinOS, and lets a hash open an element inside a tab section. Version 1.9.0 adds a Services used part to the Tech section, declared in each app's `marin.yml`. Version 1.8.0 adds the standard Tech section and footer link: languages, dependencies and bundled components, a link to the software bill of materials, and a declared AI-use statement, all read from MarinOS's shared `data/tech.json`. Version 1.7.0 builds the Security section's "Built for" line from `project.audience` in `marin.yml`, so it can't drift from the manifest. It includes the 1.6.0 ARIA tabs keyboard pattern and the 1.5.1 contrast fix.

## Version 1.5.1

Version 1.5.1 fixes low-contrast accent text on tinted backgrounds (current nav link, hovered menu items) in light mode.

## Version 1.5.0

Version 1.5.0 makes About, Security, Accessibility, and Updates required footer
links for every MarinOS app. Apps can prepend app-specific links with
`template[data-footer-links]`, and platform-level apps can omit the separate
bottom MarinOS platform link with `hide-platform-link`. The default footer for
ordinary applications is unchanged.

## Version 1.4.0

Version 1.4.0 shows the accessibility score as a color-banded gauge (with the number and band word always printed).

## Version 1.3.0

Version 1.3.0 adds each app's Google Lighthouse accessibility score, the WCAG 2.2 Level AA statement, and an accessibility issue link to the standard Accessibility section.

## Version 1.2.2

Version 1.2.2 improves the Alpha status badge in dark mode by using the County gold
background with black text. This compatibility override is local to App Shell; Marin UI
the shell kept its own copy of this override until Version 1.11.0, when the same treatment arrived in Marin UI 1.24.0 and the copy was removed.

Version 1.2.1 makes the local application header read the recognized `alpha`, `beta`,
or `live` value from the app's own `marin.yml` `project.status` and render the shared
status badge beside `.app-title`. Catalog matching remains as the compatibility fallback
when the local manifest is unavailable or does not contain a recognized maturity value.

Version 1.2.0 imported the reviewed Marin UI 1.19.0 baseline and adds MarinOS
application-maturity status rendering. Catalog entries with `alpha`, `beta`, or
`live` status render the shared `.app-status` badge in the MarinOS menu. The current
application receives the same badge beside its name when the shell can match it to
the catalog.

Only the `.app-title` application name now links to `./`; the icon and subtitle are
not part of the home link. This lets the status badge link independently to MarinOS
status guidance without nested links. Existing component elements remain valid; an
optional `app-id` on `marin-app-header` improves local-development matching when the
page URL cannot match the production catalog URL.

Version 1.1.3 fixed legacy 48x48 icon stroke defaults while preserving explicit
widths and canonical 24x24 Lucide icons. See
[Icon stroke compatibility](docs/icon-compatibility.md) for that upgrade contract.

Version 1.1.1 established installer synchronization of the consuming app's existing
`marin.yml` `platform.shell` value. Version 1.1.0 established the pinned brand, font,
and icon pipeline.

## Install into an app

Keep this checkout and `marin-ui` beside each other, then run:

```bash
bash scripts/install.sh ../marin-unzipper
```

The target app must already contain a supported `marin.yml` with one
`platform.shell` scalar. The installer updates only that scalar to the release being
installed. It refuses missing, duplicate, or unsupported manifest structures rather
than attempting a first-time structural migration. See [migration](docs/migration.md)
for the one-time conversion of an older app.

The installer automatically synchronizes the required fonts; no separate per-app
font-copy step is needed. For another source location:

```bash
bash scripts/install.sh ../marin-unzipper --font-source /path/to/marin-ui
```

Font sources must match the release's locked byte counts and SHA-256 hashes.
A matching local cache at `fonts/` is preferred over a sibling checkout; an explicit
`--font-source` takes precedence. An incomplete/mismatched cache fails with a clear
error rather than silently substituting another typeface. Prepare a verified
cache (also used by the root demo) when needed:

```bash
bash scripts/sync-fonts.sh ../marin-ui
```

Font binaries are hydrated from local source and ignored by Git. A fresh
checkout needs either a matching local `marin-ui` checkout or a prepared cache.
No script fetches fonts from the network. After installation the **app is fully
self-contained** and needs neither source repository at runtime.

### Managed paths

The installer replaces `vendor/marinos/`, synchronizes only these companion files,
and updates the existing `marin.yml` shell-version scalar:

```text
vendor/marinos/
vendor/fonts/Jost-wght.ttf
vendor/fonts/open-sans/OpenSans-VariableFont_wdth,wght.woff2
vendor/fonts/open-sans/OFL.txt
vendor/icons/lucide/layout-grid.svg
vendor/icons/lucide/chevron-down.svg
vendor/icons/lucide/copy.svg
vendor/icons/lucide/check.svg
vendor/icons/lucide/LICENSE
marin.yml -> platform.shell only
```

Unrelated fonts, app-specific icons, other vendor libraries, `index.html`, app code,
and security files are not changed. Within `marin.yml`, unrelated content,
comments, quoting, line endings, and file permissions are preserved wherever the
supported manifest format permits.

Inspect or verify without writing:

```bash
bash scripts/install.sh ../marin-unzipper --dry-run
bash scripts/install.sh ../marin-unzipper --check
```

`--dry-run` reports the `platform.shell` transition and managed asset changes without
writing them. `--check` verifies the installed shell and companion hashes and also
requires `marin.yml` `platform.shell` to match the installed release. An app that is on
an older release than this checkout passes when its own installed files are intact (checked
against the manifest it was installed with) and the check prints a note that a newer shell is
available, so a new shell release does not make every app's check fail until it is reinstalled.

To see which apps still need the new release, run this from the shell repo. It reads every app checked out next to it and fails for each one that is on an older shell, with the install command to run:

```bash
bash scripts/check.sh --apps
```

`--apps` also runs `scripts/sweep-apps.py --fail`: this release's `audit-footer.py` and `audit-header.py` against every repo checked out next to this one, plus a check that each repo's `scripts/check.sh` runs them. Run `python3 scripts/sweep-apps.py` on its own before a roll-out to get the whole list of fixes at once, and again at the end: done means it lists nothing.

A damaged install, a `marin.yml` that names a different shell than the one installed, or an app
newer than this checkout still fails. It does not
claim icon/catalog parity, deployment, accessibility, or security review has been
completed.

All inputs are checked and staged before replacement. The manifest update is part
of the same rollback-protected installation and is committed last after the managed
assets are prepared. Handled filesystem errors and interrupts roll back managed
paths and the original manifest. This is not a filesystem-wide atomic transaction:
a power failure or forced kill can leave a `.marinos-install.*` backup directory
and `.marinos-install.lock`. Stop concurrent work, inspect the lock's
`transaction.txt`, and recover the saved `old/` paths before removing them. Never
automatically delete a leftover backup or another process's lock.

## Minimal integration

```html
<link rel="stylesheet" href="vendor/marinos/marinos.css">
<link rel="stylesheet" href="assets/app.css">
<script src="vendor/marinos/marinos.js" defer></script>
<script src="assets/app.js" defer></script>

<marin-os-banner></marin-os-banner>
<marin-app-header app-name="APP_NAME" app-description="APP_DESCRIPTION" app-id="APP_ID">
  <!-- Supply template[data-icon] from the app's vendored Lucide SVG. -->
</marin-app-header>
<main id="main" class="container app-main">
  <section id="start" data-tab-section="start"><!-- App workflow --></section>
  <marin-app-info app-name="APP_NAME" repo="APP_REPO" security-src="security.json">
    <template data-about><p>App-specific About content.</p></template>
  </marin-app-info>
</main>
<marin-app-footer app-name="APP_NAME"></marin-app-footer>
```

Use one app-selected Lucide icon consistently in its header, favicon, and catalog
entry. A missing custom icon uses the bundled Lucide `layout-grid`, not invented
geometry. The shell does not rewrite app-specific icons or the separate MarinOS
catalog. See [components](docs/components.md) and [integration](docs/integration.md).

## Source layers and reproducible builds

```text
vendor/pico.min.css                    pinned base
vendor/marin-ui/app-brand.css          byte-identical reviewed UI snapshot
vendor/marin-ui/lock.json              provenance and hashes, including fonts
vendor/icons/lucide/                   only the six shell-owned icons + license
src/brand-compat.css                   documented policy corrections pending upstream
src/shell.css                         web-component integration and footer
src/marinos.js                        behavior; icon map generated from SVG files
             -> scripts/build.sh -> dist/
```

The current UI input is an explicit import of the supplied Marin UI 1.33.0 checkout.
The lock records its hashes and provenance. The build uses only these pinned inputs,
never whatever a sibling repo happens to contain.
Font URL rebasing and removal of legacy SVG stroke CSS are counted adapters;
upstream structure changes fail and require review rather than a fuzzy rewrite.

An intentional upstream refresh is separate from an app installation:

```bash
bash scripts/sync-ui.sh ../marin-ui
# Review the locked inputs, compatibility adapters, demo icon parity and metadata.
bash scripts/build.sh
bash scripts/check.sh
```

The source checkout is read-only. If it is a Git checkout, commit/review its changes
before importing. Update `MARIN_UI_VERSION`, `marin.yml`, demo references and docs
when adopting another version; the import updates the version pin and lock but
does not manufacture a completed visual review.

## Validation and local review

```bash
bash scripts/check.sh
bash scripts/check.sh --browser --font-source ../marin-ui
```

The default checks do not mutate `dist/`: they verify reproducibility, input hashes,
brand policy, source/manifest integrity, installer preflight, rollback, preservation
of unrelated files, and deterministic output. Python 3.10+ and Bash are required.
JavaScript syntax checks use Node when available and explicitly report a skip.
No production Node/runtime package manager is introduced.

`--browser` requires Python Playwright, Chromium and real, hash-verified fonts. It
runs an in-memory browser fixture: real local font bytes are loaded via Blob URLs,
then decoded/rendered fonts, header geometry, icons, routes, menus, dark mode and
focus are inspected. It is **not** a localhost navigation, network/CSP or deployed
HTTP test. `tests/browser_http.py` provides a separate HTTP-loading check:

```bash
python3 tests/browser_http.py --font-source ../marin-ui
```

For manual review of this repository, prepare the font cache, then serve the root:

```bash
bash scripts/sync-fonts.sh ../marin-ui
python3 -m http.server 8765 --bind 127.0.0.1
```

Open `http://127.0.0.1:8765/`. Confirm local font requests succeed, the app identity
returns home, information routes work, and the page is usable with a keyboard at
narrow widths in light/dark modes. Keep `font-src 'self'` in consuming apps; the
production CSS contains no `local()`, CDN, Blob, or data font sources.

See [versioning](docs/versioning.md), [migration](docs/migration.md) and
[brand implementation](docs/brand.md). Generated `dist/` is committed unchanged;
never patch vendor files in individual applications.
