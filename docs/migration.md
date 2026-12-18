> **1.2.0 installation:** Use `bash scripts/install.sh /path/to/app`, not a
> manual `dist/`-only copy. Routine upgrades synchronize the shell, hash-verified
> fonts, Open Sans license, shell Lucide assets, and an existing `marin.yml`
> `platform.shell` scalar as one rollback-protected installation. A first-time
> structural migration must explicitly add `platform.shell` before running the
> installer; the installer will not invent that dependency declaration.

# Migrate an existing MarinOS app

This migration is intentionally structural and should be performed once per app.
After this conversion, future compatible updates use the installer to replace
`vendor/marinos/`, synchronize its managed font/icon companions, and update
`platform.shell` rather than rewriting app HTML or CSS.

## 1. Create a branch

```bash
git switch main
git pull --ff-only
git switch -c refactor/marin-app-shell-1.2.0
```

## 2. Declare the shell dependency

Before the first App Shell installation, add one scalar shell declaration to the
app's existing `marin.yml`:

```yaml
platform:
  shell: 1.2.0
```

Preserve the app's other platform metadata for now. The installer requires this
explicit declaration so it cannot silently convert an app that has not completed
the structural migration. Missing, duplicate, or unsupported manifest structures
are rejected before managed files are written.

`templateVersion` may remain temporarily as migration provenance but is no longer
the update mechanism. Remove `platform.marin-ui` from consuming apps because the
shell manifest records its Marin UI baseline.

## 3. Install the shell

From a sibling `marin-app-shell` checkout:

```bash
./scripts/install.sh ../marin-unzipper
```

This creates or replaces:

```text
marin-unzipper/vendor/marinos/
```

The installer also synchronizes the two required fonts, Open Sans license, and six
shell-owned Lucide icons/license at standard `vendor/fonts/` and `vendor/icons/lucide/`
paths. It preserves unrelated files. Do not delete those existing directories.
A sibling `marin-ui` (or explicit `--font-source`) supplies the hash-pinned font bytes.
The installer also validates the declared `platform.shell`; for later upgrades it
updates that scalar automatically to the installed release.

## 4. Replace shared asset references

Remove:

```html
<link rel="stylesheet" href="vendor/pico.min.css">
<link rel="stylesheet" href="shared/app-brand.css">
<script src="shared/app-shell.js"></script>
```

Add:

```html
<link rel="stylesheet" href="vendor/marinos/marinos.css">
<script src="vendor/marinos/marinos.js" defer></script>
```

Keep `assets/app.css` after the shell CSS and `assets/app.js` after the shell script.

## 5. Replace shell-owned markup

Replace the copied MarinOS banner with:

```html
<marin-os-banner></marin-os-banner>
```

Replace the copied application header with:

```html
<marin-app-header
  app-id="APP_ID"
  app-name="APP_NAME"
  app-description="APP_DESCRIPTION"
>
  <template data-icon>
    <!-- Complete SVG from the app-selected local Lucide source, reused in its favicon/catalog -->
  </template>
</marin-app-header>
```

Use the stable MarinOS catalog ID for `APP_ID` when available. This lets the status badge resolve while testing on localhost; deployed apps also fall back to URL matching.

Replace copied About, Security, Accessibility, Tech, and Updates sections with one component:

```html
<marin-app-info
  app-name="APP_NAME"
  repo="APP_REPO"
  security-src="security.json"
>
  <template data-about>
    <!-- Preserve app-specific About content, without the h2 heading. -->
  </template>
  <template data-accessibility>
    <!-- Preserve app-specific accessibility content, without the h2 heading. -->
  </template>
</marin-app-info>
```

Replace the copied footer and Feedback link with:

```html
<marin-app-footer app-name="APP_NAME"></marin-app-footer>
```

The shell inserts the skip link and status region. Remove their copied versions only after confirming the shell-generated equivalents appear.

## 6. Preserve the application workflow

The primary workflow remains app-owned. Wrap it in the default routing section when it is not already:

```html
<section id="start" data-tab-section="start">
  ...
</section>
```

Do not move application-specific controls or results into shell components.

## 7. Remove obsolete shared files

After local review, delete the app-owned copies that the shell replaced:

```text
shared/app-brand.css
shared/app-shell.js
vendor/pico.min.css
```

Retain:

```text
vendor/fonts/
assets/app.css
assets/app.js
security.json
.well-known/security.txt
```

## 8. Serve and review

```bash
python3 -m http.server 8765
```

Review at minimum:

