# Component reference

All components render into light DOM. Load `marinos.js` with `defer` and place components in the initial document. Version 1 does not automatically initialize components inserted after the shell-ready event.

## `marin-os-banner`

Renders the MarinOS banner, menu button, local fallback links, and catalog refresh behavior.

```html
<marin-os-banner></marin-os-banner>
```

Optional attributes:

| Attribute | Default | Purpose |
| --- | --- | --- |
| `label` | `ALPHA` | MarinOS release marker. `alpha`, `beta`, or `live` uses the shared status badge; another non-empty value retains the legacy superscript treatment. |
| `catalog-url` | MarinOS `catalog.json` | Catalog source used to refresh the menu. |
| `browse-url` | MarinOS home | Destination for “Browse all in MarinOS.” |

The shell keeps bundled fallback links when the catalog request fails or is unavailable.
Recognized catalog `status` values (`alpha`, `beta`, `live`) render as `.app-status`
badges beside application names. Unknown or missing values render no badge.

## `marin-app-header`

Renders the semantic application header, app identity, mobile menu control, and top navigation.

Only the application name links to `./`; the icon and description remain plain content. This keeps the home navigation clear while allowing the adjacent maturity-status badge to link independently to MarinOS status guidance.

```html
<marin-app-header
  app-name="Marin Unzipper"
  app-description="Decrypt and decompress ZIP files locally in your browser."
></marin-app-header>
```

Attributes:

| Attribute | Required | Default | Purpose |
| --- | --- | --- | --- |
| `app-name` | Yes | `Application` | Visible H1 and application identity. |
| `app-id` | No | None | Stable MarinOS catalog ID used to match the current app locally. Production falls back to URL matching. |
| `app-description` | No | None | Subtitle below the app name. Left out on a phone (720px and under), where the header is one short row: a 32px icon, the name and the Menu button (App Shell 3.17.0 and later). |
| `standard-links` | No | none | Space- or comma-separated standard links to include in the top navigation. The default is none: the header holds only the app's own tabs (a `<template data-navigation>` of links), and About, Updates, Security, Accessibility and Tech are in the footer of every app. With no links the shell draws no Menu button and hides the empty navigation (App Shell 2.6.0 and later). |
| `title-heading` | No | `true` | `false` draws the app name as plain text (a `p`, the same look and still the link home) instead of the page's h1. Use it on a page below the home page that has its own title, so that title is the one h1 (App Shell 2.9.0 and later). |
| `navigation-label` | No | `Application navigation` | Accessible label for the navigation landmark. |
| `menu-label` | No | `Menu` | Mobile menu-button label. |

### Custom icon

Provide an inert template. The shell clones it into the icon container. Copy the complete SVG from the app's vendored Lucide file, including presentation attributes. Reuse that exact geometry in the favicon and MarinOS catalog entry.

```html
<marin-app-header app-name="Example" app-description="Example description.">
  <template data-icon>
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect width="7" height="7" x="3" y="3" rx="1"/><rect width="7" height="7" x="14" y="3" rx="1"/><rect width="7" height="7" x="14" y="14" rx="1"/><rect width="7" height="7" x="3" y="14" rx="1"/></svg>
  </template>
</marin-app-header>
```

The rendered identity layout is `.app-identity > .app-title-row`, with the icon and
title-copy as direct children. Inside the H1, `.app-title__link[href="./"]` is the
application home link. When the app's local `marin.yml` has a recognized
`project.status` (`alpha`, `beta`, or `live`), the shell appends
`.app-status.app-title__status` beside that link and points it to MarinOS `#status`
guidance.

The local manifest is authoritative for the header badge. If it is unavailable or
contains no recognized maturity value, the shell retains the 1.2.0 catalog-matching
behavior as a compatibility fallback. `app-id` is optional but recommended for local
testing of that fallback, where a localhost URL cannot match the deployed catalog URL.

Missing icon templates fall back to the bundled Lucide `layout-grid`. Older
1.0.x templates that omit root presentation attributes receive defaults, but
app-specific icon validation remains the app's responsibility.

Since 1.1.3, a missing root `stroke-width` defaults to `4` for a 48x48 viewBox
and `2` otherwise. The shell never overwrites an explicit root stroke width or
changes the icon's viewBox or path geometry. The same defaults apply to catalog
icons. This is legacy compatibility, not a change to the canonical 24x24 Lucide
standard. See [Icon stroke compatibility](icon-compatibility.md) for upgrade,
late-inserted SVG, and testing details.

### Additional navigation links

Additional links are placed before the standard links. Duplicate `href` values are removed.

```html
<marin-app-header app-name="Example">
  <template data-navigation>
    <a href="#help">Help</a>
  </template>
</marin-app-header>
```

Use application navigation sparingly. The standard top navigation remains About and Updates unless explicitly changed.

## `marin-app-info`

Generates the standard information sections and their required attributes for shell routing, Updates loading, and Security rendering.

```html
<marin-app-info
  app-name="Marin Unzipper"
  repo="marin-unzipper"
  security-src="security.json"
></marin-app-info>
```

Attributes:

| Attribute | Required | Default | Purpose |
| --- | --- | --- | --- |
| `app-name` | Recommended | `This application` | Used in standard explanatory text and Updates labels. |
| `repo` | Required for Updates | None | GitHub repository name or `owner/repo`. |
| `app-id` | No | From `<marin-app-header app-id>`, `<body data-app-id>`, or URL match | MarinOS catalog ID used to find this app's Lighthouse accessibility score in the shared `lighthouse/lighthouse.json` at the data address. |
| `security-src` | No | `security.json` | Same-origin security configuration path. |
| `sections` | No | `about security accessibility updates` | Standard sections to generate, in order. |
| `security-standard-url` | No | MarinOS security standard | Security-standard link. |
| `security-contact-url` | No | `.well-known/security.txt` | Vulnerability reporting link. |

A page below the home page sets `data-app-root` on `<body>` (`../` one folder down, `../../` two). The shell reads the app's `marin.yml` (the status badge and the audience on the Security tab) from there, not from the page's own folder, where there is none. The app name in the header links to that root too (App Shell 2.16.0 and later), so a page below the home page needs no script of its own to link home. Without it the shell looks for `marin.yml` next to the page, and the app name links to `./`, which only works on the home page.

An app runs `python3 vendor/marinos/audit-header.py . --fail` in its own check. It lists a page with no `<marin-app-header>`, a hand-built header, breadcrumb or banner (`site-header`, `header-inner`, `breadcrumb-nav`, `docs-brand-icon`, `marinos-banner`), a page below the home page with no `data-app-root` on `<body>`, and a line of the app's own code (generators in `scripts/`, its JavaScript, Python and CSS) that names one of those classes or any breadcrumb (a line that has to name one ends with `audit-header: allow`). A page also may not draw a breadcrumb (`aria-label="Breadcrumb"`).

Before a roll-out, run `python3 scripts/sweep-apps.py` in this repo: it runs this release's footer and header audits against every repo checked out next to it and lists any whose `scripts/check.sh` does not run them, so the whole list is known before the first change. `bash scripts/check.sh --apps` runs it with `--fail`.

The component will not create a duplicate section if the document already contains the same ID; it writes a console warning instead. That behavior supports a staged migration but should not be used as the final architecture.

### About content

```html
<template data-about>
  <p>Describe the app, its purpose, and its intended users.</p>
</template>
```

The shell adds the About heading and a Related information list.

### Security introduction

```html
<template data-security-intro>
  <p>Application-specific security context.</p>
</template>
```

The shell still owns the reporting, public-security summary, and technical links.

The public-security summary opens with a "Built for" line. It comes from `project.audience` in the app's own `marin.yml` (`staff`, `public`, or `developers`), so there is nothing to write in `security.json`. If `marin.yml` can't be read, the line falls back to the label for the `profile` in `security.json`. A `publicSecurity.profile` string in `security.json` is no longer shown.

### Accessibility content

```html
<template data-accessibility>
  <p>Document application-specific accessibility support and known limitations.</p>
</template>
```

When omitted, the shell provides generic shared-interface and reporting language. Each app remains responsible for testing its own workflow.

### Tech content

```html
<template data-tech>
  <p>Optional application-specific technology context.</p>
</template>
```

The Tech section reads the shared `tech/tech.json` at the data address (see `docs/integration.md`) by catalog id (`app-id` on `<marin-app-info>` or `<marin-app-header>`, `<body data-app-id>`, or URL matching), the same way Accessibility reads its score. It shows, in order: **Languages** (GitHub's Languages API, as percentages), **Dependencies** (GitHub's dependency graph, with the direct/transitive split and a package table read from the stored SPDX file, plus **Bundled components** copied into the repository), **Software bill of materials** (format, version, date, package count, and a link to the SPDX file), **Services used** (outside services the app itself uses, declared in `marin.yml` as `services:` or `services: none`; never credentials), and **AI**.

AI means AI functionality in the deployed application, never tools used to build it. It comes from the `ai:` block in the app's own `marin.yml` and is declared, never inferred. The section prints **Uses AI: Yes**, **Uses AI: No**, or **AI use: Not documented**; a missing declaration is never shown as No. Missing or failed data is shown as "Not available" or "Unable to retrieve", never as zero or none. Vulnerability findings stay in Security.

License ids are shown as the names in `tech.json`'s `licenseNames` (for example "MIT License"). **Marin App Shell** and **Marin UI** in the Bundled components table link to their own Tech details on MarinOS (`#tech-marin-app-shell`, `#tech-marin-ui`). A block nested inside another section can set `data-tech-heading-level` (2-5, default 3) to move its headings down.

Apps do not provide the data. marin-data generates it with `scripts/marinos/tech.js` and its weekly "Update tech data" job, and publishes it at the data address.

### Updates

The Updates section lists the app's merged pull requests, newest first: the title links to the pull request, then the date it merged and its list of updates. It shows 10, and a "Show more (10 of N left)" button adds 10 at a time, up to 100. It loads one file, `updates/<repo>.json` at the data address, the first time the section opens. marin-data saves that file from GitHub every day, so a visitor's browser never calls GitHub and a new update shows within a day.

The list comes from the pull request body: the points under `## Updates`, or else the body's own bullets (never the template's checkboxes), or else the sentences before its first heading. A title GitHub cut at 72 characters is joined again with the rest it moved into the body. Robot commits pushed straight to the main branch are not pull requests, so they are not listed. `window.marinUpdatePoints(title, body)` gives the title and points the card shows.

The words follow `marin-digital-standards/content-design/release-notes.md`. Each app's `.github/workflows/pr-text.yml` runs `vendor/marinos/audit-pr-text.py` on every pull request: it shows a failure, but does not block the merge.

### Updates introduction

```html
<template data-updates-intro>
  <p>Optional context about the release notes.</p>
</template>
```

## `marin-app-footer`

Renders the feedback link, the app's links and one MarinOS link.

```html
<marin-app-footer app-name="Marin Unzipper"></marin-app-footer>
```

The first row is the app's links, named by the app name: **About** first, then any links from the app's `data-footer-links` template in the order written, then **Security**, **Accessibility**, **Tech** and **Updates**, then **Data** last. A standard link is shown only when the app has that section: the `sections` of the page's `marin-app-info`, or an element with that id that the page builds itself. A page with no `marin-app-info` (one below the home page) links to all five. The app name is text, not a link; it also names the row's `nav` (`aria-labelledby`), and the links are a list.

The row below is one link, **MarinOS**, to the MarinOS homepage. It is not a list or a `nav`. On a narrow screen the rows stack.

