# MarinOS footer clean-up plan

Reviewed against the repos on 2026-12-02. Status: decisions settled 2026-12-02 (section 9). Step 0 (marin-ui icon) pushed on branch `add-message-square-icon`; waiting for it to merge before the shell work starts.

## 1. Goal

Every MarinOS app, on every page (root, nested, generated), shows the same footer: a MarinOS link group, the app's own link group, and one plain feedback link in normal page flow above the footer border. Each app can point feedback at its own form; otherwise the MarinOS form is used.

## 2. What the audit found

The plan assumed an architecture that mostly already exists. The work is smaller than the original draft.

1. **A shared footer already exists.** `marin-app-footer` and `marin-app-feedback` live in `marin-app-shell/src/marinos.js` (about line 732 and 830) with styles in `src/shell.css`. Apps get them through the vendored `vendor/marinos/marinos.js` (shell 2.13.2 in almost every app; marin-os is on 2.13.1, marin-ui on 2.12.0). No new package or framework is needed.
2. **Feedback is already configurable.** `marin-app-feedback` accepts `href` and `label`. The default form URL is a constant in `marinos.js`. What is wrong is the behavior: it is fixed-position, opens a new tab, hides itself with a scroll and resize listener, and is a separate element with `role="complementary"`.
3. **Root cause of the Fairfax gap.** `marin-pulse/scripts/build-organization.js` (line 129) writes its own old-style footer for all generated pages: `<footer class="site-footer">` with a single MarinOS link, plus a hard-coded `<a class="app-feedback">`. It never uses `marin-app-footer`. That affects about 334 generated Pulse pages (places, organization, programs, service areas, projects). Only Pulse's `index.html` uses the component. Fix the generator and regenerate. Do not edit pages by hand.
4. **The app links are in-page anchors.** The shell renders About, Security, Accessibility, Tech and Updates as `#about`, `#security` and so on. These open panels that exist only in the app's root `index.html`. Putting the component on a nested page would produce links that go nowhere. This is a conflict with the original plan, which assumed app-specific URLs could simply be configured. See decision 1.
5. **The MarinOS group is new.** Today the footer shows the app name, the five app links, and one bottom MarinOS link. Only marin-os adds Projects, Status and Quality through `template[data-footer-links]`. The MarinOS destinations already exist on marin-os (`#about`, `#status`, `#projects`, `#quality`, `#security`, `#accessibility`, `#tech`, `#updates`), so the group can be built from absolute URLs in the shell.
6. **Other generators and old footers.**
   - marin-budget (about 7,291 pages) generates through `scripts/budget-shell.js`, which already emits the component.
   - marin-docs has `scripts/shell-chrome.js` converting old footers; 2 files still contain `site-footer`.
   - marin-ui has `templates/docs/index.html` with an old footer.
   - marin-brand has 6 pages with feedback.
   - The `marin-app-template` and `marin-skills` guidance must be updated in the same session.
7. **Existing checks to extend, not replace.** `marin-app-shell/tests/validate_dist.py` already checks the footer runtime markers. `tests/browser_smoke.py`, marin-pulse `tests/` and marin-budget `tests/test_generated.py` cover pages.

## 3. Footer contract

**MarinOS group** (heading "MarinOS"): About, Status, Projects, Quality, Security, Accessibility, then Tech and Updates visually grouped. Absolute URLs under `https://marincountygov.github.io/marin-os/`. Built into the shell, not configured per app.

**App group** (heading is the app name): About, Security, Accessibility, Tech, Updates, in that order.

**Markup:** one `<footer>`, two `<nav>` elements labeled "MarinOS footer" and "{App name} footer", each containing a list of links. No extra landmark around the feedback link.

**Layout:** two columns on desktop, stacked on mobile. Existing colors, fonts and borders are kept. Link targets 44px tall (currently 40px).

**marin-os itself:** it is the platform, so decision 2 applies.

## 4. Feedback

- The feedback link is rendered by `marin-app-footer`, as the last thing before the footer's top border, right-aligned, inside normal flow. Bordered box, Lucide `message-square` icon (already in the shell's icon set), text "Share your {App name} feedback". No `position: fixed` or `sticky`, no scroll listeners, no `target="_blank"`.
- Per-app URL: new optional `feedback-url` attribute on `marin-app-footer`. Resolution in the shell:
  1. Trimmed `feedback-url`, if it starts with `https://`.
  2. Otherwise the default MarinOS form (the existing constant).
  3. A non-empty `feedback-url` that is not valid `https:` is a configuration error: log a component warning and omit the link. Do not fall back silently.
  4. If no default exists, warn and omit.
