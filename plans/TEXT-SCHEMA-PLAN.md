# Text schema plan

Status: steps 1 to 3 built (step 3 on 2026-12-18: App Shell 3.20.0, Marin UI 2.9.0). Step 4 (Small apps) is next.

Move the words people see out of page markup and scripts and into schema-checked files, so MarinOS stays a product built from data, not a set of hand-typed pages.

## Goal

- Every word a person sees in an app comes from one of four places: the shell's word list, the app's word list, the app's data, or a schema file the shell already draws from (home, cards, filters, search).
- Page markup and scripts hold keys, not sentences.
- An audit stops new hardcoded text from coming back.
- Documentation and content that is not a fit for a schema stays as written text.

## What the review found (2026-12-17)

Visible words in each app's `index.html` (outside generated blocks), and sentence-like strings in its own scripts:

| Repo | Words in the page | Strings in scripts |
|---|---|---|
| marin-app-shell | 251 | 259 |
| marin-learn | 327 | 366 |
| marin-links | 458 | 310 |
| marin-csv | 367 | 273 |
| marin-mentions | 129 | 187 |
| marin-ui | 423 | 88 |
| marin-qr | 187 | 72 |
| marin-meeting-meter | 301 | 55 |
| marin-census | 82 | 41 |
| marin-zipper | 296 | 38 |
| marin-jobs | 47 | 38 |
| marin-os | 1,204 | 27 |
| marin-anonymizer | 128 | 40 (most are the sample-name list, which is data) |
| marin-magic | 107 | 12 |
| marin-docs, marin-pulse, marin-software, marin-emergency, marin-chat, marin-brand, marin-app-template | under 85 | under 10 |
| marin-budget | on hold, not counted in this plan | |

What is already schema-driven: home cards (`home.json`), cards (`card.schema.json`), the filter column (`filters.json`), search (`search-sources.json`), the app name and description (`marin.yml`), the MarinOS catalog cards, Learn courses, Docs guides, and Pulse's organization pages.

What is still typed by hand:

- **The shell's own words.** About 260 status lines, error lines, button names and labels sit in `src/marinos.js`. Two small tables already exist (`UPLOAD_MESSAGES`, `ACTION_MESSAGES`); the rest are inline. The same line is spelled two ways in places ("Sorted by name, A to Z." and "Sorted by Name, A to Z.").
- **Words every app repeats.** Each app writes its own no-JavaScript line and loading line, and they differ ("JavaScript is required to…", "Turn on JavaScript to use…").
- **Tool screens.** CSV, Links, QR, Zipper, Meeting Meter, Magic and Anonymizer type their headings, field labels, help lines, buttons and error lines into the page and script.
- **Tabs.** Links, Magic, Zipper and MarinOS write tab lists by hand.
- **Build scripts.** Pulse's page builder holds labels such as "Mentions over time", "Top sources", "Identifiers" and the source sentence in code.
- **MarinOS's own pages.** Status, Tech and other sections hold long runs of text in `index.html`.

## The rule

A word a person sees lives in a schema-checked file, never in page markup, a script or a build script, unless it is exempt.

Where each kind of text goes:

| Kind of text | Where it lives | Example |
|---|---|---|
| Same in every app | Shell word list (`marin-app-shell/src/text.json`) | "Filters reset.", "Loading {app}…", no-JavaScript line, Share menu words |
| One app's screens | App word list (`text.json` next to the page) | "Upload", "Browse files", "Total staff attendees" |
| Parts the shell draws | The part's own schema file | `home.json`, `filters.json`, `search-sources.json`, `tabs.json`, `form.json` |
| Facts about things | App data or marin-data | department names, aliases, notes the owner asked for |
| App name, description, owner | `marin.yml` | as today |

Exempt (stays as written text):

- Documentation: README, `docs/`, plans, CHANGELOG, standards and skills.
- Content that is itself the product (Docs guides, SOPs, PMRs, Learn course pages, the marin-ui component samples) is outside this plan's audit for now. The direction is still schema-first wherever it is practical: see "Direction for content" below.
- Messages only a developer sees (thrown errors that never reach the screen, console lines).
- Text inside a third-party file format the app produces (a CSV header the user typed, a QR payload).
- A single line marked `text-audit: allow` with a reason, as the other audits do.