Links are always underlined and 44 px tall. On the home page, the link for the open section has `aria-current="location"`, and choosing a link moves focus to that section's heading.

Attributes:

| Attribute | Required | Default | Purpose |
| --- | --- | --- | --- |
| `app-name` | Yes | `Application` | The app's name: the label of its links and the feedback link text. |
| `app-url` | No | none | Where the app's home page is, relative to this page (`../`, `../../`). Set it on every page below the home page, so the app's About, Security and other links open the home page's sections instead of a section that is not there. Leave it out on the home page. |
| `feedback-url` | No | MarinOS feedback form | The app's own feedback form. It must be a full `https://` address. Empty or blank means the MarinOS form. A filled-in value that is not an `https://` address is a mistake: the console warns and the feedback link is left out; it does not fall back to the MarinOS form. |
| `hide-platform-link` | No | absent | Boolean attribute that leaves out the MarinOS link. For MarinOS itself only. |

The `links` and `platform-name` attributes of earlier releases are ignored: the order is fixed.

An app runs `python3 vendor/marinos/audit-footer.py . --fail` in its own check. It lists a page with no shared footer, a hand-built footer or feedback link, a page below the home page with neither `<marin-app-info>` nor `app-url`, and a `feedback-url` that is not `https://`. It also reads the app's own code (`scripts/`, its JavaScript, Python and CSS) and lists a line that still names a retired footer name (`marin-app-feedback`, `site-footer`, `footer-inner`, `app-feedback`, `contentinfo`); a line that has to name one ends with `audit-footer: allow`.

### Feedback link

The footer draws one feedback link, a bordered box with the `message-square` icon and the text "Share your {app name} feedback", at the right, directly above the footer's top border. It is in the normal page flow (not fixed or sticky), works without JavaScript once drawn, and opens in the same tab. The icon is hidden from assistive technology.

To give an app its own form, set `feedback-url` on its footer. To go back to the MarinOS form, remove it.

```html
<marin-app-footer app-name="Marin Pulse" feedback-url="https://example.org/pulse-form"></marin-app-footer>
```

### Additional footer links

An app with places of its own that belong in the footer adds them with a `data-footer-links` template. Only top-level anchors with a non-empty `href` and label are accepted, and a copy of a standard link or of another extra link is dropped. They go after **About** and before **Security**; a link named **Data** or pointing to `#data` goes last.

```html
<marin-app-footer app-name="MarinOS" hide-platform-link>
  <template data-footer-links>
    <a href="#status">Status</a>
    <a href="#projects">Projects</a>
    <a href="#quality">Quality</a>
  </template>
</marin-app-footer>
```

That renders, in this order: **About**, **Status**, **Projects**, **Quality**, **Security**, **Accessibility**, **Tech**, **Updates**, with no MarinOS link below, because the page is MarinOS. Every other app keeps the default footer with no `hide-platform-link`.

## Home page cards

An app whose home page is a grid of cards (Marin Pulse, Marin Docs) lists them in `home.json`, which follows `vendor/marinos/home.schema.json` (from Marin UI):

```json
{
  "schemaVersion": "1.0.0",
  "cards": [
    { "id": "places", "label": "Places", "href": "./places/", "description": "The places of the County.",
      "icon": { "lucide": "map-pin", "markup": "<path d=\"…\"/><circle cx=\"12\" cy=\"10\" r=\"3\"/>" } }
  ]
}
```

The page holds the two generated-home lines inside its `.directory-grid`, and `python3 vendor/marinos/build-home.py .` writes the cards between them (the shared card, with its icon and no buttons). Never edit the cards in the page. The app's `scripts/check.sh` runs `python3 vendor/marinos/build-home.py . --check`. A home page that lists records the app builds from its own data (Marin OS's apps, Marin Brand's brands) keeps its own generator.

```html
<div class="directory-grid" id="collections">
  <!-- BEGIN generated home: python3 vendor/marinos/build-home.py . -->
  <!-- END generated home -->
</div>
```

## Descriptions

An app writes its description once, as `project.description` in `marin.yml`: a verb first, at most 60 characters, no period (*Make a QR code for a County website*). Run `python3 vendor/marinos/audit-descriptions.py . --fix` to copy it into the home page's `<meta name="description">` and every `<marin-app-header app-description>`; a generator that writes the header reads it with `appDescription(appFolder)` from `vendor/marinos/description.js`. A home card is a noun phrase of at most 60 characters, and the page it opens uses the same words for its meta description and its lede. Every other page has a meta description of at most 160 characters. A record page (a department, a program, a regulation) takes it from its data with `metaDescription(text, builtLine)` from `vendor/marinos/description.js`: the whole sentences that fit, or the built line (*Probation, a Marin County department.*) when none fit. It never makes up text.