- primary workflow;
- responsive header, outer padding, and menu;
- local Open Sans/Jost requests and actual rendered fonts;
- app icon parity across header, favicon, and the separate catalog;
- About, Security, Accessibility, Tech, and Updates routes;
- footer spacing and links;
- keyboard order and Escape behavior;
- light and dark color schemes;
- browser console and network failures;
- app-specific CSS for accidental shell-selector overrides.

## 9. Validate the pinned release

Run the installer check from the shell repository:

```bash
bash scripts/install.sh ../marin-unzipper --check
```

It verifies managed shell, font, and icon integrity and requires
`vendor/marinos/manifest.json` `shellVersion` to match the app's
`marin.yml` `platform.shell` value.

## Moving to 2.0.0: the filter column

Release 2.0.0 is breaking for an app that has a filter column. The shell install and the filter change go in **one pull request**, never apart.

1. Install the release: `bash scripts/install.sh /path/to/app`.
2. Write `filters.json` next to the page, following `vendor/marinos/filter-panel.schema.json`. The wording comes from there, not from the page: a plural name for each group, an "All …" text (`All departments`, `All statuses`), no placeholder, no search label, no title for the column. Choices come from the app's own data (`options.from`), so no choice label is typed into the page.
3. In the page, replace the whole `.search-side` (the toggle button and `aside.search-sidebar`) with `<div class="search-side" data-filter-column="filters.json" data-filter-name="things"></div>`.
4. Delete the app's own code that builds, fills, resets or reads the column, its address handling for filters, and its CSS copies of the column. Listen for `marin-filter-change` (`detail.state`) and call `setCounts`, `setResults` and `reset` on the element instead. Put `<marin-results>` above the results, and delete the app's own count line, result-count announcement, "no results" text and "active filters" text.
5. Move sort out of the column to above the results.
6. Run `python3 vendor/marinos/audit-filter-column.py . --fail` and the app's own tests. Add the audit to the app's `scripts/check.sh` and CI.

## Moving to 3.18.0: words in word lists

Nothing breaks: an app keeps its typed words until it moves them. To start (marin-app-shell `plans/TEXT-SCHEMA-PLAN.md`):

1. Install the release: `bash scripts/install.sh /path/to/app`.
2. Run `python3 vendor/marinos/audit-text.py . --write-baseline` and commit `text-baseline.json`. Add `python3 "$ROOT_DIR/vendor/marinos/build-text.py" "$ROOT_DIR" --check` and `python3 "$ROOT_DIR/vendor/marinos/audit-text.py" "$ROOT_DIR" --fail` to `scripts/check.sh`.
3. Replace the app's no-JavaScript line and loading line with `data-text="page.noscript"` and `data-text="page.loading"`. Words the app's people need beyond them go in `page.noscriptMore` and `page.loadingMore` in its `text.json`, on a line of their own under the standard one.
4. Move the rest a screen at a time: write `text.json` (and `tabs.json` for a row of tabs), put `data-text` keys in the page and `marinText` calls in scripts, add the `generated text` lines to the head, run `build-text.py .`, then `audit-text.py . --write-baseline` again so the baseline drops. Compare each page's text before and after; only fixed drift may change.
5. When the audit finds nothing, delete `text-baseline.json`.

### 3.19.1

Nothing breaks. An app whose Node tests run its script loads `vendor/marinos/text-core.js` for `marinText` ("In a Node test" under "Text" in `docs/components.md`). Marin Zipper moved first, with no baseline: its page, script, tabs and tests are the example to copy.

### 3.20.0: fields from form.json

Nothing breaks. The shell's list now has `form.required` ("required"): an app with its own `form.required` deletes it, or `build-text.py --check` fails (the shell's wording cannot be changed). To move an app's fields:

1. Write `form.json` (Marin UI `form.schema.json`): a group for each place fields sit together, a field for each control, every word a `form.*` key in `text.json`.
2. In the page, replace the label, control, help line, info button and error line of each field with `<!-- BEGIN generated form: group-id -->` and `<!-- END generated form -->`, and run `build-text.py .`. Keep the field ids, so the app's script finds the same controls.
3. Delete the app's CSS for what the shell now draws (labels, help lines, info buttons, radio boxes, a checkbox label, the words under a slider) and its own code that opens an info panel.
4. Replace the app's own "show an error under a field" code with `marinFieldError(control, words)` and `marinFieldError(control)`. The error line's id is `{id}-error`.
5. A row of fields a script adds and removes stays in the script, with its words from `marinText`. Meeting Meter and Marin QR are the examples to copy.
6. If a browser test takes the page's scripts out to load it another way, keep `<script type="application/json" id="marin-text">`, or the page has no words and every `marinText` call warns. The template's `tests/html_fixture.py` (template 2.0.53) does this; copy it.