## How it works

### Direction for content

Content that is itself the product should be schema-first whenever practical. This is a direction, not code in this plan.

- Many already lean this way: Docs guides (`guide.schema.json`), Learn courses (`marin-learn-v1.schema.json`), SOPs (JSON-LD), PMRs (the Policy Knowledge Model), Pulse pages (marin-data).
- New content types start from a schema and a generator, not hand-written pages.
- When content is changed, prefer moving a repeated part (a step, a role, a decision, a contact) into structured data over editing prose.
- The standards page `product-design/schema-first.md` states this direction; the code work for each content type gets its own plan later.

### Word lists

- `marin-ui/schemas/text.schema.json` checks both word lists. Each entry is a key (`upload.heading`) and a string. Strings may hold named slots (`{app}`, `{count}`) and plural forms (`one`, `other`). Each entry can carry a short note for writers.
- The schema enforces the content rules it can: no period on labels and buttons, no "view" in a label, "Marin County" not "County of Marin", sentence case, no emoji.
- Keys are grouped by where they show: `page`, `tabs`, `form`, `status`, `error`, `empty`.
- An app's `text.json` may override a shell key only where the schema allows it (for example the app's noun in "No {things}."). It cannot change shell wording.
- **No-JavaScript and loading lines.** The shell gives every app one standard line for each ("Loading {app}…"). An app whose people need more can add a second line under it (`page.noscriptMore`, `page.loadingMore`), such as what the tool needs or how long a large file takes. It adds to the standard line and never replaces it.

### Other languages (Spanish first)

- Each word list has a `lang` (`text.json` is English). A translation is a sibling file with the same keys (`text.es.json`).
- `build-text.py --check` fails when a translation has a key the English file lacks, or misses one, and lists keys whose English changed since the translation was made.
- Slots and plural forms follow each language's rules (Spanish has its own plural forms).
- The shell picks the language from a choice the person makes, kept in the address and in `localStorage`, and sets `<html lang>`. Pages built without JavaScript ship in English, with Spanish pages written by the build when an app turns Spanish on.
- Data and content (department names, guides, courses) are not translated by this plan.

### Words in the page, without JavaScript