`python3 vendor/marinos/audit-descriptions.py . --fail` (in an app's `scripts/check.sh`) lists what breaks these rules, including County of Marin and words from its block list (CMS, SB272, view and others) in the words an app writes. `--grade` lists page descriptions that read above grade 8; that is a note, never a problem. A redirect page is skipped. The rules are "Descriptions" in `marin-digital-standards/content-design/interface-writing.md`. `sweep-apps.py` runs it on every repo.

## Cards

`marinCard(record, options)` returns the HTML of one card and `marinCards(records, options)` of a whole list (App Shell 3.0.0). In the browser they are in `marinos.js`. In a Node build, `require("./vendor/marinos/card.js")`. What a record may hold is `vendor/marinos/card.schema.json`; which parts show, and when, is "Cards" in Marin UI's `docs/components.md`.

```js
list.innerHTML = marinCards(jobs.map((job) => ({
  id: job.code,
  name: job.title,
  href: `?job=${encodeURIComponent(job.code)}`,
  detail: `Class code ${job.code}`,
  figures: [["Yearly pay", job.pay]],
})), { compare: true });
```

| Option | What it does |
|---|---|
| `icons` | Leave it out for a list of results: icons show when every record has one and the records are of more than one `kind`. `true` for cards that are ways into a section. `false` for none. |
| `compare` | `true` when the page has Compare (below). |
| `level` | The heading level of the names. Default 3. |
| `tag` | The element. Default `li`; `article` outside a list. |
| `actions` | `false` for a home page's cards, which have no buttons. |

A list that `<marin-sort>` sorts by itself gives each record `sort: { name, value, date }`. A long list draws a batch at a time: pass `marinCards` one batch and add its HTML with `insertAdjacentHTML`, with `compare` set from the whole list. An app never writes the markup, and `audit-cards.py` lists it when one does.

Back returns focus to the card that was opened, with nothing for the app to do, when the card's page is a file of its own or the app draws it (App Shell 3.3.0).

## The page of a thing

`marinRecordPage` draws the page a card opens in place of its list, in the one layout ("The page of a thing" in Marin UI's `docs/components.md`), and runs the address, the title, the one H1, focus and Back. Call it once, after the data has loaded and the list is drawn.

```html
<div id="jobs">…the filter column, toolbar and list…</div>
<div id="job" hidden></div>
```

```js
marinRecordPage({
  list: "#jobs", page: "#job", param: "job", noun: ["job class", "job classes"],
  find: (id) => jobs.find((job) => job.code === id),
  draw: (job) => ({
    name: job.title,
    facts: [["Class code", job.code], ["Hours", job.hours]],
    sections: [{ heading: "Pay steps", table: { head: ["Step", "Hourly", "Yearly"], rows: job.steps } }],
    source: { text: "County of Marin open data", href: "https://data.marincounty.gov/" },
  }),
  compare: { name: (job) => job.title, fields: [["Class code", (job) => job.code], ["Yearly pay", (job) => job.pay]] },
});
```

| `draw` returns | What it is |
|---|---|
| `name` | Required. The H1 and the tab's title. |
| `status` | `{ label, kind }`, beside the name. |
| `facts` | `[label, value]` pairs. One with no value is left out. |
| `sections` | Each `{ heading, table: { head, rows } }` or `{ heading, content }`. The first cell of a row is its heading. |
| `related` | `{ heading, cards }`, the records `marinCards` takes. |
| `source` | Last on the page. |
| `fileName`, `formats`, `copy`, `download` | For the page's `<marin-actions>`, as in "Action buttons". |

A value is words, an element, `{ text, href }` for a link, or a list of these. Words are never read as HTML.

- **Links.** Any link to this page with `?job=` in it opens the thing in place. A new tab still works.
- **Ids** come from the source and never change. Not a row's number. An id has no comma in it.
- **Compare** shows when `compare.fields` has two or more and the cards are drawn with `compare: true`. A pick is said on its card, with a link to the comparison once there are two. The picks last until the page is left; the comparison's address (`?compare=0012,0345`) keeps them.
- **Newer data.** `marinRecordPage` returns `{ open(id), refresh() }`. Call `refresh()` when data arrives again: it draws the open page anew and leaves the reader where they are.
- **The event** `marin-record-page` bubbles from the page when it opens or closes, with `detail: { id, compare }`; `id` is `null` on the list.

## Text: words come from word lists

Every word a person sees comes from a word list, never from page markup, a script or a build script (Marin UI's "Text" section and `schemas/text.schema.json`; the rule is marin-digital-standards `product-design/schema-first.md`).

| Kind of text | Where it lives |
|---|---|
| Same in every app ("Filters reset.", "Loading {app}…", Share menu words) | the shell's word list, `src/text.json`, built into `marinos.js` and shipped as `vendor/marinos/text.json` |
| One app's screens ("Browse files", "Total staff attendees") | the app's `text.json`, next to its page |
| Parts the shell draws | their own schema file: `home.json`, `filters.json`, `search-sources.json`, `tabs.json`, `form.json` |
| Facts about things | the app's data or marin-data |
| App name, description, owner | `marin.yml` |

**In the page,** a place names its key and the build writes the words in, so they show with no script and do not move when the page loads:

```html
<head>
  <!-- BEGIN generated text: python3 vendor/marinos/build-text.py . -->
  <!-- END generated text -->
</head>
…
<h2 data-text="page.upload.heading"></h2>
<button type="button" data-text-aria-label="action.clear" data-text-title="action.clear" data-icon="x"></button>
<p data-text="status.files" data-text-values='{"count": 3}'></p>
```

- `python3 vendor/marinos/build-text.py .` fills every `data-text` place and `data-text-aria-label`, `data-text-title`, `data-text-alt`, `data-text-placeholder` and `data-text-item` (the thing a `<marin-actions>` acts on) attribute, draws the tab lists in `tabs.json`, and writes the app's own list between the `generated text` lines (only needed when the app has a `text.json`). `{app}` is the name in `marin.yml`. `--check` changes nothing and fails when a page is out of date or a list has a problem; `scripts/check.sh` runs it.
- The shell fills any place still empty when the page loads (a page not yet built, or markup added later: `marinTextFill(container)`).
- A `data-text` place holds words only. Where a sentence had `<code>`, `<strong>` or a `<br>` in it, give the code its own element beside a `<span data-text>` (`<li><code>dob</code> <span data-text="page.help.fieldDob"></span></li>`), split the lines into two spans, and name a button by its words without bold. A label with a "required" mark is two spans: `<label for="x"><span data-text="form.password.label"></span> <span class="app-required" data-text="form.required"></span></label>` (`form.required` is the shell's). A field in `form.json` gets all of this drawn: see "Fields from form.json".

**In a script,** `marinText(key, values)` gives the words: `marinText("status.results", { count: 3 })` is "3 results." It fills `{slots}` (`{app}` is the app's name unless the call gives one, as in the page), writes numbers the way the page's language does and picks the plural form by `count`. `marinText.parts(key, { link })` keeps an element in a slot (append the list). An unknown key shows the key on the page and warns once; with `<html data-text-strict>` (tests) it throws.

**In a Node test** that runs the app's script with no page, `vendor/marinos/text-core.js` gives the same lookup (App Shell 3.19.1):

```js
import { createRequire } from "node:module";
const { makeText } = createRequire(import.meta.url)("../vendor/marinos/text-core.js");
const read = (file) => JSON.parse(fs.readFileSync(new URL(`../${file}`, import.meta.url), "utf8"));
const marinText = makeText({ shell: read("vendor/marinos/text.json"), app: read("text.json"), lang: "en", strict: true });
```

Put `marinText` on the test's window, so a missing key fails the test.

**An app's list** follows the same schema. It may give its own words for a shell key only where the shell's entry is `overridable` (today `empty.things`, "No {things} found."); any other shell key is the shell's wording and the check fails. `build-text.py` also checks sentence case on labels, tabs and buttons (a name keeps its capital; an entry lists unusual names in `"names"`), a key a page or a tab list names that no list has, and a translation (`text.es.json`) with a key the English lacks, a missing key or other slots. It lists a translated key whose English changed since (`"from"` holds the English entry's fingerprint).

**The audit.** `python3 vendor/marinos/audit-text.py . --fail` lists words typed into the app's pages (outside generated blocks), its scripts and its build scripts (`build*.py`, `generate*.py`), and `data-text` keys that no list has. Developer messages (console lines, thrown errors, comparisons) are left out; one line can be left out with a `text-audit: allow (reason)` comment. An app starts with `--write-baseline` (`text-baseline.json`); the audit then fails on anything new and on an entry fixed but still listed, so the count only goes down. When an app reaches zero the baseline file is deleted and the audit is strict. `sweep-apps.py` prints the count for every repo.

## Loading messages

Any "still loading" text, in the shell or in an app, reads `Loading {app name}…` (for example `Loading Marin Reach…`): `page.loading` in the shell's word list. The shell's own sections use `window.MarinAppShell.loadingMessage()`, which builds that text from the `app-name` on `<marin-app-info>`. In a page, write `<p role="status" data-text="page.loading"></p>`; in a script, `marinText("page.loading", { app })`.

The no-JavaScript line is `page.noscript` ("Turn on JavaScript to use {app}."): `<noscript><div class="container app-alert app-alert--warning"><p data-text="page.noscript"></p></div></noscript>`. An app whose people need more adds one line under either, from its own `text.json`: `page.noscriptMore` (what the tool needs) and `page.loadingMore` (how long a large file takes). It adds to the standard line and never replaces it.

## Tabs

A row of tabs that switches panels comes from `tabs.json` (Marin UI `schemas/tabs.schema.json`): each list's id, the key of its name, and its tabs in order, each with an id, the key of its name and an optional Lucide icon.

```json
{ "schemaVersion": "1.0.0", "lists": [{ "id": "zip-mode", "label": "tabs.zipMode",
  "tabs": [{ "id": "create", "text": "tabs.create", "icon": "file-archive" }, { "id": "extract", "text": "tabs.extract" }] }] }
```

```html
<!-- BEGIN generated tabs: zip-mode -->
<!-- END generated tabs -->
<div id="panel-create" role="tabpanel" aria-labelledby="tab-create">…</div>
<div id="panel-extract" role="tabpanel" aria-labelledby="tab-extract" hidden>…</div>
```

`build-text.py` draws the list (`.tab-list`, `role="tablist"`, `data-tabs`) with a `.tab-button` per tab (`#tab-{id}`, `aria-controls="panel-{id}"`, the first or the `selected` one chosen) and fails when a tab has no panel. The shell shows the chosen tab's panel and hides the others, keeps one tab in the Tab order, moves between tabs with the arrow keys, Home and End, and sends a bubbling `marin-tab` event (`{ detail: { list, tab } }`). `marinTabSelect(tab)` chooses one from a script. An app writes no tab code.

An app that keeps state per tab (Marin Zipper's drop area) listens for `marin-tab` and never sets `aria-selected` or `hidden` itself. To open a tab from the address (`#extract`, `?mode=extract`), it calls `marinTabSelect(tab, false)` and then does what its listener does, since a call with `false` sends no event.

## Fields from form.json

An app's form fields come from `form.json` (Marin UI `schemas/form.schema.json`, with its "Forms" section), so every field has the same label, help line, required mark, info button, error line and 24px targets, and its words come from the word lists.

```json
{ "schemaVersion": "1.0.0", "forms": [{ "id": "link", "fields": [
  { "id": "destination-url", "type": "url", "label": "form.destination.label", "required": true, "error": true, "autocomplete": "url" }] }] }
```

```html
<form id="qr-form" class="app-card" novalidate>
  <h3 data-text="page.link.heading"></h3>
  <!-- BEGIN generated form: link -->
  <!-- END generated form -->
</form>
```

- `build-text.py` draws each group between its lines: a `.app-field` per field with its label (and the shell's `form.required` mark, hidden from screen readers since the control is `required`), the control (`id` and `name` are the field id), the words under a slider's ends, the help line (`#{id}-help`, read with the field), more help behind an info button (`#{id}-more`, the button named "More about {label}") and the error line (`#{id}-error`, `role="alert"`). A radio group is a `fieldset.app-choices` with the label as its legend; its choices are `#{id}-{value}`. A whole-number step gives a phone's number keys, a part step the decimal keys; a `url` or `email` field turns off capitals and spell check.
- `--check` fails when a page is out of date, a group is drawn on no page or twice on one, a field id is used twice, a starting value is not one of the choices, or a key is in no word list.
- The shell opens and closes the info panels. An app writes no code for them.
- `marinFieldError(control, words)` shows words in the field's error line and marks the control `aria-invalid`; `marinFieldError(control)` clears both. For a control in a row a script adds, pass its error line as the third argument.
- The page keeps its own `<form>`, headings, cards and layout around a group; a group can be one field. Rows a script adds and removes (a row per person) stay in the script, with words from `marinText`. `audit-shared-helpers.py` does not count a `file` field drawn here as an upload screen.

## Slide show

A page of cards that can also be shown one card at a time, fullscreen (Marin Pulse's Wrapped). Mark up the deck and the shell does the rest; the app writes no script. Without JavaScript the slides are the page's own cards and both kinds of button stay hidden.

```html
<button type="button" class="primary" data-slides-open="wrapped" data-icon="maximize" hidden>Fullscreen</button>
<div class="wrapped-grid" id="wrapped" data-slides data-slides-name="Legislative Affairs Wrapped">
  <section id="intro" aria-labelledby="intro-title">
    <h2 id="intro-title">Legislative Affairs Wrapped</h2>
    …
    <button type="button" class="wrapped-slide__open" data-slides-start aria-label="Fullscreen: Legislative Affairs Wrapped" title="Fullscreen" hidden>…</button>
  </section>
  <!-- one section per slide, in order -->
</div>
```

- **The deck.** `[data-slides]` with an `id`. Its slides are its `section` children, each with an `id` (its address) and an `h2`. `data-slides-name` names the show (the dialog's name and the start of the page title); without it the page's `h1` does.
- **Starting.** `button[data-slides-open="<deck id>"]` opens the show at the first slide; `button[data-slides-start]` inside a slide opens it at that slide. In Wrapped that button covers the whole card (Marin UI's `.wrapped-slide__open`), so a click anywhere on a card opens it fullscreen there. Both start `hidden` and the shell shows them. Their words are `action.fullscreenSlides` ("Fullscreen") and `action.fullscreenSlide` ("Fullscreen: {slide}"); never "view".
- **The show** is a native modal `dialog` over the whole screen: the page behind cannot be reached, Tab goes round inside it, and Escape closes it. Focus goes back to the button that opened it (or the slide's own button, or the deck's Fullscreen button). One slide shows at a time; the others are `hidden`.
- **Moving.** Previous is a quiet icon-only button named "Previous slide"; Next is the solid button with the word "Next" and an arrow. The first slide has no Previous and the last has no Next; they are left out, never disabled. The buttons are 44 px or more, in a nav named "Previous and next slide". The arrow keys, Page Up and Page Down, Home and End move too (not while typing in a field). A finger or pen swipe left or right moves, so a swipe is never the only way.
- **Where you are.** "Slide 3 of 8" shows at the top. Each move puts focus on the slide's `h2`, which is described by that line, so a screen reader says the heading and the position once. There is no live region. The heading draws no focus ring, as it is not a control. The page title is "Name: Headline (slide 3 of 8) | App".
- **Fullscreen.** A button at the top uses the browser's fullscreen where there is one (named "Fullscreen" and "Exit fullscreen", like Expand); the show already covers the page without it. Close is an icon-only button named "Close slide show".
- **The address.** Each move adds `?slide=<id>` to the address, so Back and Forward move between slides and a link with `?slide=meetings` opens the show on that slide. Closing takes `?slide` off. Without JavaScript, write the link as `?slide=meetings#meetings` so the browser jumps to that card.
- **Size.** A slide is as big as the screen allows, close to square, and the stage scrolls when a slide is taller than the screen (large text, a short window).
- **Motion.** A slide fades in over a quarter second, only when the person has not asked for less motion. No autoplay.
- **Script.** `window.marinSlides(deck)` starts a deck added after load and returns `{ open(id), go(id), close(), current }`. The deck sends a bubbling `marin-slide-change` ({ detail: { id, index, total } }) on each move.
- **Audit.** Run `python3 vendor/marinos/audit-slides.py . --fail` in the app's check. It lists a deck with no `id`, a slide with no `id` or `h2`, a Fullscreen button that names no deck, a button that is not `hidden` in the markup, a slide's button outside a slide, and a hand-written show.

Tests: `tests/fixtures/slides.html` (the Wrapped slides from Marin UI), `python3 tests/browser_slides.py` and `python3 tests/test_audit_slides.py`.

## Collapsible filter panel

A filter column beside a list of results can be hidden at any width. Requirement: `marin-digital-standards/product-design/responsive-design.md`; markup and CSS come from Marin UI 1.28.0 and later (`.search-layout`, `.search-side`, `.search-sidebar`, `.search-results`, `.filter-toggle`).

```html
<form class="search-layout" aria-label="Filter engagements">
  <div class="search-side">
    <button type="button" class="filter-toggle" data-filter-toggle="engagements" aria-controls="filter-panel"></button>
    <aside id="filter-panel" class="search-sidebar" aria-label="Filter">…fields…</aside>
  </div>
  <div class="search-results">…results…</div>
</form>
```

Leave the button empty. The shell draws the Lucide `panel-right-open` icon while the panel is open and `panel-left-open` while it is hidden (an app that supplies its own SVGs marks them `data-filter-icon="open"` and `"closed"`), and:

- sets `aria-expanded` on the button, `data-open` on the panel and `data-filters="open"` or `"closed"` on the `.search-layout`;
- starts open on wide screens and closed up to 850 px; a choice made on a wide screen is remembered per app and per toggle in `localStorage` (key `marinos.filters.<app id>.<data-filter-toggle>`, with `<body data-app-id>` as the app id), and a narrow-screen choice is never saved;
- names the button "Filter" (or `data-filter-label`) and adds ", N active" when the app keeps `data-filter-active="N"` on it (the shell watches the attribute), since the button has no visible text;
- dispatches a bubbling `marin-filters-change` event on the layout with `detail: { open, button, panel }`, so an app can measure again anything sized by the results (a Leaflet map calls `invalidateSize()`).

Hiding the panel never changes a filter; the app keeps filtering and still says what is active.

On screens up to 850 px the button sits on the same row as the first child of `.search-results` (normally the tab row) rather than on a row of its own. Keep the first child of `.search-results` the thing you want beside the button.

Name the panel with its visible heading, not a hidden label: put `<div class="search-panel-header"><h2 id="filter-panel-title" class="search-panel-title">Filter engagements</h2>…Reset…</div>` first in the panel and give the panel `aria-labelledby="filter-panel-title"`. A text filter is the column's Search field, never in the results toolbar.

## Action buttons

Every Compare, Copy, Download, Share, Bookmark, Print, RSS and Expand button is drawn by `<marin-actions>` (App Shell 2.21.0 and later). The app says what it wants and what it acts on; the shell draws the buttons, menus, words, messages, spacing and keyboard behavior. Do not write these buttons by hand. The rules (where each group goes and what it shows) are "Action buttons" in Marin UI's `docs/components.md` and `marin-digital-standards/product-design/interaction-design.md`.

```html
<h1>Road maintenance</h1>
<marin-actions context="page" for="article.content" file-name="road-maintenance"></marin-actions>

<div class="table-block" id="miles">
  <marin-actions context="table" for="#miles-table" expand="#miles" file-name="miles-paved"></marin-actions>
  <table id="miles-table">…</table>
</div>
```

**The order is always** Compare, Copy, Download, Share, Bookmark, Print, RSS, Expand, whatever order `actions` lists them in.

| Attribute | What it does |
|---|---|
| `context` | `page` (default), `results`, `card`, `table`, `chart`, `image`, `presentation`, `map`, `section` or `event`. Picks the actions, the formats, the size and the name of the group. An unknown value is a console warning and reads as `page`. |
| `actions` | Which actions to show, in any order (`"copy share"`). Leave it out for the context's own list. An unknown name is a console warning and is left out. |
| `for` | A selector (or, from script, an element) for what Copy and Download read. A card and a section default to the card or section the group is in. |
| `copy`, `download` | The formats, in order (`download="csv json"`). Leave them out for the context's own. |
| `expand` | Shows Expand. The value is a selector for what opens (the group and what it acts on together, so the buttons stay above it); empty means the group's parent. |
| `feed` | The address of an RSS feed. Shows RSS. |
| `item` | The name of the thing a card or section acts on. It goes into every button's name ("Copy Road maintenance, choose a format") and every message ("Link to Road maintenance copied."), and the group is named "Actions for Road maintenance". |
| `url`, `share-title` | What Share sends: the address (default: this page's, or for a section, this page's with the section's id) and the email subject (default: `item`, then the page title). |
| `file` | The address of a file. Download is then a link to it. `marinCard` sets it. |
| `file-name` | The name of downloaded files, without the extension (default: from `item` or the H1). |
| `label` | The group's name for screen readers, when the default does not say enough. |
| `skip` | A selector for parts of `for` to leave out of Copy and Download, as `data-formats-skip` does. |

**Icons only.** Every action button is an icon with no visible word, in every group and at every width. Its name is its `aria-label` and `title` ("Copy, choose a format", "Bookmark this page"), so screen readers say it and a pointer shows it.

**What each context shows.** A button whose action has nothing to act on is left out, never greyed out: no `for` (or no format it can make), no Copy or Download; no `feed`, no RSS; no `expand`, no Expand. Bookmark is not on a card or a section (a browser bookmark is for the page that is open).

| Context | Actions | Copy formats | Download formats |
|---|---|---|---|
| page | Copy, Download, Share, Bookmark, Print, RSS, Expand | Text, HTML, Markdown | Text, HTML, Markdown, and CSV, JSON with one table or chart |
| results | Copy, Download, Share, Bookmark, RSS, Expand | Text, HTML, Markdown, JSON | CSV, JSON |
| card | Copy, Download (with `file`), Share (`marinCard` asks for Copy only with a description); Compare when asked for and the page has it | Text, HTML, Markdown | the file |
| table | Copy, Download, Expand | Text (tab-separated), HTML, Markdown, JSON | CSV, JSON |
| chart | Copy, Download, Expand | Image, Text, Markdown, JSON | PNG, SVG, CSV, JSON |
| image | Copy, Download, Expand | Image | Original file |
| presentation | Copy, Download, Print, Expand | Text, Markdown | HTML |
| map | Copy, Download, Expand | Text, Markdown, JSON | CSV, GeoJSON |
| section | Copy, Share | Text, HTML, Markdown | none |
| event | Copy, Download | Text, Markdown | Calendar file |

**The standard.** Copy offers Text, HTML and Markdown for anything with words, and JSON last for data. Download offers Text, HTML and Markdown for a page of words, and CSV and JSON for anything with data. An app may add formats; it leaves one out only when the thing has no such form (a code sample has no HTML), on a line that ends with `audit-actions: allow`. A list of only the app's own formats (`copy="prompt"`) replaces the standard ones. `audit-actions.py` lists any other short list.

**Formats the shell makes itself** from the element `for` names: Text, HTML and Markdown from its content (`marinContentFormats`); tab-separated Text, CSV and JSON from a chart drawn by `marincharts.js` in it, else a table (a chart's Markdown adds its data as a table, and a chart group offers them as soon as its chart box is there); a page's CSV and JSON only when it holds one table or chart; Image and PNG from a chart, a canvas or an image in it; SVG from a chart (a file with its title) or an SVG in it; the original file of an image in it. Any other format (a results CSV, a chart's data, Citation, a calendar file, GeoJSON), or a replacement for one of these, comes from the app through `formats`. One format is a plain button named for it ("Copy image", "Download PNG"); several are a menu.

**From script,** `marinActions(container, options)` adds a group to `container` (or updates the `<marin-actions>` it is given) and returns it. The options are the attributes in camel case (`context`, `for`, `item`, `url`, `shareTitle`, `fileName`, `feed`, `expand`, `label`, `actions`, `copy`, `download`, `skip`), with elements where a selector would go, and `formats`: an object of format name to a string, a Blob, or a function that returns one (or a promise of one). `formats["copy:extra"]` and `formats["download:extra"]` add formats to the end of the context's own list. A format of the app's own can be described as `{ label, as, fileName, make }` (App Shell 2.21.2): `label` is its words in the menu ("CSV, Programs", "JSON (whole guide)"), `as` the kind it is (`csv`, `json`, `text`…) for its file extension and message, `fileName` its own file name without the extension, and `make` the function that returns it. Use it when a menu offers two of the same kind. A format that cannot be made yet throws an error with `marinMessage` ("Select a row, column or cell first."): the group shows those words as its alert, in place of the shell's own failure message. To add formats to a group another script also gives formats to, spread its current ones: `marinActions(group, { formats: { ...group.formats, citation } })`.

```js
marinActions(card, { context: "card", item: record.name, url: record.href });
marinActions(section, {
  context: "section", item: "24.3",
  formats: { citation: () => citationFor("24-3"), "copy:extra": ["citation"] },
});
marinActions(toolbar, { context: "page", for: list, fileName: "contracts",
  formats: { csv: () => toCsv(filtered), json: () => JSON.stringify(filtered) } });
```

A group re-draws when one of its attributes changes or `formats` is set. A group whose content is not there yet is added (or given its `for`) once the content is.

**Where the page group goes** (App Shell 2.24.0):

- **A results page** (a `.search-layout` whose `.search-results` has a count line): in the results toolbar, after Sort and any layout choice. It is the one group above the results; there is no line of buttons at the top of the page and no `context="results"` group beside it. Name the results with `for`. A list's own files come from attributes and formats, for example `download="csv json"`.
- **A home page with a search box** (`<marin-search>`): no page group. The shell adds none. On a search results page (`<marin-search mode="page">`) the search draws the group.
- **Every other page:** directly below its H1 (after a `.doc-updated` or `.doc-description` line right under it); without an H1 in `main`, at the top of `main`.

When a page that should have a group loads with none, the shell adds one with Share, Bookmark and Print in that place, making the toolbar when a results page has none. An app that draws its page group with script marks `<main data-page-actions="script">` so the shell does not add one first.

**What each action does.**

- **Copy** copies the chosen format. Text from content is rich text for pasting into a visual editor, with the HTML beside it; the other formats are their source.
- **Download** saves `{file-name}.{extension}` through `marinDownload`; a CSV is UTF-8 with a byte-order mark.
- **Share** is a menu: **Copy link** (the address, which already holds filters, sort and layout), **Email a link to this page** ("Email a link to {item}" on a card or section; a `mailto:` link with the title as the subject and the address as the body, worded so the link makes sense on its own, WCAG 2.4.9), and on a touch screen whose browser has one, **More ways to share** (the phone's own share sheet).
- **Bookmark** tells the person how to bookmark the page in the browser they are using: "Press Command and D to bookmark this page." on a Mac, "Press Control and D…" on Windows, Linux and ChromeOS, "Tap Share, then Add Bookmark." on an iPhone or iPad, "Tap the menu, then the star." on Android, and "Use your browser's menu to bookmark this page." otherwise. No browser lets a page add a bookmark itself, and the app saves nothing. The bookmark's name is the page's title, so the title names the page first.
- **Print** opens the browser's print dialog (Print or save as PDF). Marin UI's print styles leave the navigation, the action buttons and their messages off the paper.
- **RSS** is a link to the feed that opens in a new tab and says so.
- **Expand** opens what `expand` names at the size of the screen, with the browser's fullscreen where there is one and covering the page where there is not. While open it is a modal dialog named "Fullscreen: {its caption or heading}", Tab stays inside, Escape closes it (after closing an open menu inside it), focus returns to the button, and the button reads "Exit fullscreen" with the `minimize` icon. Only one thing is open at a time.

**Messages.** Each group has a status line beside its buttons that everyone sees and screen readers hear. A success goes to a polite status (`role="status"`); a failure goes to an alert (`role="alert"`), read at once, with the `circle-alert` icon and its words. A message stays until the next action in that group. A card's messages are on the card, below its buttons, so they are in sight in a long list, and name the item. When something is written to the console for whoever fixes it, it starts with `[Marin App Shell]`.

| Action | Success | Failure |
|---|---|---|
| Copy | Copied as text. / Copied as HTML. / Copied as Markdown. / Image copied. / Citation copied. | Couldn't copy. Select the text below and copy it yourself. (The text shows in a box, selected, with focus on it.) For an image: Couldn't copy the image. Download it instead. |
| Download | CSV file downloaded. (and so on for each format) / File downloaded. | Couldn't download the file. Try again, or use Copy instead. |
| Copy link | Link copied. / Link to {item} copied. | Couldn't copy the link. Select it below and copy it yourself. (The link shows in a box.) |
| Email | Opening your email app. If nothing opened, use Copy link. | |
| More ways to share | (the phone's sheet opens; nothing said, and nothing said if the person closes it) | Couldn't open sharing. Link copied instead. |
| Bookmark | The steps for the device | |
| Print | (the dialog opens; nothing said) | Couldn't open printing. Use your browser's Print command. |
| Expand | Fullscreen. Press Escape to exit. / Exited fullscreen. | |

**Spacing and size.** Every button stands on its own with its own border, at least 44 by 44 pixels (`--action-size`), at least 8 pixels from the next side to side and between rows (`--action-gap`), with 16 pixels between groups in a toolbar (`--action-group-gap`). The focus ring sits 2 pixels outside the button. Menu items are 44 pixels high. Pico's joined `role="group"` look (buttons pulled together, inner corners square) is undone for `.action-group`. An app does not change these sizes; `audit-actions.py` lists CSS that does.

**Keyboard.** Every action is a real button or link in the Tab order. A menu opens with Enter, Space or Down (Up opens it at the last item); Up, Down, Home and End move between its items; Escape closes it and puts focus back on its button; choosing an item closes the menu and keeps focus on its button; focus leaving the menu (Tab past its last item, Shift+Tab before its button) closes it, so the open panel never covers what gets focus next (WCAG 2.4.12). A menu never opens on hover. This is true of every `.menu`, not only action buttons.

**Contrast.** Button and status text is at least 7:1 (WCAG 2.2 AAA). A focused or hovered menu item, a pressed button or chip and a hovered button in a group have Marin UI's `--app-tint` (or `--app-tint-soft` on hover) behind `--app-accent-on-tint` text, 7.6:1 or more in both themes; never mix an accent tint of your own. No single-key shortcuts.

`.action-toolbar` and `.action-group` hold other buttons (layout, Previous and Next). `.action-button` is still the class for any other quiet button. The older hand-built pieces (`data-action="share"`, `[data-copy-value]`, `.copy-button`, `.doc-actions` with `data-formats-for`, and `marinFormatMenus`) are gone (App Shell 2.23.0).

```html
<div class="action-toolbar">
  <marin-sort for=".search-results-list" choices="az za newest"></marin-sort>
  <marin-actions context="page" for=".search-results-list" file-name="engagements"></marin-actions>
</div>
```

A group whose buttons are all `hidden` hides itself.

**Only the designated buttons share the row.** A toolbar holds Sort, a choice of layout, the action buttons and a tool's own buttons, and nothing else: no dropdown, checkbox, search box, count, label or other text. Anything else goes on its own line below the buttons. `audit-actions.py` lists what it finds in a page's HTML.

### Auditing action buttons

`python3 vendor/marinos/audit-actions.py . --fail` (in an app's `scripts/check.sh`; from this repo, `python3 scripts/audit-actions.py ../your-app`) lists, on a results page, a page group outside `.action-toolbar`, a `context="results"` group, Sort in another toolbar than the page group and a Sort dropdown of the app's own; a dropdown, checkbox, field or text inside any `.action-toolbar`; a page group on a home page with a search box; a page that loads the shell with no `<marin-actions>` page group; the older hand-built pieces (`data-action="share"`, `.copy-button`, `[data-copy-value]`, `.doc-actions`, `data-copy-format`, `data-download-format`, `data-formats-for`, a `.menu-toggle` with the copy or download icon or named "Copy, choose a format", a Copy button with `data-icon="copy"`, `data-fullscreen-target`, and app code that calls `window.print`, `navigator.share` or `requestFullscreen`); "Print or save as PDF" written by the app; `action-group--spaced` and app CSS that changes the size, spacing, border or corners of `.action-button` or `.action-group`; a bookmark the browser will not allow (`AddFavorite`, `sidebar.addPanel`) or the app's own bookmark storage; an RSS link with `aria-disabled`; a message the shell writes for these actions written by the app; a `<marin-actions>` with an unknown context or action; and a `copy` or `download` list (in HTML or a `marinActions` call) that leaves out a standard format for its context. A line that has to keep one ends with `audit-actions: allow`. `sweep-apps.py` runs it on every repo.

## Results line

The line above every list of results is drawn by `<marin-results>` (App Shell 3.6.0 and later). The shell writes every word in it; an app writes none. Put it in the `.search-results` column of a `.search-layout`, under the tab row and above the toolbar:

```html
<div class="search-results">
  <marin-results for="#results" updated="2026-12-09T19:28:00Z"></marin-results>
  <div class="action-toolbar">
    <marin-sort for="#results" choices="az za"></marin-sort>
    <marin-actions context="page" for="#results"></marin-actions>
  </div>
  <ul id="results">…</ul>
</div>
```

```
Last updated: Dec 9, 11:28 AM
24 results / District 1 / Past week
```

| Part | Shows when | Comes from |
|---|---|---|
| Last updated | The app gives a time | `updated` (ISO 8601), from the app's data file. The year shows when it is not this year. |
| Count | The app has filtered | `setResults(count)` on the filter column: `24 results`, `1 result`, `0 results`. Always "results", whatever the list holds. |
| Narrowing choices | A choice narrows the list beyond how the page opens | The filter column: each group's chosen labels in the column's order, the search last in quotes (`“bel”`). A choice on by default, a hidden one, and a checkbox group with every choice or none checked are left out. More than three values in one group read `a, b, c, +2 more`. |
| Loading | Before the first count | `Loading {app name}…` |
| First batch | The page shows a first batch while the rest loads | `shown` and `total`: `Showing 100 of 1,455 results. Loading the rest…`. The first count clears them. |

**Look.** Regular weight and normal style throughout, nothing bold or italic; 0.9375rem; the count in the text color, the rest muted; 1rem above and 0.5rem below. There is no Clear or Reset in the line: Reset is only in the filter column. It prints with the page.

**Accessibility.** The slashes are hidden from screen readers, and each choice is read with its group's name, so the line reads "24 results, filtered by Subjects: District 1, Time ranges: Past week." A status line of its own says the count and choices once after they change (after a pause in typing in a search box), with "Filters reset." first after Reset. "Last updated" is a `<time>` and is not said again on every change. The line can take focus (`tabindex="-1"`), so a page can move focus to it.

**Script.** `setResults(count)` on the column is all an app calls. The element also has `show(count, filters)` for a list with no filter column (`filters` is `[{ label, values }]`), `message(text)` for words in place of the count, `count`, and `lineText()` (`"24 results / District 1"`). Set `updated`, `shown` and `total` as attributes.

**Copy starts with the line.** A page or results group's Copy (Text, HTML, Markdown) in the same `.search-results` starts with the results line, so what is pasted says what it holds. Download does not. When the app copies fewer than the line counts (the items a person picked), it gives the number: `marinActions(group, { count: () => picked.size })`.

The shell's own search page (`<marin-search mode="page">`) uses the same line: `18 results / “health”`.

`python3 vendor/marinos/audit-results.py . --fail` (in an app's `scripts/check.sh`) lists an app's own `results-line.js` or `marinResultsLine`, a hand-written count line (`.mm-results-summary`, `data-filter-results`) and its styles, a `setResults` call that passes words as well as the count, and a hand-written "Last updated:" line. A line that has to keep one has `audit-results: allow` on it or the line above. `sweep-apps.py` runs it on every repo, and lists a repo with a filter column whose `scripts/check.sh` does not run it.

## Sort

Every list's Sort buttons are drawn by `<marin-sort>` (App Shell 2.22.0 and later), the first group of the results toolbar. The app says which orders it offers; the shell draws the buttons, keeps the choice in the address, says the new order to screen readers and, where it can, sorts the list. Do not write Sort buttons by hand. Sort is its own group, not an action: it changes what the list shows, and Copy and Download give the list in the order on screen.

```html
<div class="action-toolbar">
  <marin-sort for="#results" choices="high low az" field="Value" default="high"></marin-sort>
  <div class="action-group" role="group" aria-label="Layout">…</div>
  <marin-actions context="page" for="#results" file-name="contracts"></marin-actions>
</div>
<ul id="results">
  <li data-sort-name="Acme Paving" data-sort-value="125000">…</li>
</ul>
```

| Choice | Icon (Lucide) | Name | Sorts by |
|---|---|---|---|
| `newest` | `calendar-arrow-down` | Newest first | `data-sort-date` (ISO), last first |
| `oldest` | `calendar-arrow-up` | Oldest first | `data-sort-date`, first first |
| `high` | `arrow-down-wide-narrow` | {field}, high to low | `data-sort-value`, largest first |
| `low` | `arrow-up-narrow-wide` | {field}, low to high | `data-sort-value`, smallest first |
| `az` | `arrow-down-a-z` | Name, A to Z | `data-sort-name` |
| `za` | `arrow-down-z-a` | Name, Z to A | `data-sort-name`, backwards |

- `choices`: the orders, shown in the order given. `field` names what `high` and `low` mean ("Contract value"; "Value" when left out). `default`: the one a page opens on (the first when left out). `label`: the group's name ("Sort" when left out). `param`: the address parameter ("sort").
- **An app's own order** comes from script, among the shell's: `marinSort(group, { choices: [{ key: "book", label: "Book order", icon: "list-ordered" }, "high", "az"] })`. `by` and `order` (1 or -1) let the shell sort it from `data-sort-{by}`; without them the app sorts it.
- **The buttons** are icons only, each named by `aria-label` and `title`, 44 by 44 pixels, the chosen one `aria-pressed="true"` with the tint behind it.
- **The address** keeps the choice (`?sort=high`; left out for the default), so Share's Copy link and a bookmark bring back the same order, and a link with `?sort=` opens on it.
- **On a change** the group says "Sorted by name, A to Z." ("Sorted newest first.") in a status line only screen readers hear, since the list shows the new order, and sends `marin-sort` (`{ key, label }`, bubbling). When every item of the list named by `for` carries the value, the shell sorts the items itself and the app writes no code. Otherwise the app sorts on the event.
- **From script,** `group.value` is the chosen key; setting it presses that choice and keeps it in the address without a message or event. `group.labelOf(key)` gives a choice's name (for "Sorted by …" in a report). `marinSort(container, options)` adds a group to `container`, or updates the `<marin-sort>` it is given. An app script that may run before the shell waits for `DOMContentLoaded`.
- Hide the group (`hidden`) on a view with nothing to sort (Stats). It is left off the printed page.

**Table headers** sort with `<button class="sort-button" data-sort-key="name">` inside a `th` with `aria-sort` (`none`, or `ascending` on the column the rows start in) and a `data-sort-name` value on each row. The shell (`marinSortTable`) sorts numbers as numbers and other values A to Z, the first press one way and the next the other; `aria-sort` follows. It says "Sorted by status, A to Z." ("low to high" for numbers, "oldest first" for dates; `data-sort-type="number"` or `"date"` on the button when the rows carry no values) and sends `marin-sort` (`{ key, direction }`) from the table. On a page with one sortable table and no `<marin-sort>` the address keeps the column (`?sort=name`, `?sort=name-desc`). A table drawn later, or whose header is drawn again, calls `marinSortTable(table)`; it keeps the column and direction (`marinSortTable(table, { reset: true })` forgets them, for other data). A table that draws its rows from its data sorts them on the event, which also comes when the address sets the order on load, so it listens before calling `marinSortTable`. An app never sets `aria-sort` or wires `.sort-button` itself.

`audit-actions.py` lists a Sort group written by hand (an `.action-group` named "Sort…"), app code that sets `aria-sort`, and an inline sort icon.

## Icons for buttons

Write `data-icon="name"` on a button (or any element) and the shell draws that bundled Lucide icon before its content. `data-icon-end="name"` draws one after it ("Learn more" with an arrow). Buttons added later by script are filled in too, and an app may rewrite a button's words with `textContent`: the icon is drawn again (App Shell 2.12.1 and later). The icon is decoration, so name the button with `aria-label` and `title`. A tab (`.tab-button`) or a solid button (`.primary`) with an icon and visible words draws it 1rem beside the words (App Shell 2.13.1 and later); the words name the tab, so it needs no `aria-label`.

```html
<button type="button" class="action-button" data-icon="download" aria-label="Download CSV" title="Download CSV"></button>
<a class="action-button" href="#more" data-icon-end="arrow-right">Learn more</a>
```

`window.MarinAppShell.icon("download")` returns the same icon as SVG markup for script that builds its own HTML. The bundled names are the Lucide files in `vendor/icons/lucide/`: arrow-down, arrow-down-a-z, arrow-down-wide-narrow, arrow-down-z-a, arrow-left, arrow-right, arrow-up, arrow-up-narrow-wide, bookmark, calendar-arrow-down, calendar-arrow-up, calendar-plus, check, chevron-down, chevron-left, chevron-right, chevrons-left, chevrons-right, circle-alert, clock, compass, copy, download, ellipsis, external-link, eye, eye-off, file-archive, file-braces, file-code, file-image, file-spreadsheet, file-text, folder-open, funnel, grip-vertical, image, layout-grid, link, list-ordered, mail, map-pin, maximize, message-square, minimize, monitor, panel-left-open, panel-right-open, pencil, phone, plus, presentation, printer, redo-2, refresh-cw, rotate-ccw, rss, search, settings, share, share-2, signpost, smartphone, sticky-note, trash, undo-2, upload, x. An unknown name is a console warning, not an error. An app that needs another icon adds the Lucide file to `marin-ui` first.

## Other button kinds

- **Tabs.** `.tab-list` holds `.tab-button` buttons with `role="tab"` and `aria-selected`. The chosen tab is solid, in the same weight as the others, so no tab moves when another is chosen; in high contrast mode it has an outline. A tab that is a link uses `aria-current="page"`. The styles and the full rule are in Marin UI ("Tabs" in its `docs/components.md`); the shell only draws a tab's `data-icon`.
- **Filter chips.** `.chip-button` toggles that narrow a list; `aria-pressed` says which are on. Put a row of them in `.chip-group` with `role="group"` and an `aria-label`.
- **Sort headers.** `.sort-button` inside a `th` that carries `aria-sort`; the arrow follows the attribute.
- **Dialog buttons.** `.dialog-actions` right-aligns quiet word buttons (`.action-button`) and at most one solid button, the one that submits.
- **Step list.** An app whose whole workflow is a sequence of steps lists them in the collapsible left column and shows one step at a time: `nav.steps[data-steps]` in `.search-sidebar`, one `section.step` per link, the toggle labeled with `data-filter-label="Steps"`, and `.steps-progress` as the first child of `.search-results` (App Shell 2.5.0 and later). Put `data-filter-column-exempt="steps"` on the `aside` so `audit-filter-column.py` does not list it as a hand-written filter column, and run `python3 vendor/marinos/audit-steps.py . --fail` in the app's check (and `audit-cards.py` for cards, "Cards" in Marin UI's `docs/components.md`): it lists a hand-written step list, hand-written Previous and Next buttons and the app's own `aria-current="step"` code. The shell ends every step with Previous and Next buttons (write none), marks the current link `aria-current="step"`, writes "Completed", "Current" or "Up next" under each step, sets the page title to "App: Analyze (step 2 of 6)", describes the step heading by its position, builds "Step 2 of 6: Analyze" with a progress bar and the "On this page" list from the step's `.step-box` headings (`[data-steps-toc]`), and shows the buttons. The full markup, the rules and the event are in Marin UI's `docs/components.md`, "Steps layout". A short flow inside one feature uses a row of `.tab-button` items above the content.
- **Step flow.** In a step-by-step flow, Next is the main action: `<button type="button" class="primary" data-icon-end="arrow-right">Next: coverage</button>`. Keep the words, name the next step in lowercase, and let the shell draw the arrow. Previous sits to its left as a quiet icon button: `<button type="button" class="action-button" data-icon="arrow-left" aria-label="Previous: details" title="Previous: details"></button>`, 44 px square. The first step has no Previous and the last has no Next. The shell sizes the arrow at 1rem beside the words (App Shell 1.23.0 and later); an app on an older release sizes it itself.
- **Danger.** Add `.is-danger` to an `.action-button` that deletes or discards: it turns red on hover and focus.
- **Menu button.** An icon `.action-button.menu-toggle` with `aria-expanded` and `aria-controls`, and the shell's caret (`.menu-toggle__caret`), opens a `.menu-panel`.

## Auditing buttons

`python3 vendor/marinos/audit-buttons.py .` (from inside an app that has installed shell 1.18.0 or later; from this repo, `python3 scripts/audit-buttons.py ../your-app`) lists every button that does not follow the standard: Pico's `secondary`, `outline` and `contrast` classes, `link-button`, and bare buttons. It reads buttons written in HTML, built with `h('button', …)`, and built with `createElement("button")` and a class name. Content that happens to be a button (a calendar event, a name that opens its record) is marked `data-button-kind="content"` and passes. Comments in script are ignored. Add `--fail` to make it exit 1, for a check script. Requirement: `marin-digital-standards/product-design/interaction-design.md`.

## Link context

The shell gives every link an icon and words that say what it does, with no app code: phone, text message, email, file (with its type, and its size when the link has `data-link-size`), calendar, feed, map, or another site. It runs on the page and on every link added later, and again on a link whose words an app rewrites. Links to other sites open in the same tab; only feeds and maps keep a new tab, and say so. MarinOS apps and marincounty.gov count as this site. The full list, the words, and what is left alone (buttons, header, footer, `nav`, tabs, menus, links with their own icon, `data-link-context="off"`) are in Marin UI's `docs/components.md` ("Link context"). `marinLinkContext(container)` is there for a page that needs to run it by hand.

Set `data-link-kind` when the address does not show what the link is (`download?id=4` is `data-link-kind="pdf"`).

An app runs `python3 vendor/marinos/audit-links.py . --fail` in its own check. It lists a `tel:` link in HTML that is not `+1` and ten digits, a plain link that says "opens in a new tab" itself, `target="_blank"` on a link in HTML that is not a feed or map, a line of the app's code that sets `target` to `_blank` (a feed or map link ends the line with `audit-links: allow`), and a phone, email or file link that draws its own icon.

## Copy, download, file reading, text cleaning and upload

Apps call these helpers (App Shell 1.21.0 and later) instead of writing their own. All are on `window`. Use them for anything the person copies out, saves, or brings in.

| Helper | Use |
|---|---|
| `marinCopyRich(text, html)` | Copy for a visual editor, a CMS or an email. Resolves `true` or `false`. |
| `marinCopyText(text)` | Copy plain text. Resolves `true` or `false`. |
| `marinDownload({content, name, type, bom})` | Save a file. `type` comes from the name. A CSV starts with a byte-order mark unless `bom: false`. |
| `marinReadText(file)` | Read a file as text. Resolves `{text, encoding}`. |
| `marinDecodeText(bytes)` | The same for bytes you already have. |
| `marinCleanText(value)` | Plain characters for output that goes to a CMS, a URL or a CSV. |
| `marinUpload({button, input, accept, maxBytes, multiple, onFile, onMessage})` | A Browse files button and drop anywhere on the page. |

**Copy and Download list the same three formats, in the same order: Text, HTML, Markdown.** `marinContentFormats(root)` reads a page and returns `{ text, html, markdown }`: headings, paragraphs, lists, tables and links, with no classes, styles or scripts. It leaves out `<marin-actions>`, `.doc-updated`, `.heading-anchor`, `nav`, `script`, `style` and anything marked `data-no-copy`. `<marin-actions>` ("Action buttons") draws Copy and Download from them. A page whose content is data (a note, a report) builds its own strings and gives them to the group as `formats`. Copy Text copies rich text for pasting into a visual editor; Copy HTML and Copy Markdown copy the source. The address is copied by Share's **Copy link**.

**Rich copy puts exactly the HTML you give it on the clipboard.** Do not copy a rendered element (a hidden `contenteditable` that you select and `execCommand("copy")`): the browser then adds this page's fonts, sizes, colors and bold weights as inline styles, and a CMS turns a bold heading into `<strong>`. Build clean HTML (`h2`, `p`, `ul`, `li`, `a`, no classes, no styles) and pass it to `marinCopyRich`. `marinCopyRich` uses the browser's copy event, which puts exactly the HTML you give it on the clipboard (the asynchronous Clipboard API sanitizes HTML, and one app found a title losing its link that way), then falls back to the asynchronous Clipboard API. When both fail, show the text in a box for the person to copy by hand. Show the result in the page's status line ("Copied.") and say nothing when nothing was wrong.

**Downloads are UTF-8.** `marinDownload` adds the byte-order mark to a CSV so Excel reads accents and apostrophes correctly. Pass a string, a Blob or a typed array.

**Files that are not UTF-8 are read as Windows-1252.** A file saved from Excel stores a curly apostrophe as one byte, which a UTF-8 reader shows as "\ufffd". `marinReadText` reads valid UTF-8 as UTF-8 and everything else as Windows-1252, so the text never holds a replacement character that the helper made. An app that must not guess (Marin CSV) keeps refusing files that are not UTF-8 and tells the person to save the file as CSV UTF-8.

**`marinCleanText` is opt-in.** It changes curly quotes to straight ones, non-breaking and zero-width characters to plain spaces or nothing, repairs text read with the wrong encoding (`â€™`), and turns a replacement character between two letters into an apostrophe. Use it where the output goes to a CMS, a URL or a CSV. An app that shows text keeps its typographic quotes. Do not show a message about it.

**Upload** uses one pattern in every app:

```html
<article class="app-card upload-panel">
  <h2>Upload</h2>
  <p id="upload-help" class="app-help-text">Drag and drop a <code>.csv</code>/<code>.xlsx</code> file anywhere on this page, or use the browse button.</p>
  <div class="app-actions">
    <button id="browse-files" type="button" class="action-button" data-icon="upload">Browse files</button>
  </div>
  <input id="file-input" class="visually-hidden" type="file" aria-label="Upload a file" aria-describedby="upload-help" accept=".csv,.xlsx">
  <p id="file-status" class="app-help-text" role="status" aria-live="polite"></p>
</article>
```

```js
marinUpload({
  button: document.querySelector("#browse-files"),
  input: document.querySelector("#file-input"),
  accept: [".csv", ".xlsx"],
  maxBytes: 10 * 1048576,
  onFile: async (file) => load((await marinReadText(file)).text),
  onMessage: (text) => { status.textContent = text; },
});
```

The shell script is deferred, so call `marinUpload` inside a `DOMContentLoaded` listener when your script is inline in the page (the other helpers are used from event handlers, which run later). The heading is "Upload". The sentence names the file types as `.csv/.xlsx` and says where to drop. Add "Your file stays in this browser." when it is true. The helper shows a "Drop a file to upload" layer while a file is dragged over the page, passes the first file when several are dropped and says so, and sends the same plain messages for a wrong type ("Unsupported file type. Upload .csv or .xlsx.") and a file that is too large ("That file is too large. The limit is 10 MB."). Put the messages in the page's status line.

**Copy and Download menus.** When there are several formats, use one button that opens a menu (`.menu`, `.menu-toggle`, `.menu-panel`), the same as the logo downloads in Marin Brand. List the formats in the order Text, HTML, Markdown, and use the same order in Copy and Download. The menu items are `button[data-button-kind="menu-item"]`.


## Search

`<marin-search>` (2.26.0 and later) draws every search: the box, the count, the results, the matching and the keyboard. The rules and the list format are "Search" in Marin UI's `docs/components.md`. An app writes no search script, markup or CSS.

| Attribute | What it does |
|---|---|
| `mode` | `home` (the default): the best 8 results, the app's own first (in MarinOS, the best match first); Enter opens the results page. `page`: the results page, with every result in groups, for `?q=` in the address, and Share, Bookmark and Print. `set`: a document set's list page. `nav`: a document set's left navigation, names only. |
| `for` | What the results replace while there is text in the box (a selector). |
| `label` | The search landmark's name ("Search Marin Docs"). |
| `sources` | For `home` and `page`: what to search. `search-sources.json` when left out; it follows `vendor/marinos/search-sources.schema.json`. |
| `results` | For `home`: the results page. `search.html` when left out. |
| `src` | For `set` and `nav`: the set's own list, `[{ n, p, h, t }]`, with addresses from the list's own folder. |

To add a search to an app:

1. Write `search-sources.json` beside the home page. An app's name goes in `app`; a list that opens another app names it in its own `app`. MarinOS also names its `catalog`, so each listed app's `searchIndex` is searched under that app's name.
2. Put `<marin-search for="#collections" label="Search Marin Pulse"></marin-search>` above the home page's cards, with no `<marin-actions>` on that page.
3. Add `search.html`: the home page's head, header and footer, with `title-heading="false"` on the header (so "Search" is the one h1) and `app-url="./"` on the footer (so About and the other links open the home page), the tab title "Search | Marin Pulse", and in `main.container.app-main` only `<h1 class="page-title">Search</h1><marin-search mode="page" label="Search Marin Pulse"></marin-search>`.
4. Add `python3 vendor/marinos/audit-search.py . --fail` to `scripts/check.sh`. It lists search code of the app's own, a missing results page and a `search-sources.json` that breaks the schema.

Pressing a result keeps the typed words in `sessionStorage` for the page it opens when it is on the same domain (nothing is added to the address). A result on another domain carries them after `#` (`#marin-search=…`), which the shell takes out of the address as soon as that page loads. That page marks each word that starts with one inside `[data-search-highlight]` (else `#start`, else `#main`), skips navigation, asides, actions and the pager, scrolls to the first mark (or stays at the section the address names), and lets Escape clear the marks. The words are read once and for two minutes.

## Auditing shared helpers

`vendor/marinos/audit-shared-helpers.py` lists the places an app still does its own copy, download, file reading or upload:

```bash
python3 vendor/marinos/audit-shared-helpers.py .
```

It only reports, so it does not stop a check. Add `--fail` once the app has adopted the helpers. Third-party libraries (a `libs/` or `lib/` folder, `.min.js` files) are skipped. When code has a reason to do its own (Marin CSV refuses a file that is not UTF-8 rather than guess), put a comment containing `marin-shared-helpers: allow` and the reason on that line or the line above.

## Automatically provided infrastructure

On initial load, the shell:

- inserts a “Skip to main content” link when one is not already present;
- sets `tabindex="-1"` on `main#main` when absent;
- inserts a visually hidden `#app-status-message` inside `main#main` when absent (an app whose people need to read its messages writes the element itself; the shell shows the one it added only when a copy fails);
- publishes `window.MarinAppShell.version` and `window.MarinAppShell.marinUiVersion`;
- sets version data attributes on the root `<html>` element; and
- dispatches `marinos:shell-ready` with the two versions in `event.detail`.

A missing `main#main` produces a console warning.

Until `<marin-app-header>` is drawn, what follows it is hidden, so nothing is painted and then pushed down. It shows after three seconds if the script never runs, and nothing is hidden without scripting. A `<marin-search>` keeps its place.

**Content that loads later.** `main#main` is at least a screen tall, so a growing page moves only the footer, out of sight. When data fills a block that has more after it inside `main`, put `data-loading` on the block in the HTML and remove it once the block is filled or has failed:

```html
<section id="start" data-tab-section="start" data-loading>Loading App name…</section>
```

**The Filters button on a phone.** The button sits in a column of its own beside the first row of the results (an app's tabs). The shell reserves that column (2.75rem, the button's size) from the start (App Shell 2.12.4 and later), so the first row is the same width before and after the button is drawn. An app that puts real content in its page at build time (see "Large data: the first items in the page" in `marin-ui/docs/components.md`) needs nothing from its own CSS.

## Install, offline and update messages

For an app with `pwa:` in `marin.yml` (see "Install, offline and updates" in `docs/integration.md`), the shell adds one status line, `<div class="marinos-pwa" role="status">`, as the first thing in `main#main`. It is empty until there is something to say, so screen readers announce each message:

- offline, in words for the app's offline mode;
- "You're back online.", for 8 seconds;
- "A new version of this app is ready." with an **Update now** button. With `<body data-unsaved-work>` on the page, the button says to save first and does not reload.

The line is in the page, not fixed over it, so it never covers what has focus. Its colors come from Marin UI tokens, in light and dark. An app does not style or move it.

## Accessibility markup check

`python3 vendor/marinos/audit-a11y.py . --fail` lists skipped heading levels, a card list that script fills with nothing above it but the page title (put a visually hidden `h2` before it), form fields with no name, and pages with no `main`, and notes `@import` style sheets and scripts in the head that block the page. A card title takes the heading level the page needs (Marin UI draws `h2` and `h3` card titles the same). It reads the app's files, not markup a script adds, so also test the running app.

## Record list

A `[data-record-list]` element loads a JSON file and draws the records that match as the result cards the apps use (see "Cards"), available from App Shell 1.24.0. It lets one app's records appear on another app's page without a copy of that app's code. It loads the first time it becomes visible, using the same `hidden` check as the Updates feed, so it works inside a tab section. Key numbers and charts (below) load the same way, and a file used by several of them on one page is fetched once.

```html
<section id="reach" data-tab-section="reach" hidden>
  <div data-record-list data-app-name="Reach" data-noun="engagements"
       data-src="https://marincountygov.github.io/marin-reach/data/engagements.json" data-records="records"
       data-match="agencies" data-value="Community Development Agency"
       data-title="eventName" data-meta="date,location" data-card-status="status" data-text="project" data-sort="date"></div>
</section>
```

| Attribute | Meaning |
|---|---|
| `data-src` | Required. The JSON address. It can be on another site that allows reading it. `{date:-29}` is the UTC date 29 days ago and `{date:0}` today. |
| `data-records` | Dot path to the list of records. Leave out when the file is the list. |
| `data-match`, `data-value` | Keep a record when this field equals the value, or contains it when the field is a list. Leave out to draw every record. |
| `data-exclude` | `field=value`. Drop the records whose field equals the value (or lists it), before anything is drawn or counted. Key numbers and charts take it too. Use it to leave out one kind of record, such as `sourceType=social`. |
| `data-title` | Required. The field shown as the card heading. |
| `data-link` | A field holding an http or https address. The heading becomes a link to it. |
| `data-link-template` | Instead of `data-link`: an address with `{field}` parts filled from each record (values are encoded), such as `https://example.org/app/?engagement={id}`. Use it when the target app opens one record from its address. |
| `data-meta` | Comma-separated fields shown under the heading, joined by a dash. `field:words` adds words after the value (`redirects:visits` reads "5 visits"). |
| `data-hidden-path`, `data-hidden-text` | A flag that, when true, withholds the list and shows the text instead, for a service that hides small counts. |
| `data-text` | A field shown as a short description under that line. |
| `data-card-status` | A field shown as the card's status. |
| `data-sort`, `data-sort-order` | Sort field, and `desc` (default) or `asc`. |
| `data-limit` | Most cards drawn. Default 24; the status line says how many were left out. |
| `data-empty-text` | Said instead of "No … found." when nothing is left to draw. Use it when a filter (`data-match`, `data-exclude`) can leave a list empty for a reason a person cannot see. |
| `data-src` with several files | Several addresses separated by spaces: their records are joined (a file that cannot be read is skipped unless none can). `data-unique` names the field that makes two records the same one, so a record in two files is drawn and counted once. Key numbers and charts take both. |
| `data-columns` | `2` or `3`: draw the cards in that many columns on a wide screen, one on a narrow one. Pick a `data-limit` that is a multiple of it so the last row is full. |
| `data-group`, `data-group-link`, `data-group-date`, `data-group-noun` | One card for each value of a field (an array field counts each value) instead of one for each record: the value as the heading, how many records it has (`data-group-noun` names them) and the dates they span (`data-group-date`). `data-group-link` is the address the heading links to, with `{value}` replaced by the value. Newest first. Use it for a list of campaigns drawn from their events. |
| `data-timeframe` | The date field. The status line then says how far back the records go, from the oldest: "(last week)", "(last month)", "(last 3 months)" or "(since Jan 5, 2026)". |
| `data-app-name`, `data-noun` | Words for the status lines: "Loading Reach…", "2 engagements.", "No engagements found.", "Couldn't load Reach right now." |

Field names can be dot paths. Values are always set as text, never as HTML. A `YYYY-MM-DD` value is shown as a long date, and a full date and time as the short form the console shows ("Nov 2, 4:12 PM", Pacific time). `marinCard` draws the cards. Tested by `tests/browser_record_list.py`.

## Key numbers

A `[data-key-numbers]` element shows a few numbers as the apps' stat cards (`.mm-stats-kpis`). They are either numbers a service already added up, or numbers counted from the records. It loads the first time it becomes visible.

```html
<div data-key-numbers data-app-name="Links"
     data-src="https://example.org/api/summary?from={date:-29}&to={date:0}"
     data-fields="period_redirects:Visits,tracked_links:Links"
     data-hidden-path="meta.suppressed" data-hidden-text="Too few visits to show."></div>

<div data-key-numbers data-app-name="Mentions" data-src="monitors/marin-cda.json" data-records="items"
     data-compute='[["count","Mentions"],["unique","Unique sources","source"],["count","Social","sourceType","social"]]'></div>
```

`data-src` is required, with `data-fields` or `data-compute`. `data-fields` is `field:Label` pairs; a field is a dot path under `data-path` (default `data`). `data-compute` is a JSON list counted from the records (with `data-records`, `data-match` and `data-value` as in the record list): `["count","Label"]` counts the records, `["count","Label","field","value"]` counts those whose field equals the value, and `["unique","Label","field"]` counts the different values. `data-hidden-path` names a flag; when it is true the numbers are withheld and `data-hidden-text` is shown, for a service that hides small counts. Numbers get thousands separators, and values are set as text.

## Charts

**Every chart comes from the shared component, and no app draws its own.** `marincharts.js` draws it as SVG, with no outside library. It ships in the App Shell beside `marinos.js` (`vendor/marinos/marincharts.js`; the source is Marin UI's `shared/marincharts.js`), and the shell loads it when the first chart is shown, so a page with no chart never fetches it. Marin UI's `charts.html` shows every kind.

**No app carries a chart library.** The shell no longer reads `data-chart-lib`: a chart that names it is drawn by `marincharts.js` and shows a warning to remove it. `python3 vendor/marinos/audit-charts.py . --fail` (in an app's `scripts/check.sh`) lists a chart library's file or license (`chart.min.js`, `CHART_LICENSE.md`, D3, ECharts, Highcharts, Plotly and the like), a page or script that loads or imports one, `data-chart-lib`, `window.Chart` and `new Chart(`, and a chart library in `package.json` or `THIRD_PARTY_NOTICES.md`. A line that has to keep one has `audit-charts: allow` and the reason on it or the line above. `sweep-apps.py` runs it on every repo and lists a `scripts/check.sh` that does not run it. Marin Budget, on hold, keeps its older shell and its copy of Chart.js until it moves.

### In HTML: `[data-chart]`

```html
<div class="mm-stats-grid">
  <div data-chart data-app-name="Mentions" data-src="monitors/marin-cda.json" data-records="items"
       data-chart-title="Mentions over time" data-kind="line" data-date="publishedAt" data-bucket="day"></div>
  <div data-chart data-app-name="Mentions" data-src="monitors/marin-cda.json" data-records="items"
       data-chart-title="Top sources" data-kind="bar" data-group="source"></div>
</div>
```

| Attribute | Meaning |
|---|---|
| `data-src`, `data-records`, `data-match`, `data-value` | As for the record list. |
| `data-chart-title` | Required. The card heading, and the start of the chart's name for screen readers. |
| `data-kind` | `line` (default) counts records per day or month; `bar` ranks values, as horizontal bars. |
| `data-date`, `data-bucket` | Line. The date field, and `day` (default) or `month`. Days and months with nothing stay on the line as zero. Days are Pacific. |
| `data-group`, `data-top` | Bar. The field to rank (a list field counts each value) and the most bars (default 10). |
| `data-sum` | Add up this field instead of counting records, for rows a service already added up by day. |
| `data-axis` | The first column's name in the chart's table, CSV and JSON. Default "Date" for a line, "Name" for bars, "Label" for amounts. |
| `data-series-name` | The column name of the counts. Default the app's name (`data-app-name`). |
| `data-hidden-path` | As for key numbers. When the flag is true the chart is left out, since the key numbers beside it say why. |
| `data-unit` | Optional. What the value axis counts, when the title does not say it ("Mentions per day", "Percent of households"). Shown beside the axis and in the table's caption. |
| `data-table="none"` | Leave out the Data table under the chart. Only when the same numbers are in a table right beside it. |
| `data-empty-text` | Words for a chart with nothing to draw. |
| `data-hide-empty` | Hide a chart drawn from records when there is nothing to draw, instead of saying so. Use it for a teaser chart above a list that already says it is empty. |
| `data-inline` | Instead of `data-src`: the id of a `<script type="application/json">` in the page that holds the amounts (below). Nothing is fetched but `marincharts.js`. |
| `data-kind="columns"` or `"bars"` | With `data-inline`: vertical columns, or horizontal bars. Both start at zero. |
| `data-kind="pie"`, `data-stacked` | Not drawn yet: the chart shows its empty words and a warning. They come with Marin Budget's move. |

**Amounts the page already holds** (a budget) are drawn from a block in the page, so the chart and the table beside it come from the same figures:

```html
<script type="application/json" id="types-spec">{"labels": ["Salaries and Benefits", "Services and Supplies"],
  "series": [{"name": "FY 2025-26", "values": [16125624, 4611103]}, {"name": "FY 2026-27", "values": [17890809, 4911771]}],
  "format": "currency", "unit": "Dollars"}</script>
<div data-chart data-inline="types-spec" data-chart-title="Expenditure by type" data-kind="columns"></div>
```

`format` is `currency` (axis and bar values in $K, $M and $B, the readout and the table in whole dollars, a minus sign for decreases) or `number`. `unit` is the optional axis label. There is no `summary` option: the sentence under the title is made from the numbers (below). A missing value is `null`, never zero: a line has a gap and the table says "No data".

A `[data-chart]` box is empty until the shell runs, then its card's chart area is an empty `div` until `marincharts.js` loads. Hold both in the app's CSS, by kind: `[data-chart]:empty` at about the whole card's height, and `[data-chart] > .app-card > div:empty` at about the chart's (Marin Pulse, on a phone: 19rem for a line, 18rem for a few budget bars, 28rem for ten bars, 24rem for columns, and more on a wide screen).

### In JavaScript: `marinChart`

For a chart that changes with filters. The app draws the card and its heading; the chart goes in the element. Calling it again with new data redraws the same chart.

The element is empty until the chart code has loaded, so hold its space in the app's CSS with a `min-height` near the drawn chart's height, on `:empty` (Mentions: 20rem for a line, 25rem for ten bars). Without it the cards below jump when the chart arrives (Mentions' Stats: layout shift 0.27 without it, 0.09 with it).

```js
const chart = await marinChart(element, {
  title: "Top sources",
  kind: "bars",                // "line", "bars" or "columns"
  labels: ["Marin IJ", "Point Reyes Light"],
  series: [{ name: "Mentions", values: [120, 85] }],
  format: "number",
  unit: "Mentions",              // optional axis label
  table: true,                 // false only when the same numbers are in a table beside it
  axis: "Source",
});
```

A series may also have `margins` (a margin of error for each value, drawn as a line with caps and given as "± n" in the table) and `texts` (each value's label as words, such as "52.4%"). `chart.rows()` gives the table, `chart.picture()` a PNG and `chart.svgText()` an SVG file; the shell's Copy and Download use them.

### What every chart does

- **The result in words, made from the numbers.** A sentence under the title says what the chart shows: each series' total, a line's total and its peak, or the largest value and how many are shown ("Largest: Novato at 61.2%, of 30 shown."). Code writes it from the data on every redraw. It is never written by hand or by AI, and an app cannot pass one: a written sentence goes stale when the data changes. The same rule holds for the readout.
- **Data table.** Under every chart is a closed "Data table" (a native `details`), with the same numbers in a table that sorts by any column. It opens for printing and closes after. It is left out of Copy (the chart's own Copy and Download have the numbers). `data-table="none"` or `table: false` removes it, only when the same table is right beside the chart.
- **Values.** Bars show their value at the end. Columns show it when it fits. A chart draws at most 100 bars or 800 points; past that it draws the first ones and says "Showing the first 100 of 230."
- **Readout.** Every chart has a readout that works with a mouse, a tap and the arrow keys (Home and End too). Escape closes it. It names the point, where it is ("3 of 30") and, on a line, the change from the point before ("up 4 from Nov 2", "same as Nov 2"), all worked out from the data. The chart is one tab stop with a thick focus outline, not one per point, and the readout is spoken.
- **Words.** Long names wrap onto more lines and are never cut off. When a name cannot fit under its column, every few labels are shown and the readout and table hold them all. The words are 7:1 on the card.
- **Size and color.** The chart is drawn again when its width, the text size or the color scheme changes, and when a chart drawn while hidden is shown. Nothing is lost at 320 pixels wide or 200% text: bars put their names above them when there is no room beside.
- **Names and tables.** The SVG is `role="img"`, named by the title and described by the sentence. The Data table holds the same numbers and is refilled on every redraw.
- **Unit.** With a `unit`, columns and lines show it above the value axis and bars show it under the numbers, wrapped when long.
- **Series colors** are `--app-chart-1` to `--app-chart-6`: County palette colors only (`marin-digital-standards/brand/color.md`), each 3:1 or more on a card in light and dark. Light mode is Blue, Black, Brown, Green, Red, Dark Gray; dark mode is the dark-mode accent, Gold, Dark Gray, Green, Red, Light Gray, since Black fails on the dark card and Light Gray and Gold fail on white. In light mode the first three also differ in lightness. `scripts/check-contrast.js` fails a color that is off the palette or under 3:1. Use the fewest series the question needs.
- **Named directly, not by color alone.** Several lines are named at their ends, level with their last point, when there is room; otherwise a legend names them. The first group of columns names its series under each column, and the first row of bars beside each value ("FY 2025-26: $16M"), with a legend in the same order as the bars. Each line also has its own dash. No texture fills, gradients or 3D. In Windows high contrast mode, marks and words take the system colors.
- **Copy and Download.** Put `<marin-actions context="chart" for=".chart-block" expand=".chart-block">` on the block that holds the chart: Copy offers Image, Text, Markdown and JSON, and Download PNG, SVG, CSV and JSON. Every chart has Copy, Download and Fullscreen: never limit them with `actions`, and always set `expand` (`audit-actions.py` lists a chart that does not). The picture and the SVG file have the card's background and the title above the chart, so they explain themselves when pasted. Copying all the charts of a page is an item of the page's Copy and Download menus (Charts, Charts (PNG)), never a separate button.
- **A chart in a report or another preview is the same chart**, from `marinChart`, never drawn another way.
- **Safe.** Data reaches the page only as text (`textContent`, never `innerHTML`); the chart works under a policy of `script-src 'self'; style-src 'self'`.
- **No animation**, no zoom or pan, and no other kinds (area, donut, scatter).

Tested by Marin UI's `tests/marincharts.test.js` (the layout: zero, missing, negative, all the same, one value, very large, 57 labels, long names, several series, narrow) and the App Shell's `tests/browser_charts.py` (values, keyboard, pointer, every Copy and Download format, 320 px at 200% text, dark mode, high contrast, redraw after hidden, a strict content security policy, axe-core).

## Sub-tabs

A `[data-subtabs]` group inside a tab section splits it into panels. It holds a `[data-subtabs-nav]` of links and `[data-subtab]` panels; each link is `#` plus a panel's `id`, and a link to the tab section itself means the first panel.

```html
<section id="mentions" data-tab-section="mentions" hidden>
  <div data-subtabs>
    <nav data-subtabs-nav aria-label="Mentions sections"><a href="#mentions">Home</a><a href="#mentions-stats">Stats</a></nav>
    <div id="mentions-home" data-subtab>…</div>
    <div id="mentions-stats" data-subtab hidden>…</div>
  </div>
</section>
```

One panel shows at a time: the one the hash names, or contains an element the hash names, else the first. The nav marks the current link with `aria-current="page"`. A hash that names a panel opens its tab section without the shell scrolling to it. Record lists, key numbers and charts in a hidden panel load when it is first shown. Available from App Shell 1.24.0.

## Filter column

An app lists its filters in `filters.json` and the shell draws the column. Put `<div class="search-side" data-filter-column="filters.json" data-filter-name="things"></div>` inside a `.search-layout`; no filter HTML belongs in the page. Reset is only in the filter column, beside its title: no Reset button, link or text in the results, the toolbar or a "no results" message. The file follows `vendor/marinos/filter-panel.schema.json` (search; groups of type `checkbox`, `nested-checkbox`, `radio`, `select` or `date-range`). The element dispatches `marin-filter-ready` and `marin-filter-change` (`detail.state`, `detail.source`), keeps the choices in the address (`q` and each group's `param`), and has `filterState`, `setCounts(groupId, {value: n})`, `setValue(groupId, value)`, `setResults(count)` and `reset()`. Put `<marin-results>` in the same `.search-layout` and call `setResults(count)` after filtering; the line shows the count and the narrowing choices and says them once (see "Results line"). The words "Filter", "Search" and "Reset", the order, the spacing, the scrolling and the accessibility are the shell's. The full reference is "Filter column" in Marin UI's `docs/components.md`.

**Matching and counts (2.1.0).** Give each group a `field` (the record field it matches, a dot path) and the search `fields`, and `column.filter(records, {skip})` returns the records that fit the search and every group with a choice (OR inside a group, AND across groups). `column.matchesRecord(record, {skip})` tests one record. After filtering, `column.updateCounts(records, {extra, skip})` puts a count beside every choice that leaves out its own group; `extra(record)` is the app's own test (a time window, a tab) applied to every count. `search.match` is `"phrase"` (default) or `"words"`. A group with no `field` is left to the app.

`python3 vendor/marinos/audit-filter-column.py . --fail` lists a hand-written column and any `filters.json` that breaks the schema. Mark a panel that is not a filter (a list of steps) with `data-filter-column-exempt="steps"` on its `aside`.

## Reports

`window.marinReports` (2.3.0 and later) makes a report from plain data and draws it as HTML, text, Markdown, a standalone page, CSV rows and a report file, and reads a report file back. It has no DOM access, so it runs in tests. An app builds the section screens; the core turns the sections into the document, so the preview, Copy and Download cannot differ. The model and the calls are in `docs/reports.md`.
