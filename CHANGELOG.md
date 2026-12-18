# Changelog

## 3.20.0 - 2026-12-18
- Fields from `form.json`: `build-text.py` draws each group of fields between `<!-- BEGIN generated form: group-id -->` and `<!-- END generated form -->`, each with its label, control, help line, the words under a slider's ends, more help behind an info button and an error line, in Marin UI's classes, with the words in the HTML so the fields show with no script. It fails when a group is drawn on no page or twice on one, a field id is used twice, a starting value is not one of the choices, or a key is in no word list. Why: step 3 of `plans/TEXT-SCHEMA-PLAN.md`; Meeting Meter and Marin QR typed their fields, and each drew its help, info buttons and error lines its own way.
- The shell opens and closes a field's info panel (`[data-field-more]`), so an app writes no code for it.
- New `marinFieldError(control, words)`: shows the words in the field's error line (`#{id}-error`) and marks the control `aria-invalid`; with no words it clears both. Why: Marin QR had its own copy for three fields and its tracking rows.
- `marinText` fills `{app}` with the app's name (from `<marin-app-header>`) when a script gives none, as `build-text.py` does in the page: `marinText("page.loading")` is "Loading Meeting Meter…". Why: Meeting Meter typed its own name to get its loading line.
- `data-text-item` fills the `item` a `<marin-actions>` acts on ("Copy the meeting summary"), in the build and when the page loads, and `audit-text.py` lists a typed `item`. Why: Meeting Meter and Marin QR typed it, and the audit did not see it. The shell's demo page baseline lists its three.
- Words: `form.required` ("required", beside a required field's label) and `action.moreAbout` ("More about {label}", the info button). An app's own `form.required` is the shell's wording now: Marin Zipper's is removed.
- `audit-text.py` lists a sentence that holds an example address or color ("Enter a full web address, such as https://…") and a string passed to an app's own function whose name ends in `Error` (`setFieldError(…)`); only `Error(`, `new Error(` and the like are a developer's message. Why: Marin QR had nine field errors the audit did not see.
- `audit-shared-helpers.py` does not list a `file` field drawn from `form.json`: it is a labeled form field, not an upload screen. Why: Marin QR's center image field needed an allow comment.
- The schema checker names the place, not the whole entry, when an entry has a property it may not have (`forms[0].fields[0]: is not allowed here (only a file field has accept)`).
- Marin UI 2.9.0: the finished `form.schema.json` (1.0.0) and the field classes (`.app-field__head`, `.app-field__more`, `.app-field__more-panel`, `.app-choices`, `.app-choice`, `.app-check`, `.app-range__ends`).
- Tests: `tests/test_build_text.py` (drawn fields and their problems), `tests/browser_text.py` (fields with no script, the info button by mouse and keyboard, `marinFieldError`, 24px targets, 320px, 200% text, text spacing, forced colors and axe in light and dark), `tests/test_audit_shared_helpers.py`.
- Installing this release: an app with its own `form.required` in `text.json` deletes it. To move fields, follow "3.20.0: fields from form.json" in `docs/migration.md`.

## 3.19.1 - 2026-12-17
- `text-core.js` ships in `dist/` (installed as `vendor/marinos/text-core.js`), so an app's Node tests get the same `marinText` as the page: see "In a Node test" under "Text" in `docs/components.md`. Why: Marin Zipper's tests run its script with no page and had no way to read its word list.
- `audit-text.py` no longer lists a string passed to `.includes(`, `.indexOf(`, `.startsWith(` or `.endsWith(` (a comparison, like `===`), or a `DOMException` message (an error a developer reads). Why: both showed up as typed words in Marin Zipper.
- `docs/components.md` says what a `data-text` place may hold (words only; code, a line break or a required mark go in their own element) and how an app that keeps state per tab listens for `marin-tab` and opens a tab from the address.
- Marin UI 2.8.1: a word list fails three periods in place of an ellipsis ("Preparing...") and "cancelled". Zipper had both.
- Found while moving Marin Zipper, step 2 of `plans/TEXT-SCHEMA-PLAN.md`. Installing this release: nothing to change.

## 3.19.0 - 2026-12-17
- New slide show: mark up a deck of cards with `[data-slides]` and a Fullscreen button (`data-slides-open`), and the shell shows it one card at a time in a full-screen modal dialog. Previous and Next, the arrow keys, Home and End, and a swipe move between slides; "Slide 3 of 8" shows at the top; fullscreen uses the browser's where there is one; Escape closes and focus goes back to the button that opened it. Each slide has its own address (`?slide=<id>`), so Back and Forward move between slides and a link opens one. A button on a card (`data-slides-start`) opens it at that card; in Wrapped it covers the card, so a click anywhere on a card opens it fullscreen there. Without JavaScript the slides stay a page of cards. Why: step 2 of `marin-pulse/plans/WRAPPED-PLAN.md`; Marin Pulse's Wrapped needs it, and any app with a deck of cards can use it.
- Tab goes round inside the show, as in Expand. Why: a modal dialog alone lets Tab leave for the browser's toolbar.
- New `audit-slides.py`, shipped in `dist/`: it lists a deck or slide with no `id`, a slide with no `h2`, a Fullscreen button that names no deck, a button not `hidden` in the markup, a slide's button outside a slide, and a hand-written show. `sweep-apps.py` runs it for a repo whose pages have a slide show and checks that its `scripts/check.sh` does too.
- `audit-buttons.py` accepts `.wrapped-slide__open`, the button that covers a Wrapped card.
- Words: `action.fullscreenSlides` ("Fullscreen"), `action.fullscreenSlide`, `action.previousSlide`, `action.nextSlide`, `action.closeSlides`, `page.slides.pager`, `page.slides.position` and `page.slides.title`.
- Marin UI 2.8.0: the Wrapped slide (`.wrapped-grid`, `.wrapped-slide`) and its bright campaign palette, five new icons in Marin UI's set, and contrast checks.
- Tests: `tests/browser_slides.py` (keys, swipe, Tab, Back and Forward, links, focus, title, reduced motion, 320 px, no JavaScript, axe on slides 1, 5 and 8 in light and dark) on `tests/fixtures/slides.html`, and `tests/test_audit_slides.py`.
- Installing this release: nothing to change. An app that adds a slide show runs `audit-slides.py` in its check.

## 3.18.0 - 2026-12-17
- Every word the shell shows comes from its word list, `src/text.json` (Marin UI's `text.schema.json`), built into `marinos.js` and shipped as `dist/text.json`. That is about 370 entries: status and error lines, button and menu names, section headings, and the About, Security, Accessibility and Tech sections. `UPLOAD_MESSAGES` and `ACTION_MESSAGES` read from it. Why: step 1 of `plans/TEXT-SCHEMA-PLAN.md`, so wording is changed and reviewed in one file and is ready for Spanish.
- `window.marinText(key, values)` gives the words for a key, fills `{slots}`, writes numbers the page's way and picks the plural form by `count`; `marinText.parts` keeps a link or element in a slot. It reads the app's own list from `<script type="application/json" id="marin-text">`. An unknown key shows the key and warns; with `<html data-text-strict>` it throws. The lookup is `src/text-core.js`, tested in Node.
- New `build-text.py`, shipped in `dist/`: it fills `data-text` places and `data-text-aria-label`, `-title`, `-alt` and `-placeholder` attributes from the word lists, draws tab lists from `tabs.json`, and writes the app's list into the page. It checks what the schema cannot: an app changing a shell key that is not `overridable`, sentence case on labels, tabs and buttons, a key no list has, a tab with no panel, and translations (`text.es.json`) with other keys or slots; it lists translated keys whose English changed. `--check` fails when a page is out of date. The shell also fills any empty place when a page loads (`marinTextFill`).
- New `audit-text.py`, shipped in `dist/`: it lists words typed into an app's pages (outside generated blocks), scripts and build scripts, and `data-text` keys no list has. An app starts from `text-baseline.json` (`--write-baseline`), and `--fail` fails on anything new or on an entry fixed but still listed, so the count only goes down. `sweep-apps.py` prints the count for every repo and checks repos that have started.
- Tabs from `tabs.json`: the shell shows the chosen tab's panel, hides the others and sends `marin-tab`; `marinTabSelect(tab)` chooses one from a script. The keyboard pattern is the one every tab list already has.
- One no-JavaScript line and one loading line for every app: `page.noscript` ("Turn on JavaScript to use {app}.") and `page.loading` ("Loading {app}…"). An app may add `page.noscriptMore` or `page.loadingMore` under them; the shell's demo page uses `page.noscript`.
- Wording that had drifted now reads one way: "Couldn't load …" for every load failure (was "Could not load", "Unable to retrieve" and "could not be loaded"), "Try again" for every retry (the filter column said "Retry"), "Marin County" in the About and Accessibility sections (was "County of Marin"), and the comment that spelled "Sorted by Name, A to Z." The Security section's review date is no longer escaped twice.
- The report core takes its words from the word list (`marinReports.useText`) and writes dates with the page's language, not a list of English month names.
- Marin UI 2.7.0: the text, tabs and form schemas (`vendor/marin-ui/`, shipped in `dist/`). The form renderer comes with step 3 of the plan.
- Installing this release: nothing changes for an app until it starts. To start, follow "Moving to 3.18.0" in `docs/migration.md`: write `text-baseline.json`, add `build-text.py --check` and `audit-text.py --fail` to `scripts/check.sh`, and use `data-text="page.noscript"` and `data-text="page.loading"`.

## 3.17.0 - 2026-12-17
- Marin UI 2.6.0: on a phone (720px and under) the app header is one short row, with a 32px icon, no description and the Menu button beside the app name. A page has less space above and below its content, a smaller page title and less space under the search. Why: the header took 168px of a phone's first screen; it now takes 81px.
- "On this page" (`.toc`, `.docs-toc`) starts closed where it sits above the content. `marinOnThisPage()` adds a button to the list's heading that opens it (`aria-expanded`, `aria-controls`, `data-toc` on the box); on a wide screen the button is hidden and the list is open. Steps' "On this page" gets the same button. Why: on a Marin Docs procedure the open list was 308px tall before the text began.
- On a phone the search's kept place has 1rem under it, to match Marin UI, so nothing moves when it draws.
- Marin UI 2.6.1: on a phone a document page (`.page`) has the same 1rem space as other pages, so its sides line up with the header, and "On this page" sits 1rem above the text (was 3.5rem). Why: step 3 of Marin UI's `plans/MOBILE-HEADER-PLAN.md`, a review of every app at 320, 375 and 720px.
- `tests/browser_smoke.py` checks the phone header and "On this page"; `tests/browser_first_paint.py` checks the search's kept place on a phone.
- Installing this release: nothing to change. The description stays in `app-description`; it shows on wider screens.

## 3.16.3 - 2026-12-16
- The list of files to save now follows names that start with `./` or `../`, such as a module's `import ... from '../js/router.js'`. Why: Marin Learn's pages load their code as modules, and the list left out every file they import, so those pages would not open offline. Found while turning it on in Learn.
- Installing this release: nothing to change. An app with module imports gets them on its next install.

## 3.16.2 - 2026-12-16
- `browser-pwa.py` takes `--init-script <file>`: a script run in every page before the page's own. Why: Marin Emergency hides its pages behind a password screen, so the shared test could not see them. Its check passes a one-line script that opens the screen for the test.
- `tests/browser_pwa.py` gives its `offline: full` test app a password-style screen and opens it with `--init-script`, so the option is tested.
- Installing this release: nothing to change. An app with a password screen passes `--init-script` to `browser-pwa.py`.

## 3.16.1 - 2026-12-16
- `audit-pwa.py` and `browser-pwa.py` no longer write a `__pycache__` folder into an app's `vendor/marinos/`. Why: they import the shell's modules from beside themselves, and the folder they left made the app's next `scripts/check.sh` fail ("Vendored file set differs from the shell manifest"). Found while turning it on in Meeting Meter.
- Installing this release: nothing to change. Remove `vendor/marinos/__pycache__/` if a 3.16.0 check left one.

## 3.16.0 - 2026-12-16
- An app can be added to a home screen, open offline and take updates. It turns this on with `pwa:` in `marin.yml` (`install`, `offline: none | shell | full`, `short_name`). Install writes the app's `sw.js`, `manifest.webmanifest` and icons in `pwa/`, and `marinos.js` adds the manifest to every page and registers the worker for the app's folder. Why: Marin Emergency had its own offline worker, and every other app needed the same thing.
- The worker comes from one shared file, `dist/pwa-worker.js`, started from Marin Emergency's: network first, the saved copy when the network fails, gives a server error or takes more than 5 seconds. It never saves requests to other sites, anything but a GET, sign-ins, `no-store` or `private` answers, or redirects. Every cache name starts with the repo name, so apps on one domain never touch each other's.
- The list of files to save is built from what the app's top-level pages load, so it cannot fall behind. The worker's version is the shell version plus a fingerprint of the list.
- One status line at the top of `main#main` says when the device is offline and back online, and offers **Update now** when a new version is ready. It never reloads a page marked `<body data-unsaved-work>`.
- Icons are drawn from the app's catalog icon (`catalog-entry.json`) in white on Marin blue, in plain Python with no image library: 192, 512, a maskable 512 and a 180 Apple touch icon.
- New `audit-pwa.py`, shipped in `dist/`: it draws the files again from the app and lists one that is missing, edited or out of date, an app's own `sw.js` beside `pwa:`, files `pwa:` no longer asks for, and a content policy that blocks the manifest or worker. `sweep-apps.py` runs it on every repo, and lists a `scripts/check.sh` that does not run it when marin.yml has `pwa:`.
- New `browser-pwa.py`, shipped in `dist/`: an app's browser test for install, offline per mode, a server error and a slow connection, back online, and an update (refused with unsaved work, then applied, old caches removed, another app's kept), with axe-core on each message in light and dark. `tests/browser_pwa.py` runs it on a small app in each mode.
- `marin_manifest.py` reads the `pwa:` block (`read_pwa`), with its defaults and checks. `AssetError` and `require` moved to `marin_errors.py` so the audit can ship without the build's other modules; `assets.py` still provides them.
- Installing this release: nothing changes for an app without `pwa:`. To turn it on, add `pwa:` and `catalog-entry.json`, remove any worker of the app's own, install, commit the written files, and add `audit-pwa.py` to `scripts/check.sh` (`plans/PWA-PLAN.md` steps 2 to 4).

## 3.15.0 - 2026-12-16
- App code reads another MarinOS site's address by catalog id: `window.marinSite("marin-brand")`. It follows the live catalog, so read it when it is needed. Why: an app that links to or reads from another app had to write its address by hand.
- A link in a page can name a site: `<a href="../marin-anonymizer/" data-marin-site="marin-anonymizer">`. The shell points it at the site's catalog address and keeps what follows the site's folder; the relative `href` is the fallback. A page that adds such links after load calls `window.marinSiteLinks(container)`.
- `audit-hosts.py` accepts files a script builds from the catalog, listed in marin.yml as `platform.catalog-built` (space-separated: a file, a folder ending with `/`, or a pattern with `*`). In them an address must be the catalog's, so a built file left behind after a site moves is still listed, and so is a listed path that is not in the repo. Why: Marin Pulse and MarinOS build pages with other apps' addresses in them.
- `tests/browser_charts.py` reads the high contrast system color again until it settles, as it already did the chart's colors. Why: Chromium sometimes reported no system color for a moment, so the test failed now and then.
- Installing this release: list the files your scripts build from `vendor/marinos/sites.json` in `platform.catalog-built`, and replace other hand-written addresses with `marinSite`, `data-marin-site` or `window.marinDataUrl`. Run `audit-hosts.py` from `scripts/check.sh` (added in 3.14.0).

## 3.14.0 - 2026-12-16
- Every MarinOS address comes from the catalog (`marin-os/catalog.json`), so an app can live on any domain and a site moves by changing its catalog entry. The shell writes one address, the catalog's (`CATALOG_URL`); MarinOS, the data address (`window.marinDataUrl`) and each app's address come from it by id. Why: the shell, app pages and security settings had `marincountygov.github.io` written into them, so moving any site would break links, data and search.
- The shell is built with a copy of the catalog's ids, names and addresses (`src/sites.json`, also in `dist/sites.json`), so a page has every address the moment it loads. `python3 scripts/sync-sites.py` writes it from the `marin-os` checkout next to this repo, and `check.sh` fails when it is out of date. When the live catalog loads and a site has moved, the links the page drew (footer, status badge, MarinOS menu) follow it.
- The hand-typed list of three apps in the MarinOS menu is gone. Until the live catalog loads, the menu lists the catalog's listed apps from the built-in copy. Why: the hand-typed list had drifted and linked to "Marin Decision Maker", which does not exist.
- A link counts as our own when its domain is any MarinOS site's domain in the catalog, a County domain or this computer, so links to a MarinOS site on a new domain are not marked as outside links. On a first visit before a new shell release, a site that moved after the shell was built counts once the catalog is saved, from the second page on.
- Updates' "Visit" link uses the app's catalog address, or the address the app is open at when the catalog does not list it.
- Search: a result on another domain carries the typed words after `#` (`#marin-search=…`), since that domain cannot read this one's storage. The shell takes them out of the address as soon as it loads, before an app reads its own `#`, and goes to the section the address names. A result on the same domain still uses `sessionStorage`. `marinSearchRemember(href, words)` now returns the address to open.
- Installing this release: install writes every MarinOS address in `security.json` (the content policy and `data.externalDataSources`) from the catalog copy, then runs the app's `scripts/sync-security-meta.py --write`. Today that changes nothing, since every address is already the catalog's. Add `python3 "$ROOT_DIR/vendor/marinos/audit-hosts.py" "$ROOT_DIR" --fail` to `scripts/check.sh` once the app's hand-written addresses are gone (`plans/BASE-URL-PLAN.md` step 3).
- New `audit-hosts.py`, shipped in `dist/`: it lists another MarinOS site's address written into an app's pages, scripts, styles or settings, and any address on a MarinOS domain the catalog does not have. The app's own address, data IDs (`<site>/id/...`) and the security settings install writes are allowed. `sweep-apps.py` runs it on every repo and reads the data address from the catalog copy.
- `catalog.json` gained unlisted entries for MarinOS, Marin Data, Marin Emergency, Marin QR, Marin Links and Marin Brand Center, so every site's address is in it. MarinOS shows the same apps as before.

## 3.13.0 - 2026-12-15
- Installing this release: add `python3 "$ROOT_DIR/vendor/marinos/audit-charts.py" "$ROOT_DIR" --fail` to `scripts/check.sh`. A chart's buttons must offer Copy, Download and Fullscreen (`audit-actions.py`). Nothing else changes for an app: every app but Marin Budget already draws its charts with `marincharts.js`.
- `tests/browser_charts.py` waits for the high contrast colors before checking them. Why: Chromium sometimes reported no color for a moment after the page loaded, so the test failed about one run in three.
- Take Marin UI 2.5.1: the chart text fixes below, and two more found testing this release at 320 px with 200% text: a series name too wide for a chart's key wraps inside the chart, and names under columns and lines clear the lowest axis number.
- Chart.js support is gone. `[data-chart]` always draws with `marincharts.js`; a chart that still names `data-chart-lib` is drawn the same way and warns to remove it. Copy and Download no longer read a Chart.js chart's data. Installing this release: an app changes nothing, since every app but Marin Budget has moved; Budget, on hold, keeps its older shell.
- New `audit-charts.py`, shipped in `dist/`: it fails when an app carries or loads a chart library (Chart.js, D3, ECharts, Highcharts, Plotly and the like), names `data-chart-lib`, or lists one in `package.json` or `THIRD_PARTY_NOTICES.md`. Run `python3 vendor/marinos/audit-charts.py "$ROOT_DIR" --fail` in `scripts/check.sh`. `sweep-apps.py` runs it on every repo and lists a `scripts/check.sh` that does not. Why: so a chart library cannot come back once the apps have moved.
- `audit-actions.py` lists a chart's buttons (`context="chart"`) that leave out Copy, Download or Fullscreen: an `actions` list without all three, or no `expand`. Why: Mentions and Census limited their chart buttons, so their charts had no Fullscreen while Marin UI's example and Pulse did.
- The comment on `data-inline` in `marinos.js` no longer names a `summary` option, which charts do not take.
- Chart labels stay inside the chart when a reader widens letter and word spacing (WCAG 1.4.12), from Marin UI's `marincharts.js`. `tests/browser_charts.py` checks it. Why: in Marin Pulse, a long bar name was cut off at the chart's left edge.
- Chart words stay whole on a narrow screen with large text, from Marin UI's `marincharts.js`: a long name breaks after a hyphen, the unit line under bars wraps, and the numbers under bars stay inside the chart and never touch. Why: in Marin Census, at 320 px with 200% text, a bar chart's unit line and "Lagunitas-Forest Knolls" were cut off.

## 3.12.0 - 2026-12-15
- Charts are drawn by `marincharts.js`, which ships in `dist/` beside `marinos.js` and loads when the first chart is shown. It draws SVG with no outside library: about 11.5 KB compressed, where Chart.js is 71 KB. A `[data-chart]` without `data-chart-lib` uses it, and app code calls `await marinChart(element, spec)`. A chart that still names `data-chart-lib` keeps using Chart.js, so nothing changes for an app until it moves. Pie and stacked charts stay on Chart.js until Marin Budget moves. Why: the apps need only lines and bars, and every chart should come from one shared piece.
- Each chart says its result in a sentence under the title and has a closed "Data table" under it that sorts and opens for printing (`data-table="none"` leaves it out). Code writes the sentence from the numbers; there is no `summary` option, so no sentence is written by hand or by AI. A chart can name its unit (`data-unit`, `unit`).
- Each chart is one tab stop with a readout for the arrow keys that says where the point is ("3 of 30") and, on a line, the change from the point before, wraps long names, and is drawn again when its width, the text size or the color scheme changes. Its colors are Marin UI's new `--app-chart-1` to `--app-chart-6`, each 3:1 or more on a card in light and dark.
- A chart's buttons sit at its top right, beside its heading, and go under the heading when there is no room. A `[data-chart]` card takes the buttons from its `.chart-block` into the card. Why: they sat above the card, apart from the chart they belong to.
- A chart's Copy and Download make its Image, PNG, CSV, JSON and Markdown from the chart itself, and Download SVG works, as a file with the chart's title.
- Installing this release: an app changes nothing. Charts an app draws with its own Chart.js stay as they are until the app moves (`marin-ui/plans/NATIVE-CHARTS-PLAN.md`). A `[data-chart]` chart that names `data-chart-lib` (Marin Pulse) still uses Chart.js; its buttons now sit in its card, so a test that looks for them outside the card changes.
- Take Marin UI 2.5.0: `shared/marincharts.js`, the chart styles and the chart colors.
- `tests/browser_charts.py` tests the charts in light, dark and high contrast, at 320 pixels wide with 200% text, under a strict content security policy, with axe-core.
- `sweep-apps.py` lists a `THIRD_PARTY_NOTICES.md` that names a shell version, such as "App Shell 1.12.2". Why: the version changes at every install, so five apps and marin-os named one that was many releases out of date. Say the version is in `vendor/marinos/manifest.json`, as the app template does. Not part of `dist/`, so no app needs a release.

## 3.11.0 - 2026-12-14
- The Updates section reads `updates/<repo>.json` from the data address, not the GitHub API. marin-data saves each public `marin-` repository's merged pull requests there every day. Why: each visitor's browser asked GitHub directly, which shared their address with GitHub and failed when GitHub limited the requests. A new update now shows within a day.
- Installing this release: take `https://api.github.com` out of `connect-src` in every page and in `security.json` (change `csp.directives.connect-src`, then run `python3 scripts/sync-security-meta.py --write`), and out of `data.externalDataSources`. Browser tests that mocked `api.github.com` answer the data address instead (`updates/<repo>.json`, and `{"apps": {}}` for the score and Tech files), and serve the page as `app.localhost`, not `127.0.0.1`: on `127.0.0.1` or `localhost` the shell reads marin-data's local server, which the app's policy blocks. Chromium sends any `*.localhost` name to this machine and treats it as secure, so features like `crypto.subtle` still work. The app template's `tests/browser_smoke.py` shows how. The updates file's shape is `{"repo", "generatedAt", "updates": [{"number", "title", "body", "mergedAt", "url"}]}`. `sweep-apps.py` lists each app whose pages, `security.json`, docs or browser tests still name `api.github.com`.

## 3.10.0 - 2026-12-14
- The Accessibility and Tech sections read their files from the data address, https://marincountygov.github.io/marin-data/data/ (`lighthouse/lighthouse.json`, `tech/tech.json`, and SBOMs under `tech/sbom/`), not from marin-os. It is one setting, `DATA_URL`, and app code can read it as `window.marinDataUrl`. On your machine it is marin-data's server, `http://localhost:8050/data/`. Why: the weekly jobs moved to marin-data, which publishes their output from a data branch, so marin-os's `main` can require reviewed pull requests with no exceptions.
- Installing this release: list `https://marincountygov.github.io/marin-data/data/` in `connect-src`, in every page and in `security.json`, in place of the `marin-os/data/lighthouse.json` and `marin-os/data/tech.json` URLs: change `csp.directives.connect-src` in `security.json`, then run `python3 scripts/sync-security-meta.py --write`. `sweep-apps.py` lists each app whose pages, `security.json` or docs still name them.
- `check-advisories.py` looks up every approved npm and pypi package, every package one brings, every GitHub Action and every library file that names its package in GitHub's advisory database, and lists each published flaw at the approved version with the version that fixes it. A flaw that does not affect us can be accepted until a date. It exits 2 when a lookup fails. Why: a flaw published after a library was approved reached no one.
- `sweep-apps.py --dependencies-only` runs the outside-code part alone, and `--skip` leaves a repo out. marin-os runs both every week on a fresh copy of every repo. Neither is part of `dist/`, so no app needs a release.
- `audit-dependencies.py --check-list` checks the two new list fields, `advisories` and `acceptedAdvisories`.

## 3.9.0 - 2026-12-11
- Take Marin UI 2.4.2: a long path or name in `code` wraps, and captions, notes under a field and the name of a chosen file use the brand's muted color in dark mode. Why: at 320 pixels wide with 200% text a path on this repo's home page was wider than the screen, and Pico's gray in dark mode was 4.11:1 on a card, under the 4.5:1 minimum.
- A button in a row of actions (`.app-actions`) or alone in an empty state (`.app-empty`) wraps its words. Why: at 320 pixels wide with 200% text, "Announce demo update" and "Show empty state guidance" on Marin UI's home page were wider than the screen. A button inside a paragraph already wrapped.
- The demo table on this repo's home page scrolls in its own box (`app-table-wrap`), and the page lists Marin UI 2.4.2 as its baseline, not 1.55.0. Why: the table was wider than a 320-pixel screen.
- `audit-dependencies.py` lists outside code that is not on the approved list in marin-digital-standards (`security/approved-dependencies.json`), or does not match it: library files, fonts, packages, imports, install commands, GitHub Actions, containers, Node and Python versions and outside hosts. It exits 2 when the list is missing. Why: GitHub's alerts do not see library files copied into a repo, so nothing reported an old Excel reader with two known flaws.
- `scan-a11y.py` opens a repo's pages in light and dark and runs axe-core. axe-core 4.14.1 is stored once, in `tests/vendor/axe-core/`, and the shell's own scans no longer skip. Why: the scans were written, but nothing turned them on.
- Every repo runs both on each pull request, from `.github/workflows/dependencies.yml` and `accessibility.yml` here. Neither is part of `dist/`, so an app needs no shell release to get a change. This repo has its own `check.yml` now.
- `sweep-apps.py` runs the dependency audit on every repo, and lists one that does not run the shared checks.
- Take Marin UI 2.4.0, which now holds the tab styles; the copy in `src/shell.css` is gone. The chosen tab is no longer bold, and has an outline in high contrast mode. Why: bold words are wider, so the other tabs moved each time one was chosen, and in high contrast mode bold was the only sign of the chosen tab.
- The shared tab styles cover tabs marked `aria-current="page"` or `"step"`. Marin Mentions removes its own copies (`.mm-tabs .tab-button` and `.mm-rp-stages .tab-button[aria-current="step"]` in `assets/app.css`) in the pull request that installs this release; until then its tabs stay bold.
- Marin UI 2.3.1 is included: its unused Updates loader is gone. Nothing changes on a page.
- `audit-pr-text.py` shows the reading grade with one decimal place. Why: a score of 8.3 was listed as "grade 8", which looked like a pass.

## 3.8.0 - 2026-12-10
- The Updates section lists the app's merged pull requests, newest first: the title links to the pull request, then the date it merged and its list of updates. Why: it listed commits, so one change showed as several cards, robot commits showed with no details, and titles linked to commits.
- It shows 10, and "Show more (10 of N left)" adds 10 at a time, up to 100. Focus moves to the first new update. Search and Updates draw the button from one shared helper.
- The list comes from the points under `## Updates` in the pull request, or else its own bullets, or else its first sentences. The template's unfilled checklist never shows, and a title GitHub cut off with "…" is joined again.
- `audit-pr-text.py` checks a pull request's title and body against the release notes standard: a plain title of 72 characters or less, 1 to 5 points under `## Updates`, no file names, version numbers or build words, no mention of AI tools, and an 8th-grade reading level. Each app runs it from `.github/workflows/pr-text.yml`; a failure shows on the pull request and does not block the merge. `sweep-apps.py` lists an app with an Updates page that lacks the workflow or the `## Updates` template.

## 3.7.0 - 2026-12-09
- Each app writes its description once, as `project.description` in `marin.yml`. `audit-descriptions.py . --fix` copies it into the home page's meta description and every `<marin-app-header app-description>`. Why: most apps had two or three different descriptions, typed by hand in different places.
- `audit-descriptions.py` lists an app description that is missing, over 60 characters, ends with a period or does not start with a verb; a page with no meta description or one over 160 characters; a home card whose words are not the meta and lede of the page it opens; and County of Marin or a blocked word (CMS, SB272, view and others) in the words an app writes. A reading grade above 8 is a note with `--grade`, never a problem. `sweep-apps.py` runs it on every repo.
- `vendor/marinos/description.js` gives an app's Node build `metaDescription(text, builtLine)`: a record page's meta from the whole sentences of its data that fit in 160 characters, or the built line when none fit. `appDescription(appFolder)` reads the app description from `marin.yml` for a generator that writes the header.

## 3.6.0 - 2026-12-09
- `<marin-results>` draws the line above a list of results: "Last updated" when the app gives a time, then the count and the choices that narrow it (`24 results / District 1`). Why: four apps carried their own copy of the line, three wrote their own words, and each named its count differently.
- The count always says "results". The choices come from the filter column's own labels and defaults, so an app passes only the count.
- Screen readers hear "24 results, filtered by Subjects: District 1." The slashes are not read, and "Last updated" is not said on every change.
- A list's Copy starts with its results line, so a pasted list says what it holds. Download is unchanged. An app that copies fewer items gives `count`.
- The search page uses the same line: `18 results / “health”`, said after a pause in typing.
- `audit-results.py` lists an app's own results line, its styles, words passed to `setResults` and a hand-written "Last updated:" line. `sweep-apps.py` runs it on every repo.

## 3.5.0 - 2026-12-09
- Copy offers Markdown on a chart, a map and an event, and JSON on a list, a table, a chart and a map. Why: each kind of thing had its own short list, so Markdown and JSON were missing in places.
- A chart downloads JSON as well as PNG, SVG and CSV. Its CSV, JSON and Markdown come from the chart's own data when it is a Chart.js chart, so an app no longer writes them. Pressed before the chart is drawn, the group says so.
- A page with one table or chart offers its CSV and JSON in Download, after Text, HTML and Markdown.
- A card of updates on a home page copies Markdown too.
- Copy and Download leave out hidden text (a "Loading chart…" line). A chart's SVG is never one of the action buttons' own icons. Why: a group drawn a second time offered its own icon as the chart's SVG.
- `audit-actions.py` lists a `copy` or `download` list that leaves out a standard format for its context, in HTML and in `marinActions` calls. A list of only the app's own formats (a prompt) passes, and so does a line marked `audit-actions: allow`, also at the end of an HTML comment.

## 3.4.0 - 2026-12-09
- The footer shows the app's links first, then one MarinOS link to the MarinOS homepage on the row below. Why: the footer led with eight MarinOS links, and "Quality" or "Status" looked like the app's own pages.
- The app's links start with About and end with Data, with the app's own extra links after About. Why: MarinOS's extra links came before About.
- A standard footer link shows only when the app has that section, read from `marin-app-info`.
- The app's links are named by the app name people see, are a list in every browser, mark the open section, and move focus to the section's heading when chosen.
- `platform-name` is ignored; the MarinOS link always says MarinOS.
- Take Marin UI 2.3.0: footer links are always underlined and keep their color in high contrast mode.

## 3.3.0 - 2026-12-08
- Back returns focus to the card that was opened when its page is a file of its own or the app draws it. Why: only `marinRecordPage` did this, so in Marin Pulse, Marin Learn and on home pages the keyboard started again at the top.
- A card's name on a document page has no "#" link beside it. Why: the name is the card's only link, and Marin Pulse's cards had two.
- A card in a record list has its record's own id, not its place in the list.
- `audit-a11y.py` no longer lists a list of cards that are in the page, with headings of the right level. Why: it took Marin Pulse's lists for ones that script fills.
- Take Marin UI 2.2.0: a card may have a logo.

## 3.2.0 - 2026-12-08
- `marinRecordPage` returns `refresh()`, which draws the open page again when newer data arrives and leaves the reader where they are. Why: Marin Emergency gets newer vendor data while a vendor's page is open.
- A button on a line of its own (Show more) wraps its words. Why: with 200% text it was wider than a 320-pixel screen, and each app would have needed its own rule.
- A tab with a long name wraps.
- Take Marin UI 2.1.3: long words on cards, on the page of a thing and in the feedback link fit a 320-pixel screen with 200% text, and a table that scrolls in its own box no longer widens the page.

## 3.1.2 - 2026-12-08
- Take Marin UI 2.1.2: the app's name in the header fits a 320-pixel screen with 200% text.

## 3.1.1 - 2026-12-08
- Another tab opened from a thing's page (Reports, About) has the app's name as its H1. Why: the thing's name was the only H1, and the tab hid it.
- Take Marin UI 2.1.1: the MarinOS banner fits a 320-pixel screen with 200% text.

## 3.1.0 - 2026-12-08
- Copy, Download, Share and Compare say what happened on the card that was pressed. Compare adds a link to the comparison once two are picked, and a picked card shows a check. Why: on a long list the message and the link were thousands of pixels away, and color was the only sign of a pick.
- In high contrast mode, a pressed button (Compare, Sort, layout) looks pressed. Why: it looked the same as the others.
- A list of cards has `role="list"`. Why: Safari with VoiceOver stops calling a list with no bullets a list.
- A page for a thing that is not there has its own tab title, and the comparison's button reads "Clear comparison".
- Take Marin UI 2.1.0: links are 7:1 or more, and a card's name and checkbox are 44 by 44 pixel targets.

## 3.0.0 - 2026-12-08
- Add `marinCard` and `marinCards`, which draw every card from plain data and decide which parts show, in the browser and (as `card.js`) in an app's Node build. `build-home.py` and the record list draw the same card. Why: each app wrote what is inside its cards, and they had drifted.
- Add `marinRecordPage`, which draws the page a card opens in one layout and runs its address, title, focus and Back, and Compare, which puts two or three things side by side.
- `audit-cards.py` lists a card written by hand, an accordion or form control on a card, a name that is not a link, and the old class names. `sweep-apps.py` runs it on every repo.
- Take Marin UI 2.0.0: the `.mm-card`, `.directory-card` and `.app-card--secondary` styles are gone, the record list no longer takes `data-image`, and its `data-badge` is now `data-card-status`. An app moves its cards in the pull request that installs this release.

## 2.26.1 - 2026-12-08
- A home page search lists the app's own results first, as the results page does. MarinOS still puts the best match first. Why: a search for "health" in Marin Docs showed only Marin Pulse results.

## 2.26.0 - 2026-12-08
- Add `<marin-search>`: one search for home pages, results pages and document sets. It puts results under the name of the app they open, keeps the search in the address, lets people reach every result it counts, and says when a list could not load. Why: apps had five versions of the search, only one had a results page, and a failed load read "0 results".
- Add `audit-search.py`, which lists search code an app carries, and `search-sources.schema.json`. `sweep-apps.py` runs the audit on every repo.
- Take Marin UI 1.59.0: the search styles and rules. The `.home-search` styles are gone. It also brings 1.58.0's fix: a long email address wraps on a narrow screen.

## 2.25.0 - 2026-12-08
- `audit-actions.py` lists a dropdown, checkbox, field or text inside a `.action-toolbar`. Why: Marin Mentions had a dropdown among its action buttons, and only the designated buttons belong together.
- `setResults(0)` no longer adds a Reset filters button to the results. Why: Reset belongs only in the filter column, beside its title.
- Remove the `.action-search` styles, a search box in the toolbar. No app used them, and search belongs in the filter column.

## 2.24.1 - 2026-12-07
- In the steps layout, a link in "On this page" scrolls to its part and moves focus to the part's heading. A link to something else inside a step does the same. Why: the code for the browser's Back button also ran on these links and sent people back to the step heading.

## 2.24.0 - 2026-12-07
- On a results page, the shell puts a missing page group in the results toolbar (adding the toolbar when there is none), not at the top. A home page with a search box gets no page group. Why: Sort and the action buttons belong together above the results, and a search home page has nothing for them to act on.
- `audit-actions.py` lists the old layout (a page group outside the toolbar, a second `context="results"` group, Sort apart from the buttons, an app's own Sort dropdown) and a page group on a search home page.
- Take Marin UI 1.57.0: the rules above, and Sort on a results list wherever another order helps.

## 2.23.1 - 2026-12-04
- Take Marin UI 1.56.1: the `.steps-pager .action-button` size rule is gone. Previous in a steps pager is still 44 px square, from the shell's own action-button rule. Why: it copied that rule, and `audit-actions.py` lists app CSS that changes action-button sizes.

## 2.23.0 - 2026-12-04
- Remove the older action pieces that 2.21.0 kept for one release: the `[data-copy-value]` Copy and `data-action="share"` handlers, `.doc-actions` with `data-formats-for`, `marinFormatMenus`, and the `.copy-button` styles. A page with one of them no longer stops the shell from adding the page group. Why: every app now draws these buttons with `<marin-actions>`, and keeping the old ones let new work build them by hand.
- The Updates feed's cards have a card group (Copy as Text or HTML, and Share) in place of their own Copy button. Copy still carries the app's name, the date and a link back to the app.
- `audit-actions.py` lists `data-copy-value` (and `data-copy-html`, `data-copy-announce`) and the `.doc-actions` group. `audit-buttons.py` no longer counts `.copy-button` as a passing class. Why: Marin Links' Copy buttons used `data-copy-value` on an `.action-button` and passed the sweep.
- Take Marin UI 1.56.0: the `.copy-button`, `.doc-actions` and `.doc-action` styles are gone.

## 2.22.3 - 2026-12-04
- `audit-actions.py` lists a Copy or Download menu built from a `.menu-toggle` with the copy or download icon or named "Copy, choose a format", a Copy button of the app's own (`data-icon="copy"`), and the copy messages "Copied." and "Copy did not work". It lists each line once for each kind of problem. Why: Marin Magic's hand-built Copy and Download menus and Marin Spec's Copy prompt buttons, with their own messages and a timer, passed the audit.

## 2.22.2 - 2026-12-04
- A card `<marin-actions>` inside a `<dialog>` shows its messages in its own status line, not in the list's. Why: in Marin Reach, the event dialog's "Copied" message went to the list behind the modal dialog, where a screen reader cannot reach it.

## 2.22.1 - 2026-12-04
- A `<marin-actions>` whose `url` cannot be resolved against the page's address (a page with no real address, such as an embedded test page) keeps the link as written instead of failing to draw. Why: Marin Jobs' cards drew no buttons and threw an error on such a page.
- `audit-actions.py` no longer lists an id or class that only ends in `copy-button` (`csv-recovery-copy-button`, a button that copies a file). Why: Marin CSV's "Create independent copy" button was listed as a hand-built copy button.

## 2.22.0 - 2026-12-04
- Add `<marin-sort>` and `marinSort(container, options)`: the shell draws every list's Sort buttons from a set of six orders (`newest`, `oldest`, `high`, `low`, `az`, `za`, each with its Lucide icon and name) and an app's own (`{ key, label, icon }`, such as Book order). It keeps the choice in the address (`?sort=`), says "Sorted by name, A to Z." to screen readers, sends `marin-sort`, and sorts the list itself when its items carry `data-sort-name`, `data-sort-value` or `data-sort-date`. `docs/components.md` ("Sort") has the attributes and the rules. Why: each app drew its Sort buttons by hand with inline icons, only some kept the order in the address, and none said anything when it changed.
- Table headers (`.sort-button` with `data-sort-key`) are sorted by `marinSortTable(table)`, which the shell runs on every table when a page loads and an app calls for a table it draws later (`{ reset: true }` for a table drawn again with other data). Numbers sort as numbers. It starts from a header's `aria-sort`, says the new order, sends `marin-sort` (`{ key, direction }`), and on a page with one sortable table and no `<marin-sort>` keeps it in the address (`?sort=name-desc`). Why: a column marked `ascending` needed two presses to sort the other way, numbers sorted as words in some browsers, and Marin Mentions and Census wrote their own header code.
- Every action button is an icon only. The page and list groups no longer show a word beside each icon on wide screens (`.action-button__label` is gone); each button keeps its name in `aria-label` and `title`. Why: one look for every group, as the Sort, layout and table buttons already were.
- A `<marin-actions>` inside an `.action-toolbar` has no margin of its own, so it lines up with the Sort and layout groups beside it (it sat 4 pixels lower).
- `audit-actions.py` lists a Sort group written by hand, app code that sets `aria-sort`, and an inline Lucide sort icon.
- Take Marin UI 1.55.0: the Lucide icons `arrow-down-a-z`, `arrow-down-z-a`, `arrow-down-wide-narrow`, `arrow-up-narrow-wide`, `calendar-arrow-down`, `calendar-arrow-up` and `list-ordered`, the Sort rules, and `<marin-sort>` left off the printed page.
- `tests/browser_sort.py` checks the names, icons, pressed state, address, message, event and sorting of `<marin-sort>` and of table headers; the demo page shows both.

## 2.21.2 - 2026-12-04
- An app's own format for `<marin-actions>` can be described as `{ label, as, fileName, make }`: its words in the menu ("CSV, Programs", "JSON (whole guide)"), the kind it is for its file extension and message, and its own file name. Why: Marin Docs, Pulse and Budget offer two of the same kind in one menu (a CSV for each table, the JSON of a page and of a whole guide), which the format name alone could not tell apart.
- Copy and Download of a page's content, and the marking of searched words, leave out `<marin-actions>`. Why: with words beside the icons, a page's copied text began with "Copy Download Share Bookmark Print" and its last message.
- A format that cannot be made yet can say what to do: an error with `marinMessage` ("Select a row, column or cell first.") becomes the group's alert in place of the shell's own failure words. Why: Marin Budget copies the cells a person selects, and with none selected the general "Couldn't copy" message did not say what to do.
- `audit-actions.py` no longer lists a `<marin-actions>` context or action that a generator fills in (`context="${kind}"`). Why: Marin Pulse's page builder writes the context from a template.
- `tests/browser_actions.py` checks a described format's words, file name and message, and that copied content has no button words.

## 2.21.1 - 2026-12-04
- Take Marin UI 1.54.1: every tinted state meets WCAG 2.2 AAA contrast (7:1) from one tint. Focused and hovered menu items, the current app tab, topic and step, and the Beta badge were 6.5:1 (Beta 5:1 in light mode); the Alpha and Live badges were 6.7:1 and 5.3:1. `--app-tint`, `--app-tint-soft` and a stronger `--app-accent-on-tint` now carry them all.
- Pressed action buttons and chips, and hovered buttons in a group, use `--app-tint` and `--app-tint-soft` instead of mixing their own tint. `tests/test_contrast_tokens.py` fails a rule that mixes its own.
- Every `.menu` (action button menus, the MarinOS banner menu, an app's own) closes when focus leaves it. Why: an open panel could cover what got focus next (WCAG 2.4.12, Focus Not Obscured).
- `tests/browser_actions.py` checks that Tab out of a menu closes it and that a focused menu item is 7:1 as drawn; `tests/browser_button_patterns.py` checks a pressed chip and a pressed action button, in light and dark mode.

## 2.21.0 - 2026-12-04
- Add `<marin-actions>` and `marinActions(container, options)`: one component draws every Copy, Download, Share, Bookmark, Print, RSS and Expand button, always in that order, for a page, a list, a card, a table, a chart, an image, a presentation, a map, a section or an event. It makes Text, HTML, Markdown, tab-separated Text, CSV, JSON, PNG, SVG and an image's original file itself; an app adds any other format through `formats`. `docs/components.md` ("Action buttons") has the attributes, what each context shows, the messages and the keyboard. Why: each app put these buttons together by hand, so their order, menus and messages drifted, and many pages had none.
- Every page has actions: a page with no `<marin-actions>` page group (and none of the older hand-built ones) gets one below its H1 with Share, Bookmark and Print. An app that draws its own with script marks `<main data-page-actions="script">`.
- Share is a menu with Copy link, "Email a link to this page" (worded to make sense on its own) and, on a touch screen, the phone's own share sheet. Bookmark tells the person how to bookmark the page in their browser (no browser lets a page do it), and the app saves nothing. Print is its own button. Expand comes from Marin Budget's table fullscreen: a named modal dialog, Tab kept inside, Escape to close, focus back to the button, and the browser's fullscreen where there is one (left again if the person closed it before the browser finished going fullscreen).
- Messages: each group has a status line that everyone sees and screen readers hear. A failure is read at once, shows the `circle-alert` icon with its words and says what to do; a failed copy shows the text in a box, selected, with focus on it. A message stays until the next action. The words live in one table in the shell.
- Spacing: every `.action-group` is separate buttons, each at least 44 by 44 pixels and 8 pixels apart (side to side and between rows), with 16 pixels between groups (`--action-size`, `--action-gap`, `--action-group-gap`), and the focus ring 2 pixels outside. Pico's joined button-group look is undone. `action-group--spaced` has no styles of its own any more. Menu items are 44 pixels high. Why: people with a tremor, a stylus or wide fingers pressed the wrong button in the joined bars, and 36-pixel buttons were below the 44-pixel target size.
- Menus: Up, Down, Home and End move between a menu's items, Down or Up on the button opens it, and choosing an item keeps focus on the menu's button.
- Add `audit-actions.py`, which an app runs with `--fail` from `scripts/check.sh`, and run it from `sweep-apps.py`. It lists a page with no page group, the older hand-built pieces, Print as a Download menu item, CSS that changes action button sizes, bookmark tricks, a greyed-out RSS link, messages the app writes itself, and an unknown context or action.
- Take Marin UI 1.54.0: print styles for every page, the Lucide icons `bookmark`, `share-2`, `image` and `circle-alert`, and the "Action buttons" rules.
- The demo page shows a page group, a list with cards, a table and an image, and its own copy button uses the component.
- `tests/browser_actions.py` (run by `scripts/check.sh --browser`) checks the order, sizes and spacing, the words, the menus and their keys, every success and failure message, Share, Bookmark, Print, RSS, Expand, a card's group and the page group the shell adds, in light and dark mode.

## 2.20.0 - 2026-12-03
- Take Marin UI 1.53.0: link context. Every link says what it does: a phone, text, email, calendar, feed or map link gets a Lucide icon before its words and hidden words for screen readers; a file link gets its type icon and its type and size as visible words ("Adopted budget (PDF, 4.2 MB)") and its MIME `type`; a link to another site gets the `external-link` icon after its words, hidden "(external site)" and `rel="external"`. Outside links open in the same tab; only feeds and maps keep a new tab, say so and get `rel="noopener noreferrer"`. MarinOS apps and marincounty.gov count as this site. The shell runs it on the page and, through its existing watcher, on every link added later. Why: people could not tell a link that dials a phone, downloads a 4 MB spreadsheet or leaves the site from one that opens a page.
- Bundle the Lucide icons `phone`, `mail`, `file-text`, `file-spreadsheet`, `presentation`, `file-braces`, `file-code`, `file-archive`, `file-image`, `calendar-plus` and `external-link`.
- The Updates feed and record list cards, the accessibility report link, Lighthouse results, repository and SBOM links the shell draws no longer set `target="_blank"`.
- Add `audit-links.py`, which an app runs with `--fail` from `scripts/check.sh`, and run it from `sweep-apps.py`. `docs/components.md` ("Link context") and `docs/versioning.md` describe it.
- `audit-cards.py` no longer skips classes that start with `editor-`. Why: the Marin Learn editor it left out was removed, so a card named that way is now checked like any other.
- `sweep-apps.py` lists a GitHub workflow that still runs `playwright install --with-deps`, a job in Playwright's container (`mcr.microsoft.com/playwright/python`) with no `timeout-minutes`, a container tag that is not the repo's pinned `playwright==` version, and a container job with setup-python's `cache: pip` (it cannot find pip inside the container, which failed Marin QR's check). Why: `--with-deps` downloads Chromium's system packages from the Ubuntu mirror, which took over 10 minutes for 35 MB on Marin Anonymizer and left its check hanging. The container already has them.
- The README no longer keeps its own list of releases, which stopped at 2.12.0; it points to this changelog, and `scripts/check.sh` fails if a `## Version` section returns to the README. Why: two lists of the same releases drift apart.

## 2.19.1 - 2026-12-03
- `sweep-apps.py` runs `audit-steps.py` on every repo (not Marin UI, which holds the steps script itself) and lists a repo whose pages use the steps layout but whose `scripts/check.sh` does not run it. Why: Marin Docs' Engage Marin Playbook used the layout with no steps check, and nothing could see it.

## 2.19.0 - 2026-12-03
- Take Marin UI 1.52.0: the steps layout can let the app say when a step is completed. A nav with `data-steps-complete="app"` marks a step "Completed" only when the app calls `marinSteps(nav).setComplete(id)` (and clears it with `setComplete(id, false)`), and a step with `data-step-needs` shows only its heading, its `.step-empty` message, and Previous and Next until the steps it needs are completed. `marinSteps(nav)` returns `{ go, show, setComplete, isComplete }`, the same object on a nav the shell already started, and the nav dispatches `marin-step-complete`. Why: Marin Magic and Marin Anonymizer move to the steps layout, and there a step needs a file. A nav without the attribute (Marin Spec) works as before.
- `audit-steps.py` lists a step with `data-step-needs` that has no `.step-empty` message as a direct child, needs an id that is not a step on the page, or sits in a nav that is not app-marked; a `.step-empty` in a step that needs nothing; and an app-marked nav in an app whose script never calls `setComplete`.
- The demo page's Marin UI baseline reads 1.52.0 (it still said 1.45.0).

## 2.18.0 - 2026-12-02
- `audit-header.py` lists a home page whose browser tab title does not end in " | Marin County" (*Marin Pulse | Marin County*). A page below the home page keeps "{page} | {app name}". Why: the apps wrote "County of Marin" in the title, and nothing kept them the same.

## 2.17.0 - 2026-12-02
- Take Marin UI 1.51.0's `.app-out-link`: a link to another app, drawn like the feedback link with that app's icon.
- Take Marin UI 1.51.0 and ship `build-home.py` with `home.schema.json` in `vendor/marinos/`. An app lists its home page cards in `home.json` (order, title, address, description, Lucide icon, optional badge); `python3 vendor/marinos/build-home.py .` writes them into `index.html` between `<!-- BEGIN generated home -->` and `<!-- END generated home -->`, and `--check` fails when `home.json` breaks the schema, two cards share an id or address, or the page does not match. The cards stay in the HTML, so they show with no script. An app with no `home.json` is left alone. Why: Marin Pulse's and Marin Docs' cards were typed into each page, so order, wording and icons could drift.
- A card description longer than 60 characters, ending with a period or saying "County of Marin" fails the check (Marin UI 1.51.0). The schema checker shared with `audit-filter-column.py` now reads `maxLength`.
- `sweep-apps.py` also checks a repo that has a `home.json`: its cards must match and its `scripts/check.sh` must run `build-home.py . --check`.
- `sweep-apps.py` also lists a page description (`.lede`) that has a link in it: a description is plain text.

## 2.16.2 - 2026-12-02
- `audit-footer.py` and `audit-header.py` read all of an app's own code (its JavaScript, Python and CSS, not only `scripts/`; vendored copies and tests are skipped). `audit-header.py` also lists any breadcrumb, in a page (`aria-label="Breadcrumb"`) or in code. Why: Marin CSV and Marin Learn kept CSS for the retired feedback tag, and Marin Learn drew its own breadcrumb, which only a second search found.
- Add `scripts/sweep-apps.py`: it runs this release's footer and header audits against every repo checked out next to this one and lists any whose `scripts/check.sh` does not run them. `bash scripts/check.sh --apps` runs it with `--fail`. Why: run before a roll-out it gives the whole list at once, so each repo gets one pull request instead of several rounds.

## 2.16.1 - 2026-12-02
- Take Marin UI 1.50.0, which removes the old docs header styles (`.site-header`, `.header-inner`, `.docs-brand-icon`, `.breadcrumb-nav`) and three unused classes. Remove the shell's own compatibility rules for `.breadcrumb-nav` and `.docs-brand-icon` (font, icon strokes, icon defaults) and their test and build entries. Nothing changes on screen. Why: no page draws that header any more (Marin Pulse and Marin Brand moved to `marin-app-header`), and `audit-header.py` lists a page or generator that does.

## 2.16.0 - 2026-12-02
- The app name in `marin-app-header` links to `body[data-app-root]` when a page sets it, and to `./` otherwise. Why: pages below the home page had to carry a copy of a script (`app-home.js`) that rewrote the link after the header was drawn.
- Add `audit-header.py` (shipped in `vendor/marinos/`, run from an app's own check with `--fail`). It lists a page with no `<marin-app-header>`, a hand-built header, breadcrumb or standalone banner, a page below the home page with no `data-app-root`, and a generator in `scripts/` that still writes the old header markup. Why: Marin Pulse and Marin Brand still drew the old breadcrumb header on their generated pages, and nothing could see it. Apps pick it up the next time they run `scripts/install.sh`.

## 2.15.4 - 2026-12-02
- `audit-footer.py` also reads an app's `scripts/` folder and lists a generator that still writes a retired footer name (`marin-app-feedback`, `site-footer`, `footer-inner`, `class="app-feedback"`, `role="contentinfo"`). A line that must name one ends with `audit-footer: allow`. Why: Marin Docs' generator kept building the old footer and converting it, and the audit only read pages, so nothing could see it. Apps pick this up the next time they run `scripts/install.sh`.

## 2.15.3 - 2026-12-02
- Take Marin UI 1.49.0, which removes the old `.site-footer` and `.footer-inner` styles. Nothing changes on screen. Why: every app draws the shared footer, so the old docs-style footer styles were dead weight in every app's stylesheet.

## 2.15.2 - 2026-12-02
- Remove the `.site-footer` font rule from the compatibility styles. Why: no app draws that footer any more (every page uses `marin-app-footer`, and `audit-footer.py` lists one that does not). Nothing changes on screen. `audit-footer.py` lists only a page footer (`role="contentinfo"`, `site-footer` or `app-footer`), not a plain `<footer>` inside an article or dialog.

## 2.15.1 - 2026-12-02
- Take Marin UI 1.48.0. The feedback link and its row above the footer are styled by Marin UI now, and the shell no longer carries its own copy of those rules. Nothing changes on screen. Why: one place for the styles, and the old fixed `.app-feedback` rule is gone from the baseline.

## 2.15.0 - 2026-12-02
- Add `audit-footer.py` (shipped in `vendor/marinos/`, run from an app's own check with `--fail`). It lists a page with no `<marin-app-footer>`, a hand-built footer or feedback link, a page below the home page with neither `<marin-app-info>` nor `app-url` on its footer, and a `feedback-url` that is not `https://`. Why: Marin Pulse's generated pages drew an old footer with one MarinOS link, and nothing could see it.
- Remove the `<marin-app-feedback>` tag (it drew nothing since 2.14.0). Every app has dropped it. A page that still has it is listed by `audit-footer.py`.

## 2.14.1 - 2026-12-02
- The footer's links line up with the group name (Pico's navigation margin and padding no longer shift them 8px left). Why: seen on Marin Pulse at phone width.

## 2.14.0 - 2026-12-02
- **Footer.** The footer now has two groups: **MarinOS** (About, Status, Projects, Quality, Security, Accessibility, Tech, Updates) and the app (About, Security, Accessibility, Tech, Updates), each a named `nav` with a list. The `links` attribute is ignored: the order is fixed. Why: every app should show the same links in the same order.
- **Feedback.** The footer draws one feedback link, a bordered box with the `message-square` icon and "Share your {app name} feedback", at the right above the footer's top border. It is in the page flow, not fixed or sticky, opens in the same tab and has no scroll listener. An app can set its own form with `feedback-url` on `marin-app-footer` (full `https://` address); blank means the MarinOS form, and a filled-in value that is not `https://` is warned about and the link is left out. Why: the old floating button followed readers down the page and its form could not differ by app.
- **`app-url`** on `marin-app-footer`: pages below the home page set it (`../`) so the footer's About, Security and other links open the home page's sections. Why: generated pages had no such sections, and Marin Pulse's pages drew an old footer with a single MarinOS link.
- `marin-app-feedback` is retired: it draws nothing and is kept for one release so no page shows two feedback links. **Check each app:** remove the tag. Footer links are 44px tall (were 40px). Marin UI 1.47.0 adds the `message-square` icon.

## 2.13.2 - 2026-12-02
- The shell reads the app's `marin.yml` from `body[data-app-root]` (`./`, `../`, `../../`), not only from the page's own folder. Why: on a page below the home page the request for `marin.yml` went to a folder with none and failed (404), so the Security tab fell back to the security profile ("For County staff") instead of the audience in `marin.yml` ("The public"). **Check each app:** a page below the home page needs `data-app-root` on `<body>` to get the fix; Marin Docs already sets it. A page without it behaves as before.

## 2.13.1 - 2026-12-02
- A `.tab-button` with `data-icon` or `data-icon-end` draws the icon 1rem, beside the words. Why: in 2.13.0 the icon had no size on a tab, so it filled the button and pushed the words below it.

## 2.13.0 - 2026-12-02
- Add the `smartphone` and `monitor` button icons (`data-icon="smartphone"`, `data-icon="monitor"`). The pinned Marin UI baseline moves from 1.45.0 to 1.46.0. Why: the MarinOS Quality page labels its Phone and Desktop tabs with them, and the shell can only draw icons it bundles.

## 2.12.4 - 2026-12-02
- On a phone the column for the Filters button is reserved from the start (2.75rem, the button's fixed size). Why: the shell draws the button after the page is on screen, so the column was empty until then and the first row of an app's results (Marin Mentions' tabs) got 44px narrower and wrapped, pushing the list down. It measured 0.166 of layout shift once real cards were in the page. Nothing else changes.

## 2.12.3 - 2026-12-02
- `audit-a11y.py` notes a script in the page head that has a `src` and no `defer`, `async` or `type="module"` (one note for each script across the app; `data-blocks-on-purpose` leaves one out). Why: Marin Zipper's zip library, Marin Magic's spreadsheet library and Marin Mentions' chart library each blocked the page, and the audit could not see it.

## 2.12.2 - 2026-12-02
- `audit-a11y.py` lists a card list that script fills (`.search-results-list`, `.catalog-grid`) with no heading above it but the page's title. Why: Marin Software's list drew `h3` card titles straight under the `h1`, which the weekly Lighthouse scan scored 98 and the audit could not see.

## 2.12.1 - 2026-12-01
- A button with `data-icon` or `data-icon-end` keeps its icon when an app rewrites its words. Why: setting `textContent` removed the icon too, so Marin Budget's "Show more" had no arrow and Meeting Meter's "Copy summary" lost its icon after the first press.

## 2.12.0 - 2026-12-01
- Content that loads with data no longer pushes what is on screen. `main#main` is at least a screen tall, and a block with `data-loading` is too until the app removes the attribute. Why: with slowed scripts, Reach, Mentions, Census, Jobs and Learn measured layout shifts of 0.2 to 0.76, almost all from a footer or a later section being on screen while the app was still empty. **Visible change:** on a short page the footer now starts below the first screen.

## 2.11.1 - 2026-12-01
- A visually hidden heading in `.content` or `.docs-content` gets no `#` link. Why: apps add hidden headings to keep heading levels in order, and the link on one was a tab stop with nothing to see.

## 2.11.0 - 2026-12-01
- Pages no longer jump as they load. Everything after `<marin-app-header>` is held back until the header is drawn (it shows after three seconds if the script never runs, and nothing is hidden without scripting), and a home page search that is still `hidden` keeps its place. Why: Lighthouse measured layout shifts of 0.13 to 0.39 in a slowed local run, from the header arriving after the first paint and the search box arriving after its index.
- The `#app-status-message` the shell adds is visually hidden. A copy that fails still shows it. **Check each app:** one that writes messages people need to read, without replacing the element's classes, adds its own `<div id="app-status-message" role="status" aria-live="polite"></div>` in `main` (Jobs, QR, Links, CSV and Meeting Meter write to it). Why: a loading message in a visible line pushed the whole app down.
- Add `vendor/marinos/audit-a11y.py`: it lists skipped heading levels, form fields with no name, pages with no `main`, and notes `@import` style sheets. An app runs it with `--fail` in its check. It reads files only, not markup a script adds.
- The pinned Marin UI baseline moves from 1.44.0 to 1.45.0: card titles and search result groups can be `h2` and look the same, and Open Sans drops its unused width axis (280 KB to 160 KB, same file name).

## 2.10.0 - 2026-11-26
- The home page layout is in the shell: `.home-search` and its results, `.directory-grid`, `.directory-card` and `.directory-card__badges`, with `main.container.app-main` as the home page. Why: MarinOS, Marin Docs and Marin Pulse each carried their own copy of the search styles, and two of them used the document layout, so the search box and the cards jumped between them. The pinned Marin UI baseline moves from 1.43.0 to 1.44.0.

## Tooling, 2026-11-26 (no version change: the checker is not part of `dist/`)
- `scripts/check-apps.py` fails when an app checked out next to this repo is on an older shell than `SHELL_VERSION`. It compares each app's `platform.shell` in `marin.yml` with the `shellVersion` in its installed `vendor/marinos/manifest.json`, so a half-finished install fails too, and it prints the install command for each app that is behind. Libraries and the platform repo are skipped. Run it with `bash scripts/check.sh --apps`. Why: after a release nothing noticed which apps had not been reinstalled, so 18 apps sat on 2.8.0 and kept the About and Updates header links that 2.6.0 removed. It runs from the shell repo and not in each app's own check, so a new release still never makes an app's own check fail.

## Tooling, 2026-11-26 (no version change: the installer is not part of `dist/`)
- `scripts/install.py --check` lets an app lag the shell. An app on the release in this checkout gets the strict check as before. An app on an older release passes when its own installed shell, fonts and icons are intact, byte for byte against the manifest it was installed with, and the check prints a note that a newer shell is available. A damaged install, a `marin.yml` that names a different shell than the one installed, or an app newer than the checkout still fails. The installer's own final validation after an install stays strict. Why: every shell release made every app's local `check.sh` fail with "this release requires X" until the app was reinstalled, so 20 apps failed their own checks after shell 2.9.0 although nothing was wrong with them.

## 2.9.0 - 2026-11-26
- Add `title-heading="false"` on `<marin-app-header>`: the app name is drawn as plain text (a `p` with the same look, still the link home) instead of the h1. A page below the home page that has its own title uses it, so that title is the page's one h1. Why: every inner page of Marin Docs had two h1s, the app title and the page's own. Nothing changes without the attribute.

## 2.8.0 - 2026-11-26
- The pinned Marin UI baseline moves from 1.42.0 to 1.43.0: `.app-card` takes its background, edge color and shadow from `--app-card-bg`, `--app-card-border` and `--app-card-shadow` (the usual card look is the default), so a card with a state sets those instead of redrawing its surface. Why: the last five cards that drew their own surface could not use `.app-card` without losing a state. No component, attribute or path changed.

## 2.7.0 - 2026-11-25
- The list of cards (`.search-results-list`) and the record card (`.mm-card`, `__select`, `__body`, `__title`, `__text`, `__byline`, `__meta`, `__image`) are in the shared styles, at the sizes the standard states: the name 1.25rem and bold, the text 1rem, the small lines 0.875rem, the title margin 0.25rem. Why: Mentions, Budget, Pulse, Reach, Census, Jobs and Software each carried a copy, and the copies had drifted (a title size set in two apps and not in two others, two title margins, small lines at 0.9375rem).
- Add `vendor/marinos/audit-cards.py`: it lists an app's copies of the shared card rules and any card whose border, radius, background or shadow an app redraws (the Learn editor is left out, and `/* audit-cards: exempt (the reason) */` before a rule lets it stay). An app runs it with `--fail` in its check.
- The pinned Marin UI baseline moves from 1.41.0 to 1.42.0.

## 2.6.0 - 2026-11-25
- About and Updates are no longer in the default header. `standard-links` defaults to none, so the header holds only an app's own tabs (`<template data-navigation>`), and an app with none has no Menu button and no empty navigation. About, Updates, Security, Accessibility and Tech stay in every app's footer. An app that names `standard-links` keeps what it names. Why: the same five pages were reached from two places, and most apps' header was only About and Updates, so the header read as clutter next to the task.
- The MarinOS menu leaves out an app marked `"unlisted": true` in the catalog, and (Marin UI 1.41.0) opens as a wide horizontal panel on screens 1024px wide or more.
- Add `vendor/marinos/audit-h1.py`: it lists an app's CSS that sets the size of an h1 (an `h1` selector or a class used on an `<h1>`), so apps use the two sizes from Marin UI. An app runs it with `--fail` in its check.
- The pinned Marin UI baseline moves from 1.40.0 to 1.41.0: two h1 sizes (`--app-h1-app` and `--app-h1-page`), 4.5rem of room below the main content instead of 3rem, and the wide menu.

## 2.5.0 - 2026-11-25
- Add the steps layout. `nav[data-steps]` lists the steps of a workflow in the collapsible left column; the shell shows one step at a time, writes "Completed", "Current" or "Up next" under each step, sets `aria-current="step"`, ends every step with Previous and Next buttons (a step that writes its own `.steps-pager` keeps it), fills the "Step 2 of 6: Analyze" line and its progress bar, builds "On this page" from the current step's `.step-box` headings, follows the address and the Back button, moves focus to the step heading (also on Back and Forward), describes the heading by its position ("Step 2 of 6") so a step change is announced once, sets the page title to "App: Analyze (step 2 of 6)" while the steps are shown, and shows the column toggle once JavaScript runs. `window.marinSteps(nav)` starts a list added after load, and a `marin-step-change` event reports the change. Why: Marin Spec carried its own step code and styles, and the next step-by-step app would have copied them. Completed only means earlier than the current step, and nothing is saved. The rules are "Steps layout" in `docs/components.md`.
- Add `vendor/marinos/audit-steps.py`: it lists a hand-written step list, hand-written Previous and Next buttons and an app's own `aria-current="step"` code, and an app runs it with `--fail` in its check so the next step-by-step app uses the layout. On a narrow screen choosing a step closes the open step list. The pinned Marin UI baseline moves from 1.39.0 to 1.40.0, which adds the styles for the layout and a darker up-next bar. A hidden `.filter-toggle` now stays hidden. No component, attribute or path changed.

## 2.4.0 - 2026-11-24
- The pinned Marin UI baseline moves from 1.38.0 to 1.39.0. In Windows forced colors a checked checkbox or radio is now drawn with the browser's own control, so its state shows; before, every checked box in a filter column looked unchecked. Outside forced colors nothing changes. No component, attribute or path changed.

## 2.3.0 - 2026-11-24
- Add the report core, `window.marinReports`: `create`, `renderHtml`, `toText`, `toMarkdown`, `standaloneHtml`, `csvRows`, `toJson`, `parseJson`, `formatDate` and `pacificToday`. A report is plain data that every output is made from (docs/reports.md). A cell of a table's raw `values` can also carry a margin of error and a one-sided bound, which the CSV writes as columns of their own. The Marin UI baseline is unchanged.

## 2.2.0 - 2026-11-24
- Add the search-result helpers: `marinSearchWords(text)`, `marinSearchSnippet(text, words)` (a line of the text with the matched words in `mark.search-hit`, or `null`), `marinSearchRemember(href, words)` (call it when a result is pressed) and a highlighter that runs by itself on the page a result opens, marking the same words inside `[data-search-highlight]` (else `#start`, else `#main`). The words travel in `sessionStorage`, never in the address; they are read once and are ignored after two minutes or on another page. Escape clears the marks. Why: Marin Docs and the MarinOS home search each carried a copy of this code; every app's search can now show where the words are without writing it. The rules are "Search results that show where the words are" in Marin UI's `docs/components.md`.
- The pinned Marin UI baseline moves from 1.37.0 to 1.38.0, which adds `mark.search-hit` and `.search-snippet`. Fonts and icons are unchanged.

## 2.1.0 - 2026-11-20
- The filter column does the matching and the counting. `filters.json` names the record field each group looks at (`"field"`, a dot path; a list counts as each value) and the fields the search reads (`search.fields`, `search.match` of `"phrase"` or `"words"`). The column has `matchesRecord(record, {skip})`, `filter(records, {skip})` and `updateCounts(records, {extra, skip})`: OR inside a group, AND across groups, a date range on the record's date, a count beside every choice that leaves out its own group, and group totals that count each record once. A group with no `field` stays the app's own. Why: five apps each wrote about 15 to 20 lines of the same matching and counting. This is compatible: an app that keeps its own matching works unchanged.
- The pinned Marin UI baseline moves from 1.36.0 to 1.37.0.

## 2.0.0 - 2026-11-20
- **Breaking for every app that has a filter column.** An app now lists its filters in a `filters.json` and the shell draws the column; hand-written filter markup and the app's own code that builds it are removed in the same pull request that installs this release. Installing 2.0.0 without that change, or the change without 2.0.0, is not supported, and the app's check fails: `python3 vendor/marinos/audit-filter-column.py . --fail`. Why: the words, order, spacing, scrolling and accessibility of the filter column were copied into each app and had drifted; one owner keeps them the same.
- The shell draws the filter column from `filters.json` (`[data-filter-column]`, with the schema `filter-panel.schema.json` shipped beside the shell): the toggle, the "Filter" title, Reset, a "Search" field with no placeholder, and groups of checkboxes (collapsed, always showing, or nested), a radio choice, a drop-down or a date range. Every group shows its name, and nothing chosen reads "All" and the plural noun. Choices are kept in the address. Events and methods are in `docs/components.md`.
- Accessibility built in: search waits for a pause before it announces, Reset announces once and keeps focus, no option is ever disabled, a field tabbed into view stops below the pinned Filter title, Escape closes the open panel on a narrow screen and returns focus to its button, option rows are full-width click targets of at least 24 px, focus rings use system colors in forced-colors mode.
- `setResults(count)` and `[data-filter-results]` on the filter column: one polite "N results." message, "No results." with a Reset filters button, and "Filters reset. N results." after Reset. A filters file that will not load shows "Could not load the filters." with Retry, as an alert. A date range that ends before it starts is not applied and shows an alert.
- Filter column, from migrating Marin Learn: a `[data-filter-column]` added to the page later is drawn as it arrives, and `options.order: "data"` keeps the data file's order.
- Filter column, from migrating Marin Reach: a date range can name its own address parameters (`fromParam`, `toParam`), reads only real dates and turns a backwards range round; a group whose choices the app supplies stays hidden until it has some.
- Filter column additions from migrating Marin Mentions: optional `search`, `"address": false`, `"separator": ","` for older links, app-supplied options for nested groups, mixed-depth nesting, `setGroupCounts` and `setDisabled`.
- `options: {"app": true}` and `setOptions(groupId, [{value, label, count?}])`: a group whose choices the app works out or fetches itself (a live data feed, derived values) supplies them when it has them; what is chosen is kept. Why: Marin Jobs builds its pay bands and title groups from a live feed.
- `options.parentField`: a choice can be listed under another (a division under its department), as a separate indented checkbox.
- Add `audit-filter-column.py` to the release (`vendor/marinos/audit-filter-column.py` in an app). It lists a hand-written filter column and any `filters.json` that breaks the schema (placeholder, search label, title that starts with "Filter", "All" text that does not start with "All", a missing name, an id or address parameter used twice, an options file that is missing). It needs only Python. A panel that is not a filter, such as a list of steps, is marked `data-filter-column-exempt`.
- The pinned Marin UI baseline moves from 1.35.1 to 1.36.0. Fonts and icons are unchanged.

## 1.25.1 - 2026-11-17
- The Filter title and Reset button pinned at the top of the scrolling filter column sit on the page background, and no checkbox shows above them as the list scrolls.
- The pinned Marin UI baseline moves from 1.35.0 to 1.35.1. Fonts and icons are unchanged.

## 1.25.0 - 2026-11-17
- The filter column scrolls on its own on a wide screen (at most as tall as the window), with the Filter title and Reset button pinned at the top. Why: a long panel could only be scrolled by scrolling the whole page. Narrow screens are unchanged.
- More room between checkbox rows (0.6rem) and around filter group names in the filter column.
- The filter button is named "Filter" ("Filter, 3 active"), not "Filters", the same word as the panel title. `data-filter-label` still sets a different name.
- The pinned Marin UI baseline moves from 1.34.0 to 1.35.0. Fonts and icons are unchanged.

## 1.24.0 - 2026-11-03
- `[data-record-list]` takes `data-link-template`: each card's link built from the record's fields (`https://…/?engagement={id}`). Why: a Marin Docs Reach card opens that engagement's details in Marin Reach.
- Add the Dashboard section styles (`.org-dashboard`, `.org-dash`, `.org-dash__list`, `.org-dash__more`): one section per row, each set apart by a bottom border. Why: they were in Marin Docs' own stylesheet; a page's styles come from here.
- `[data-chart]` drawn from records takes `data-hide-empty`: with nothing to draw the chart is hidden instead of saying so. Why: a Marin Docs Dashboard shows an app's first chart above its list, and the list already says when it is empty.
- `[data-record-list]`, `[data-key-numbers]` and `[data-chart]`: `data-src` may name several files separated by spaces, with `data-unique` naming the field that makes a record the same record in more than one file. Why: a Marin Docs agency page shows the mentions of the agency and of its divisions together, as Marin Mentions does.
- `[data-record-list]` takes `data-empty-text`, said instead of "No … found." when a filter leaves nothing to draw. Why: a Marin Docs organization whose only mentions are social posts shows none, and should say why.
- `[data-record-list]` takes `data-columns` (2 or 3), the same as Marin UI 1.34.0.
- `[data-record-list]`, `[data-key-numbers]` and `[data-chart]` take `data-exclude` (`field=value`): records whose field equals the value are left out before anything is drawn or counted. Why: Marin Docs leaves social posts out of the Mentions it shows for a County organization.
- `[data-chart]` also draws amounts the page already holds (`data-inline`, `data-kind="columns"` or `"bars"`, `data-stacked`), the same as Marin UI 1.34.0. Why: Marin Docs shows the County budget as charts beside the tables, from the same figures. See "Charts" in `docs/components.md`.
- `[data-record-list]` takes `data-timeframe` (the date field): its status line says how far back the records go, for example "Showing 3 of 50 mentions (last week)." Why: Marin Docs shows the latest mentions, and a count alone does not say how old they are.
- `[data-chart]` with `data-inline` also draws `data-kind="pie"`: the first series as shares of a whole, with each slice and its share in the legend, and the amount and percentage in the tooltip. Why: Marin Docs shows a service area's spending as the share each department takes.
- Copy and Download menus name a downloaded file from the container's `data-file-name` when it is clicked, not when the page loaded, so a page whose content changes (a tab) can name the file for what it holds.
- `[data-record-list]` takes `data-group` (with `data-group-link`, `data-group-date`, `data-group-noun`): one card for each value of a field, with its count and the dates it spans, linking to a filtered page. Why: Marin Docs shows the campaigns an agency runs in Marin Reach, each linking to Reach filtered to that campaign.
- `[data-record-list]` no longer prints a plain count under its heading ("7 engagements."). The status line shows only what a person cannot see: "Showing 24 of 50 mentions" when the list is cut off, and the timeframe when `data-timeframe` is set. Why: the cards are there to count.

- Add the record list, key numbers and charts: `data-record-list`, `data-key-numbers` and `data-chart` draw another app's published JSON as that app's result cards, stat cards and chart cards, loading when first visible. They are the same components as Marin UI 1.34.0 (see "Record list", "Key numbers" and "Charts" in `docs/components.md`). Why: Marin Docs pages for County organizations show an app's records and statistics in tabs, without a copy of that app's code. Values are set as text, never as HTML; only http and https addresses become links or pictures. Also sub-tabs (`data-subtabs`, `data-subtab`), the same as Marin UI 1.34.0: panels inside a tab section, switched by the hash.
- The pinned Marin UI baseline moves from 1.33.0 to 1.34.0. Fonts and icons are unchanged.
- Add the test banner (`.app-test-banner`): a yellow strip below the header navigation that says the data shown is for test use only. An app or a section turns it on with `test: true` or `test_sections` in `marin.yml`. Why: Marin Docs marks its budget and capital pages as a design test.

## 1.23.0 - 2026-11-02

- The pinned Marin UI baseline moves from 1.31.0 to 1.33.0. A solid button (`.primary`, a form's submit button, the Next button of a step flow) is now Marin Blue (`#0777cf`) with white text in light mode, and the accent `#8fcaff` with dark text in dark mode. It was Pico's stock blue, which is not a brand color. Why: Pico's `:root:not([data-theme=dark])` rule outranks a plain `:root` rule and sets the fill through `--pico-primary-background`, which Marin UI did not override. Link and text colors are unchanged.
- An icon the shell draws on a solid button with `data-icon` or `data-icon-end` is 1rem and sits beside the words with a gap. Before, only `.action-button` sized it, so the arrow on a step flow's Next button came out huge unless the app sized it. Apps can remove their own rule for it.
- `<marin-app-feedback>` is a named landmark (`role="complementary"`, named by the link text). Why: the Feedback link sat outside every landmark, which axe reports as the "region" rule.

## 1.22.1 - 2026-10-29

- `marinContentFormats` keeps a `<br>` as a line break in the Markdown and text of a paragraph. It was collapsed into a space, so a block of lines separated by `<br>` came out as one long line. Headings, list items and table cells still turn a `<br>` into a space.
- Marin UI stays at 1.31.0.

## 1.22.0 - 2026-10-29

- Add `window.marinContentFormats(root, extraSkip)` and `window.marinFormatMenus(container, provider, { fileName, status })`, and the declarative `[data-formats-for]` container. Why: Copy and Download each offered different formats in different apps. They now offer Text, HTML and Markdown everywhere, built once. Docs' guide pages had their own converter and Marin Learn's notes build their own strings; both now use these.
- Add `window.marinWireMenus(container)` so an app that builds a `.menu` after the page loads can open and close it; `marinFormatMenus` calls it for the menus inside its container.
- The shell leaves `.doc-actions`, `.doc-updated`, `.heading-anchor`, `nav`, `script`, `style` and `[data-no-copy]` out of a page's formats.
- Marin UI stays at 1.31.0.

## 1.21.1 - 2026-10-29

- `audit-shared-helpers.py` skips third-party libraries: folders named `libs` or `lib` and files ending `.min.js`. Why: an app that bundles SheetJS or PapaParse listed a dozen "own" copy, download and file-reading places that are the library's code. A line, or the line above it, with a comment containing `marin-shared-helpers: allow` and a reason is skipped, for code that has a reason to do its own.

## 1.21.0 - 2026-10-28

- Add `window.marinCopyRich`, `marinCopyText`, `marinDownload`, `marinDecodeText`, `marinReadText`, `marinCleanText` and `marinUpload`, with the `.upload-panel` and `.upload-drop-overlay` styles. Why: apps each kept their own copy, download, file reading and upload code, and the same bugs reached the people using them: a copied heading carried the page's bold weight into a CMS as `<strong>`, Mentions' CSV had no byte-order mark, files saved from Excel showed "�" for apostrophes, and every upload read and sounded different.
- The shell's own `data-copy-value` and Share buttons use the same copy route. The old hidden-selection copy, which put the page's styles on the clipboard, is gone.
- Add `audit-shared-helpers.py` to the release (`vendor/marinos/audit-shared-helpers.py` in an app). It lists the places an app does its own copy, download, file reading or upload. It reports and does not fail unless `--fail` is given.
- Marin UI stays at 1.31.0.

## 1.20.0 - 2026-10-28

- The pinned Marin UI baseline moves from 1.30.0 to 1.31.0. The "On this page" list (`.toc`) is a bordered box with a ruled heading and stacked links, and the page content (`.content`) is a plain bordered box with no shadow. Why: Marin Docs guide pages and the Marin Learn notes reader showed two different looks for the same part of the page. An app that installs this release should delete its own `.toc` and `.content` shadow rules.
- A lone `.action-button` (one that is not inside an `.action-group`) now has a visible border, `--app-border`, and an accent border when pointed at. It was borderless until pointed at, so a text button such as Browse files, Copy text or Copy HTML looked like plain text. Buttons inside a group are unchanged: they share the group's border.

## 1.19.0 - 2026-10-27

- The pinned Marin UI baseline moves from 1.29.2 to 1.30.0, which defines the filter column's fields and filter groups: `.search-input-field` (the search box is a rounded rectangle, not Pico's pill), `.search-facet-group`, `.search-facet-list`, `.search-facet-count` and `.mm-facet-group`. Why: `marin-mentions` and `marin-docs` each kept a copy of these rules by eye, and the copies drifted. An app that installs this release should delete its own copies. Documented in Marin UI's "Filter column" section.

## 1.18.0 - 2026-10-23

- The pinned Marin UI baseline moves from 1.29.1 to 1.29.2, which adds contrast pairs for the new button kinds to its checker.
- Fix: text on the accent tint now uses `--app-accent-on-tint`. A pressed `.action-button` or `.chip-button` and a hovered button in an `.action-group` used plain `--app-accent`, which is 3.8:1 on the 14% tint and 4.2:1 on the 8% hover tint in light mode (minimum 4.5:1). A new test, `tests/test_contrast_tokens.py`, reads the rules so a plain accent cannot come back.
- The audit sees more: buttons an app builds in script (`createElement("button")` and then `.className`), content marked `data-button-kind="content"` or `"menu-item"`, and disclosures (`aria-expanded`); it skips listbox, tab and menu parts and ignores comments in script.
- `audit-buttons.py` now ships in the release: `vendor/marinos/audit-buttons.py` in every app that installs it. An app's check script runs it from there, so the audit always matches the installed shell and nothing needs copying by hand. Why: `marin-app-template` carried its own copy that had to be refreshed whenever the shell's changed.

## 1.17.3 - 2026-10-23

- A visually hidden form control (`input.visually-hidden`, and `select` and `textarea`) stays 1 px wide and tall. Pico's rule makes every input as wide as its row and at least 44 px tall, and it was more specific than `.visually-hidden`, so a hidden file input made the page scroll sideways: 33 px in Marin Magic, 317 px in Marin Zipper and 549 px in Marin Unzipper at a 1100 px window. Why: found by the new browser tests; WCAG 1.4.10 (reflow) expects no sideways scrolling for content that fits.

## 1.17.2 - 2026-10-23

- The narrow-screen "Menu" button the header builds is now a quiet button (a border, no fill) instead of Pico's solid secondary button, and the shell no longer gives it the `secondary` class. The look comes from Marin UI 1.29.1. Why: every other button in the apps is quiet unless it submits a form, and this one showed on every page of every app at phone width.

## 1.17.1 - 2026-10-23

- New `.chip-group`: a row of filter chips. Pico turns any `role="group"` into one joined, full-width control, which stretched the chips across the page and drew a focus ring around the whole row; `.chip-group` gives each chip its own size and a pill shape. Why: found when converting the Personnel Management Regulations filters in `marin-docs`.

## 1.17.0 - 2026-10-23

- The pinned Marin UI baseline moves from 1.28.1 to 1.29.0, which adds 35 Lucide icons. The shell bundles them with its six existing icons.
- Declarative icons: `data-icon="name"` draws a bundled icon before an element's content, `data-icon-end` after it, including elements added later. `window.MarinAppShell.icon(name)` returns the markup. Why: every app pasted its own copy of the same icon shapes; one source keeps them identical.
- New button kinds: `.tab-list` and `.tab-button`, `.chip-button`, `.sort-button`, `.dialog-actions`, `.is-danger`, and `.action-button.menu-toggle`. Why: tabs, filter chips, sortable headers, dialog buttons and menu buttons are not action buttons and each app was styling its own.
- New `scripts/audit-buttons.py` lists buttons that do not follow the standard in an app, with `--fail` for check scripts.

## 1.16.0 - 2026-10-22

- New `.action-group--spaced` modifier for `.action-group`: separate bordered buttons, 44 px square at minimum, with a 0.75rem gap. Why: a joined group sets small targets edge to edge, so a person with limited fine motor control or wide fingers can press the wrong one. Use it for pairs pressed often, such as Previous and Next. Joined groups are unchanged.

## 1.15.0 - 2026-10-22

- New action buttons. `.action-button` is the one look for a secondary button that does something other than submit a form (Copy, Link, CSV, RSS, Reset, PNG): no fill, muted text, a border on hover, an accent tint when pressed, like the `.copy-button` on a listing. It is icon-only: an SVG and no visible text, named by `aria-label` and `title`. Only a button that submits a form stays solid blue or dark. `.action-toolbar` holds a row of `.action-group` clusters (a bordered group, like a Bootstrap button toolbar) and hides a group whose buttons are all hidden. `.action-search` is a search field for the end of the row; its label is visually hidden and its wrapper is `role="search"`.
- `.search-panel-header` and `.search-panel-title`: the filter panel's visible name and its Reset button on one line. The panel is named by it with `aria-labelledby`.
- On screens up to 850 px the filter button now sits beside the first element of `.search-results` (the tab row) instead of on a row of its own, which removes a band of empty space. The open panel takes the full row below. Wide screens are unchanged.

## 1.14.0 - 2026-10-22

- The pinned Marin UI baseline moves from 1.27.0 to 1.28.1, and the shell takes the matching collapsible filter panel. A `button[data-filter-toggle]` at the top of a filter column (inside a `.search-layout`) hides and shows the panel named by its `aria-controls`. The shell draws the Lucide `panel-right-open` icon while the panel is open and `panel-left-open` while it is hidden, sets `aria-expanded`, `data-open` and `data-filters`, starts open on wide screens and closed up to 850 px, remembers a wide-screen choice per app and toggle in `localStorage`, names the button "Filters" plus ", N active" from `data-filter-active`, and fires a bubbling `marin-filters-change` event so an app can resize anything sized by the results. Hiding a panel never changes a filter. A page with no such button is unaffected. Why: `marin-reach` and `marin-mentions` each carried their own copy of this CSS and script; one owner means one fix. Documented in `docs/components.md`.
- The two icons are added to the shell's managed Lucide icons (`panel-left-open`, `panel-right-open`, now six), embedded from the vendored SVG files like the others. The installer now also installs them into each app's `vendor/icons/lucide/`.
- New `tests/browser_filter_panel.py` covers the behavior in the built shell.

## 1.13.0 - 2026-10-15

- The pinned Marin UI baseline moves from 1.25.0 to 1.27.0, and the shell takes the matching "On this page" behavior. A table of contents (`.docs-toc` or `.toc`) now works for every list on a page, not just the first, and the last section is marked when the reader reaches the bottom of the page. A list can set where its reading line sits with `data-on-this-page-line` (pixels from the top), which suits a page of short sections. A new `window.marinOnThisPage(nav)` lets an app that builds its sections with JavaScript start a list it adds after the page loads. Before, Marin Learn carried its own copy of this code. Marin UI's CSS had no change, so nothing looks different.

## 1.12.2 - 2026-10-14

- Loading messages in the Security, Accessibility, Tech and Updates sections now all say "Loading {app name}…", for example "Loading Marin Reach…", instead of "Loading security information…" and similar. They come from one helper, `window.MarinAppShell.loadingMessage()`, which apps can use for their own loading text so the wording is the same everywhere.

## 1.12.1 - 2026-10-14

- The pinned Marin UI baseline moves from 1.24.0 to 1.25.0. Marin UI now has the MarinOS banner colors that the shell carried as its own compatibility block in 1.12.0, so that block is removed. Computed styles were compared before and after across the demo page and a real app in light and dark mode, and are identical.

## 1.12.0 - 2026-10-14

- The MarinOS banner now has the same background and text colors as the footer in light and dark mode: a surface-colored bar with muted text and a line under it, instead of solid black with white text. The "MarinOS" menu button takes the bar's text color and turns accent blue on hover.
- Carried in the shell as a narrowly scoped compatibility addition. Marin UI stays pinned at 1.24.0; the same change ships upstream in Marin UI 1.25.0 and can be dropped here when the pinned baseline is refreshed.

## 1.11.1 - 2026-10-13

- The Security section links `security.txt` once (under "Report an issue") and the Accessibility section links the WCAG 2.2 standard once (under "Accessibility standard"). Both were linked twice in nearby text, which web accessibility scanners flag as a redundant link.
- `scripts/check.sh` warns, without failing, when a sibling `marin-ui` checkout has a newer `BRAND_VERSION` than the pinned `MARIN_UI_VERSION`, so the baseline does not fall behind unnoticed.

## 1.11.0 - 2026-10-13

- The pinned Marin UI baseline moves from 1.19.0 to 1.24.0.
- The shell no longer carries its own copies of fixes that Marin UI now contains: the score gauge (1.4.0), accent text on a tint (1.5.1), the lighter page background (1.6.0), the form control border (1.10.1), and the dark-mode Alpha badge (1.2.2). Computed styles were compared before and after across the demo page and a real app, in light and dark mode: light mode is identical, and the only dark-mode difference is the Beta badge, which now uses the lighter blue text Marin UI always intended (its override had been in the wrong place in the file and never applied). The dark-mode Alpha badge is unchanged.
- `docs/brand.md` explains how to add and later remove a compatibility block.
- The floating Feedback button now hides when the page is scrolled until the footer appears, so it no longer covers footer links (it hid the Updates link on narrow screens). On a page too short to scroll, it stays. It remains in the keyboard order and shows itself when focused.

## 1.10.1 - 2026-10-13

- Form control borders now reach 3:1 contrast in light and dark mode. Text inputs, date inputs, selects, checkboxes and radio buttons had a border of about 1.4:1 in light mode and 2.7:1 on a card in dark mode, below the 3:1 that WCAG 1.4.11 asks for the edge of a control. This adds Marin UI's new `--app-control-border` token (`#737d8c` light, `#7a8896` dark) and maps Pico's form border to it.
- `scripts/check.sh --browser` no longer stops on macOS's default bash when no font source is given.
- Carried in the shell as a narrowly scoped compatibility addition. Marin UI stays pinned at 1.19.0; the same fix ships upstream in Marin UI 1.23.0 and can be dropped here when the pinned baseline is refreshed.

## 1.10.0 - 2026-10-08

- Tech pages show license names as GitHub reports them ("MIT License", not "MIT"). `data/tech.json` carries a `licenseNames` map from SPDX id to name; an id with no known name is shown as it is.
- Marin App Shell and Marin UI have their own Tech details on MarinOS. In every app's Bundled components table, those two names link to them.
- A hash that names an element inside a tab section (for example `#tech-marin-ui`) now opens that section and scrolls to the element. Before, any hash that was not a section name showed the first section.
- New optional `data-tech-heading-level` on a Tech block sets its top heading level (default 3), so MarinOS can nest several apps' details on one page.

## 1.9.0 - 2026-10-08

- The Tech section now has a **Services used** part, between the software bill of materials and AI. It lists the outside services an app uses, what each is for, whether the visitor's browser or only the build calls it, and whether it receives visitor data. The list is declared in the app's own `marin.yml` (`services:`) and read from MarinOS's `data/tech.json`.
- `services: none` shows "This application does not use outside services of its own." A missing declaration shows "Not documented" and is never treated as none. The shared calls every app makes (MarinOS data files and GitHub's public API for recent changes) are described once, in a note.

## 1.8.0 - 2026-10-07

- New standard **Tech** section and footer link, between Accessibility and Updates. It reads MarinOS's shared `data/tech.json` (by catalog id) and shows the app's languages, dependencies and bundled components, software bill of materials (a link to the stored SPDX file), and whether it uses AI as part of the deployed service.
- Missing or failed data is shown as "Not available", "Not documented" or "Unable to retrieve", never as zero, "No" or "none". A missing AI declaration is never shown as No.
- New optional `<template data-tech>` for app-specific context. Tech is now part of the required footer set.

## 1.7.0 - 2026-10-06

- The Security section's "who is this for" line now comes from `project.audience` in the app's own `marin.yml` (staff, public, or developers) instead of a hand-written string in `security.json`, so it can't drift from the manifest. It reads "Built for: County staff" and so on. If `marin.yml` can't be read it falls back to the security profile's label. `publicSecurity.profile` is no longer shown.

## 1.6.0 - 2026-10-06

- Every `[role="tablist"]` now gets the ARIA tabs keyboard pattern with no per-app JavaScript: one tab in the Tab order at a time (the selected one, or the first), Left/Right (Up/Down for `aria-orientation="vertical"`) with wrap, Home/End, and selection on focus. An app that handles those keys itself calls `preventDefault()` and the shared handler stands down. Apps no longer need their own copy.
- Lighten the light-mode page background (`--app-bg-soft`) from `#f6f7f8` to `#fdfdfe` so accent links directly on it reach 4.54:1 (were 4.30:1). Dark mode is unchanged. Carried as a compatibility override like the 1.5.1 fix.
- Includes the 1.5.1 contrast fix below.
- `scripts/check.sh` also runs Marin UI's `check-contrast.js` against `dist/marinos.css` (both themes) when a `marin-ui` checkout sits next to this repo.

## 1.5.1 - 2026-10-06

- Fix low-contrast accent text on accent-tinted backgrounds: the current header-nav link and hover, hovered or focused menu items, the hovered Updates "Copy" button, and the current topic filter were about 3.6-4.2:1 in light mode (AA needs 4.5:1). They now use a darker blue in light mode (6.2:1 or better) and are unchanged in dark mode.
- Carried in the shell as a narrowly scoped compatibility addition. Marin UI stays pinned at 1.19.0; the same fix ships upstream in Marin UI 1.22.0 and can be dropped here when the pinned baseline is refreshed.

## 1.5.0 - 2026-10-05

- Require the standard About, Security, Accessibility, and Updates footer links for every MarinOS application; legacy `links` ordering is retained but can no longer omit a required destination.
- Add `<template data-footer-links>` for app-specific footer links. Valid top-level anchors are prepended to the required standard set, with duplicate destinations suppressed.
- Add the `hide-platform-link` boolean attribute so platform-level applications such as the MarinOS home app can omit the separate bottom MarinOS link while keeping the local app name and required information links.
- Keep the default footer markup and platform link unchanged for existing applications that do not opt into the new footer capabilities.

## 1.4.0 - 2026-10-05

- The Accessibility section's score now shows as a gauge (a ring with the number inside and the band word beside it): good 90-100 green, needs improvement 50-89 orange, poor 0-49 red, matching Lighthouse. Color is never the only signal; the number and band word are always printed, and the colors keep 4.5:1 contrast in light and dark.
- A "Lighthouse results" link beside the score opens PageSpeed Insights' own report for the tested address (a live re-run, so it can differ slightly from the stored score).
- The `.app-score` styles are carried in the shell as a narrowly scoped compatibility addition. Marin UI stays pinned at 1.19.0; the same styles ship upstream in Marin UI 1.21.0 and can be dropped here when the pinned baseline is refreshed.

## 1.3.0 - 2026-10-05

- The standard Accessibility section in `<marin-app-info>` now shows the app's Google Lighthouse accessibility score, read live from MarinOS's shared `data/lighthouse.json` by catalog id (`app-id` on `<marin-app-info>` or `<marin-app-header>`, `<body data-app-id>`, or URL matching).
- The section states that the app targets WCAG 2.2 Level AA, explains that the score is automated testing and not WCAG conformance, and links to report an accessibility issue.
- A failed scan keeps showing the last successful score with its date, an old score is marked out of date, and an app with no score says so. A failure is never shown as a low score.
- New optional `app-id` attribute on `<marin-app-info>`. Apps that provide their own `<template data-accessibility>` keep that text, shown after the standard line.
- The old default text for this section is replaced.

## 1.2.2 - 2026-10-05

- Improve dark-mode Alpha status badges in App Shell with the County gold background and black text, providing stronger contrast while leaving Beta and Live unchanged.
- Keep Marin UI 1.19.0 pinned unchanged; this is a narrowly scoped App Shell compatibility override that can be removed when the shared UI baseline adopts the same treatment.
- Add static and rendered browser coverage for the dark-mode Alpha treatment.

## 1.2.1 - 2026-10-05

- Read recognized `alpha`, `beta`, and `live` maturity status from the consuming app's local `marin.yml` `project.status` and render the shared status badge beside `.app-title`.
- Keep catalog matching as the compatibility fallback when the local manifest is unavailable or has no recognized maturity value; catalog-backed MarinOS menu badges are unchanged.
- Keep the application-name home link and status-guidance link separate, and add browser coverage for both manifest-backed and catalog-fallback header badges.
- The deferred Alpha dark-mode contrast adjustment is not included.

## 1.2.0 - 2026-10-05

- Import the reviewed Marin UI 1.19.0 baseline, including the shared Alpha/Beta/Live app-status presentation.
- Render catalog-backed app maturity badges in the MarinOS menu and beside the current application's name, with optional `app-id` matching for local development and URL matching as the production fallback.
- Render the MarinOS banner's default Alpha marker with the shared status-badge component while preserving arbitrary legacy `label` values as the existing superscript fallback.
- Change the generated header identity so only the `.app-title` application name links to `./`; the icon, subtitle, and adjacent status badge are not part of the home link.
- Bump the catalog cache shape to v3 and extend browser/static validation for status rendering and the updated header identity.

## 1.1.3 - 2026-10-05

- Default missing SVG stroke widths to 4 for legacy 48x48 viewBoxes; retain 2 for canonical 24x24 Lucide icons. Apply this to header templates, initial app icons, and catalog-rendered icons without changing their geometry.
- Preserve explicit SVG stroke widths and add the matching CSS fallback for late-inserted legacy icons with the canonical `viewBox="0 0 48 48"` spelling.
- Add source/distribution unit tests and rendered browser regressions for both coordinate systems, explicit widths, catalog sanitization, and late-inserted icons.
- Make the separate HTTP browser test read the current release version rather than hard-coding 1.1.0.
- Keep the public component API, installer transaction behavior, and font/icon assets unchanged. The deferred TOC/layout-timing change is not included.

## 1.1.2 - 2026-10-02

- Fix the shared cross-app menu's fallback app list: `FALLBACK_APPS` said `MarinMagic` and `MarinDocs`, squashed CamelCase that didn't match those apps' real display name (`Marin Magic`, `Marin Docs`, as shown everywhere else — MarinOS's own catalog, their own headers and titles). No other change.

## 1.1.1 - 2026-10-02

- Update the installer to keep `marin.yml` `platform.shell` synchronized with the installed shell version.
- Include `marin.yml` in installer validation and rollback.
- Add conservative manifest editing that preserves unrelated YAML content and refuses unsupported structures rather than rewriting them.
- Extend installer regression tests for manifest updates, rollback, concurrent edits, and version verification.

## 1.1.0 - 2026-10-02

- Replace the copied brand CSS source with a hash-pinned Marin UI 1.18.0 input, named compatibility adapters, and a small shell-only stylesheet.
- Remove `local()` font preferences, enforce body/UI versus heading roles, and automatically synchronize the locked Jost/Open Sans fonts and supplied Open Sans license into standard app paths during installation.
- Generate shell-owned icon constants from vendored Lucide SVGs, remove incompatible CSS stroke overrides, and synchronize the four shell icons/license without deleting app-specific icons.
- Make the identity home anchor the title flex row and restore outer padding lost when Pico's direct-child header/footer selectors stopped matching custom-element hosts.
- Keep component API and `./` home navigation; retain initial legacy icon attribute compatibility without redrawing custom app shapes.
- Add pinned-input provenance, deterministic build verification, staged multi-path installation with rollback, brand/rendered-font tests, and a separate HTTP integration check.
- Normalize the demo's header/favicon/local catalog to the same Lucide layout-grid; provide a catalog fragment for separate upstream review.

## 1.0.1 — 2026-10-01

### Changed

- Made the application identity in `marin-app-header` a home link to `./`, so selecting the app identity returns the application to its default on-load route.
- Preserved the existing header layout and visible keyboard focus treatment for the new link.

## 1.0.0 — 2026-09-29

Initial runtime-shell release.

### Added

- Locally vendored `dist/` package with deterministic manifest and checksums.
- Native light-DOM components for the MarinOS banner, application header, standard information sections, footer, and Feedback control.
- Shared Marin UI 1.18.0 and Pico CSS bundle.
- Standard About, Security, Accessibility, and Updates framework.
- Existing MarinOS menu, routing, Updates, Security, copy, share, table, and documentation utilities.
- Atomic installer for consuming applications.
- Migration, integration, component, and semantic-versioning documentation.
- Automated static validation and Chromium smoke testing.