- Markup marks a place with a key: `<h2 data-text="upload.heading"></h2>`.
- `build-text.py` (new, in the shell's scripts) fills those places from the word lists when the app builds, the same way `build-home.py` writes the home cards. The words are in the HTML, so the page still reads without JavaScript and paints fast.
- `build-text.py --check` fails when a filled place is out of date. `scripts/check.sh` runs it.

### Words from scripts

- `build-text.py` also writes the word lists into the page once, as `<script type="application/json" id="marin-text">`. No extra download.
- `marinText(key, values)` reads from it, fills slots and picks the plural form. Unknown keys throw in tests and show the key in a page, so a gap is easy to see.
- The shell moves its own 260 strings to `src/text.json` and calls `marinText`. `UPLOAD_MESSAGES` and `ACTION_MESSAGES` fold into it.

### Parts the shell draws

Two new schema-driven parts, following the home, card, filter and search pattern:

- **Tabs** (`tabs.json`, `tabs.schema.json`): the tab names and order. The shell draws the tab list; the app keeps one panel per tab. Covers Links, Magic, Zipper, MarinOS and Pulse's organization pages.
- **Forms** (`form.json`, `form.schema.json`): fields, labels, help lines, required marks, limits and choices. The shell draws the fields with the right labels, hints, error lines and 24px targets. Covers Meeting Meter, QR, Links, Zipper and Anonymizer. Screens that are not forms (the CSV grid, a canvas, a drop zone) keep their markup and take their words from `text.json`.

### Build scripts

- Generators (Pulse's organization pages, MarinOS cards, Docs builders) read labels from the app's `text.json` instead of holding them in code.

### Audit

- `audit-text.py` (new, in the shell's scripts) lists visible text in page markup outside generated blocks, sentence-like strings in app scripts and build scripts, and `data-text` keys that are missing from the word lists.
- Each app starts with a `text-baseline.json` of what it has today. The audit fails on anything new, and on a baseline entry that has been fixed but not removed, so the count only goes down.
- When an app reaches zero, its baseline file is deleted and the audit runs strict.
- `sweep-apps.py` adds the count per app.

## Shared layers to update

Same session as the shell work (fold into shared layers):

- **marin-ui**: `schemas/text.schema.json`, `schemas/tabs.schema.json`, `schemas/form.schema.json`; a "Text" section in `docs/components.md` (keys, slots, plurals, where each kind of text goes); the Tabs and Forms sections point at their schemas.
- **marin-app-shell**: `src/text.json`, `marinText`, the tab and form renderers, `build-text.py`, `audit-text.py`, `sweep-apps.py` count, `docs/components.md` and `docs/migration.md`.
- **marin-app-template**: a starter `text.json` with the standard keys, `data-text` in `index.html` in place of typed text (no-JavaScript line, loading line), `build-text.py --check` and `audit-text.py --fail` in `scripts/check.sh`, and a note in `docs/development.md`.
- **marin-digital-standards**: `content-design/interface-writing.md` gets "Where words live" (the table above and the exempt list); a new `product-design/schema-first.md` says the rule, why it matters (one place to change wording, review in one file, no drift, ready for other languages), and when a screen is exempt.
- **marin-skills**:
  - `marin-app-builder`: a "Text" bullet beside Cards, Search and Home page: never type visible text into markup or scripts; write `text.json`, `tabs.json`, `form.json`; run `build-text.py` and `audit-text.py`.
  - `app-maintainer`: when changing wording, edit the word list, never the page; run the build.
  - `marin-new-project` and `marin-spec`: the spec lists the app's screens as keys and fields, so the build starts from the word list.
  - `content-design`, `plain-language-review`, `inclusive-language-review`, `content-audit`: review an app by reading its `text.json` and schema files, not by scraping pages.
  - `multilingual-content-skill`: note that word lists are the path to other languages (not in scope now).
  - `quality-assurance-skill`: add `audit-text.py` to the check list.

## Build order

Sessions are bundled so each one touches a set of repos once, with one commit per repo.

1. **Foundations.** marin-ui schemas (text, tabs, forms); shell `text.json`, `marinText`, `build-text.py`, `audit-text.py`, tab renderer; move all shell strings and fix the drift; template, standards and skills updates. Shell minor release. Forms renderer waits for step 3.
   - Built: Marin UI 2.7.0 (`text`, `tabs` and a draft `form` schema, `check-text.py`), App Shell 3.18.0 (about 370 shell entries in `src/text.json`, `marinText`, `marinTextFill`, `marinTabSelect`, `build-text.py`, `audit-text.py`, `sweep-apps.py` count, `tests/browser_text.py`). The shell's demo page has a 48-entry baseline.
   - Choices made while building: keys have a seventh group, `action`, for buttons and menu items, so the no-period rule can apply to them; `tabs.json` names text keys, not words, so tab names are translated with the rest; the shell fills any `data-text` place still empty when a page loads; a translation entry keeps the English fingerprint in `"from"`.
   - Drift fixed: "Couldn't load …" for every load failure, "Try again" for every retry, "Marin County" in About and Accessibility, and the "Sorted by Name" comment.
2. **Pilot: Zipper.** Small, has tabs and a drop zone. Moves page and script text to `text.json` and tabs to `tabs.json`, reaches zero. Fix anything the pilot shows in the shared layers in the same session.
   - Built: Marin Zipper on App Shell 3.19.1 with about 150 entries in `text.json`, its two tabs in `tabs.json`, and no baseline (it went straight to zero). Its Node test reads the word lists, so a missing key fails it.
   - What the pilot showed, now in the shared layers: an app's Node tests had no `marinText` (the shell ships `text-core.js`); the audit listed `.includes("Files")` and a `DOMException` message (both left out now); a `data-text` place holds words only, so code, a line break or a required mark gets its own element and help text names a button without bold; an app with state per tab listens for `marin-tab`; the word list schema fails "..." and "cancelled" (Marin UI 2.8.1).
   - Drift fixed in Zipper: "Last Name" and "Date of Birth" are "Last name" and "Date of birth" everywhere, "Could not" is "Couldn't", "cancelled" is "canceled", "..." is "…", "1 bytes" is "1 byte", and the no-JavaScript line is the standard one.
3. **Forms.** Shell form renderer plus `form.schema.json` finished from what Meeting Meter and QR need; move both apps. Shell minor release.
   - Built: Marin UI 2.9.0 (`form.schema.json` 1.0.0: groups of fields, 13 field types, help, `more`, placeholder, required, an error line, a starting value, limits, file types, slider end words and choices; shared field styles for the info button, radio boxes, a checkbox and slider ends), App Shell 3.20.0 (`build-text.py` draws `generated form` groups, `marinFieldError`, the info button's panel, `form.required` and `action.moreAbout`, `data-text-item`, and `marinText` fills `{app}` by itself). Meeting Meter (about 200 entries, four field groups) and Marin QR (about 120 entries, three field groups) are at zero with no baseline.
   - Choices made while building: fields are drawn when the page is built, like tabs, so they work with no script; a field group sits inside the page's own `<form>`, which keeps its own layout; rows a script adds and removes stay in the script with `marinText` words; the "More about" info button is a shared field part, replacing Meeting Meter's own toggle; a required field says "required" (the shell's word) in place of QR's star; QR's color field stays as markup with keys because it is behind a feature flag.
   - What the move showed, now in the shared layers: the audit missed sentences holding "https:" or "#", and missed a helper named `setFieldError` (both fixed); the audit did not read `item` on `<marin-actions>` (now `data-text-item`); `audit-shared-helpers.py` read generated file fields as hand-built ones; the template's browser-test fixture dropped the word list with the scripts (template 2.0.53 keeps it); Meeting Meter's hidden file input was a second, invisible tab stop (now `tabindex="-1"`, as the forms standard says).
   - Drift fixed: "County of Marin" is "Marin County", "Simple Estimate Mode" and "Meeting participants & staff level" are sentence case, "Retry" is "Try again", "Could not" and "Unable to" are "Couldn't", "..." is "…", QR's image help says "Use a PNG, JPG, or WebP file."
4. **Small apps.** Anonymizer, Chat, Docs (screens only, not guides), Emergency, Jobs, Software, Census, Magic, Brand, Pulse (including its page builder). One PR per repo.
5. **Large tools.** Links, CSV. Baselines first, then move in parts; each part ships on its own.
6. **Content apps.** Learn (screens only, not course content), Mentions, MarinOS (its own pages and tabs).
7. **Strict.** Delete every baseline file, make `audit-text.py --fail` strict in the template and every app, final sweep across all repos for the old strings.
8. **Spanish.** Translate the shell word list and one pilot app's word list, with review by a Spanish speaker, then add a language choice to the shell. Other apps follow one at a time.

## When the plan is done

The new norms move into the shared layers as each step lands, not at the end: marin-skills (`marin-app-builder`, `app-maintainer`, `marin-spec`, `marin-new-project`, content and QA skills) and marin-digital-standards (`interface-writing.md`, `schema-first.md`). The last step checks that everything people still need is in those files, the shell's `docs/`, and the template, then deletes this plan (per `product-design/plans.md`).

Marin Budget waits until it comes off hold; add this work to `marin-budget/plans/BUDGET-OFF-HOLD-PLAN.md` in step 1.

## Checks for each step

- `build-text.py --check` and `audit-text.py --fail` pass.
- Pages read the same before and after (compare the text of each page before and after the move; only fixed drift may change).
- axe-core with wcag2a, wcag2aa, wcag21a, wcag21aa and wcag22aa on every state touched, light and dark: zero violations. Keyboard, focus, 24px targets, 320px and 200% zoom, text spacing, high contrast, labels and status lines, for the new tab and form renderers above all.
- No new library or package.

## Decisions

- 2026-12-17: the plan lives in marin-app-shell; its norms move into marin-skills and marin-digital-standards as each step lands.
- 2026-12-17: forms are in scope (step 3).
- 2026-12-17: one standard no-JavaScript line and loading line from the shell; an app may add an explaining line under them.
- 2026-12-17: word lists support other languages, Spanish first (step 8).
- 2026-12-17: content that is itself the product is schema-first wherever practical, as a direction; code for it comes in later plans.
- 2026-12-18: forms are drawn at build time like tabs; a required field says "required", not a star; the info button is shared.

## Open questions

1. Who translates and reviews the Spanish word lists in step 8?
2. Which app is the Spanish pilot?