- The app name comes from the footer's existing `app-name` attribute. Nothing app-specific is hard-coded in the shell.
- Migration: `marin-app-feedback` stays for one shell release as a silent no-op, so no app shows two links while apps move over. It is then deleted from the shell, CSS, docs and every app. `validate_dist.py` fails on two feedback links.
- Dropped from the original plan: prefilled form fields. The Asana form's supported parameters are unknown, and the plan said not to add unsupported ones.

## 5. Nested and generated pages

Add an `app-url` attribute to `marin-app-footer`. The app links become `{app-url}#about` and so on. When the attribute is missing the component keeps today's `#about` behavior, which is correct on the root page. Generators pass a relative value (`../` for pages one level down), so links work under `/marin-pulse/` on GitHub Pages without hard-coding the base path.

If the shell needs the panels to open from a hash on the root page, that already works today (`index.html#about`). Verify it once for each panel.

## 6. Cleanup of old code

- Shell: `MarinAppFeedback` class and `watchFooter`, the `.app-feedback` fixed-position and `data-over-footer` CSS, the `role="complementary"` wrapper, docs in `docs/components.md`, `docs/integration.md`, `docs/migration.md`, the README, and `validate_dist.py` markers that reference the old behavior.
- Pulse: `site-footer` markup and the hard-coded feedback link in `build-organization.js`; `.site-footer` and `.app-feedback` rules in the vendored CSS come from the shell sync.
- marin-docs and marin-ui: remaining `site-footer` templates.
- Each app: the `<marin-app-feedback>` tag.

## 7. Phases

0. **Icon first** (`marin-ui` 1.47.0): the shell can only draw Lucide icons that are hash-locked from marin-ui, and `message-square` is not there. Add it, merge, then run the shell's `sync_ui.py` against the merged, clean marin-ui checkout and add `message-square` to `ICON_NAMES` in `scripts/assets.py`.
1. **Shell** (`marin-app-shell`): new footer, feedback inside footer, `feedback-url` and `app-url` attributes, 44px targets, old feedback code removed, docs and `validate_dist.py` updated, tests for link order, name, override, default, invalid URL, no fixed or sticky, one feedback link. Release a new shell version and verify the PR is merged and `SHELL_VERSION` matches before tagging.
2. **Pulse** (`marin-pulse`): update the generator to use the component with `app-name` and `app-url`, regenerate, add a test that every generated page has the full footer. Required regression page: `places/fairfax.html#about`.
3. **Generators and templates:** marin-docs, marin-ui, marin-budget, marin-brand, then `marin-app-template`, `marin-skills`, `marin-digital-standards` guidance.
4. **All other apps:** sync the new shell through the normal Data and shell sync, remove `<marin-app-feedback>`, and set `feedback-url` only where an app has its own form.
5. **Verify:** `validate_dist.py` and each repo's own tests. For published sites, fetch the live HTML of a root page and a nested page per app and check the footer markup. Run one browser pass on Pulse (desktop and mobile widths, keyboard focus, 200% text, 400% zoom). Do not run browser checks across every repo.

Merge order: shell first, then the repos that generate pages, then the remaining apps.

## 8. Inventory

Fill in during phase 1 of the build. Known now: 22 apps use `marin-app-footer` and `marin-app-feedback` in their root page (anonymizer, app-template, brand, budget, census, csv, docs, jobs, learn, links, magic, meeting-meter, mentions, os, pulse, qr, reach, software, spec, unzipper, zipper, plus the shell demo). Not apps and not in scope: marin-data, marin-digital-standards, marin-skills, marin-tests. marin-learn's editor is excluded. Per-app fields still to record: public URL, repo, nested pages to test, custom feedback URL (none known today), gaps. Any app with a missing destination or repo goes in as a blocker.

## 9. Decisions (settled 2026-12-02: all three recommendations accepted)

1. **Where do app links point on nested pages?** Recommended: back to the app's root panels through `app-url` (section 5). Alternative: give each app real About, Security and similar pages, which is a much larger change.
2. **marin-os footer:** show one group only (its own links, no duplicate MarinOS group), or both. Recommended: one group, and the marin-os app group keeps Projects, Status and Quality.
3. **Where does the per-app feedback URL live?** Recommended: the `feedback-url` attribute on `marin-app-footer` (nothing reads `marin.yml` at runtime). Alternative: also add an optional field to `marin.yml` that generators copy into the attribute.

## 10. Dropped or deferred from the original draft

Skip link, back to top and version link are left alone (the footer already carries the shell version as a data attribute). Prefilled feedback context is dropped. A full per-app status table is produced at the end, not before. The Fairfax link in the draft had a tracking parameter; the clean URL is `https://marincountygov.github.io/marin-pulse/places/fairfax.html#about`.
