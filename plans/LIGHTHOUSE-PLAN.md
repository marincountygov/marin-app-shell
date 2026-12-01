# Lighthouse clean-up plan

Source: PageSpeed Insights reports run 2026-12-01 for Docs, Meeting Meter, CSV, Budget and Pulse.
Delete this file in the change that finishes the work.

## Scores

Performance / accessibility. Best practices and SEO are 100 everywhere.

| App | Mobile | Desktop | Layout shift (mobile / desktop) |
| --- | --- | --- | --- |
| Meeting Meter | 53 / 98 | 76 / 98 | 0.664 / 0.256 |
| CSV | 83 / 94 | 100 / 94 | 0.341 / 0.002 |
| Pulse | 98 / 98 | 93 / 98 | 0 / 0.166 |
| Docs | 99 / 98 | 100 / 98 | 0 / 0.033 |
| Budget | 99 / 98 | 98 / 98 | 0 / 0 |

## Rule for this work

A fix that applies to more than one app goes into the shared layer, not into one app. Every fix is done only when:

1. The shared layer carries it.
2. New apps get it from the template.
3. A check fails if it comes back.
4. The skill or standard says it.

Only fixes that depend on one app's own content stay in that app.

## Where each fix lives

| Fix | Shared home | Kept from coming back by | Apps to change |
| --- | --- | --- | --- |
| Header and banner space reserved before scripts run | App Shell `src/shell.css` | Shell browser test | All, by shell upgrade |
| Status line added by the shell is visually hidden | App Shell `src/marinos.js`, `docs/components.md` | Shell browser test | All, by shell upgrade |
| Card titles use the right heading level | Marin UI card styles and `docs/components.md` | New accessibility audit | Docs, Pulse, Budget |
| Headings do not skip a level | Skill and accessibility standard | New accessibility audit | Meeting Meter, Docs, Pulse, Budget |
| Every form field has a name, including hidden file inputs | Skill and accessibility standard | New accessibility audit | CSV |
| Every page has a visible main landmark | Skill and accessibility standard | New accessibility audit | Budget |
| Space reserved for content shown by script | Skill | Review and re-test | Pulse, Docs |
| No `@import` between an app's own style sheets | Skill | New accessibility audit, report only | Budget, Pulse, Docs |
| Smaller fonts | Marin UI font files, then App Shell | Existing font checks | All, by shell upgrade |

## 1. Layout shift

The only finding that lowers performance scores much. Target: below 0.1.

1. Reproduce each shift locally on a slowed connection before changing anything.
2. Shell: `main` moves on CSV (mobile) and on Meeting Meter and Pulse (desktop). Likely cause, not yet confirmed: the
   banner and header are empty until the deferred `marinos.js` runs. Likely fix: reserve their height before the elements
   are defined. Check at phone and desktop widths, with long app names and with and without tabs.
3. Shell: when a page has no `#app-status-message`, the shell adds a visible one. On Meeting Meter, "Loaded N job
   classifications…" then appears above the app after load, and is the largest paint at 4.4 s. Add it as
   `visually-hidden` instead. First find messages in every app that people must see (for example, an import or copy
   failure) and give them an on-screen status line. Brand and Magic write a visible element in their own HTML; decide
   whether each should stay visible.
4. Meeting Meter mobile: `section#start` moves 0.664. One status line is unlikely to explain all of it. Measure again
   after steps 2 and 3, then fix what is left in the app, or in the shell if the cause is shared.
5. Pulse and Docs: the card grid moves when the hidden search box appears. Reserve its space. If both apps use the same
   home search code, move it into the shell.

## 2. Accessibility

Add one shared audit, `scripts/audit-a11y.py`, built and shipped like the other audits (`audit-h1.py`), with a test. It
reports skipped heading levels, form fields with no name, pages with no main landmark, and `@import` in app CSS. Apps run
it from `vendor/marinos/` in `scripts/check.sh`.

A first static check of all repos on 2026-12-01 found these. It does not see markup added by script.

| App | Finding | Fix |
| --- | --- | --- |
| CSV | `#csv-file-input` has no label | Add `aria-label="Choose a file to open"` |
| Docs | Heading skips on the home page and `guides/` | Fix in the pages and the scripts that build them |
| Pulse | Heading skips on the home page, `service-areas/` and `projects/` | Same |
| Budget | Heading skips on four pages, including `capital/` and `contracts/` | Same |
| Meeting Meter | Headings start at `h3` | `h3` to `h2`, `h4` to `h3` |
| Budget | No main landmark on the password screen, which hides `main` | Wrap the form in `main` in `shared/gate.js`. Budget only |

- Marin UI styles the new card heading level first, so cards look the same.
- Budget's scores describe the password screen. Test the dashboard separately after logging in.

## 3. Load speed

- All apps: the Open Sans font is 281 KB and Jost is a `.ttf`. Subset Open Sans and ship Jost as `.woff2` in Marin UI,
  if the licences allow it, then update the font hash checks.
- Budget: render-blocking files cost 1.65 s on mobile. Link style sheets directly instead of chaining `@import`, and add
  `defer` to `shared/results-line.js` if its callers allow it. `gate.js` stays blocking. Change the build scripts that
  write these links. Apply the same to Pulse and Docs.

Not planned:

- Cache lifetime: GitHub Pages sets 10 minutes and the apps cannot change it.
- Minifying CSS and JavaScript: saves about 30 KB and needs a new build dependency and less readable vendored files.
- Unused CSS and JavaScript: the shell and Tabulator are shared libraries. Splitting them costs more than it saves.
- Render-blocking `marinos.css`: the page needs it before first paint.
- Forced reflow on Pulse desktop: informational only.

## Shared layer updates

- `marin-ui`: card heading styles, fonts, `docs/components.md`, and `templates/app/index.html` (hidden status line).
- `marin-app-shell`: reserved space, hidden status line, new audit, docs, changelog, release.
- `marin-app-template`: hidden status line and `tabindex="-1"` on `main` in `index.html`; run the new audit in
  `scripts/check.sh`; update its tests.
- `marin-skills`: `marin-app-builder` gets the rules above and the audit command. Check `accessibility-review` and
  `quality-assurance-skill`; add a PageSpeed check on phone and desktop with layout shift below 0.1.
- `marin-digital-standards`: add the rules to `accessibility/testing.md` and the related standard, with a dated entry in
  `changes/`.

## Order

1. `marin-ui`: card heading styles, fonts, template.
2. `marin-app-shell`: layout shift fixes, status line, audit. Release.
3. `marin-app-template`.
4. Five tested apps: upgrade the shell and make their own fixes.
5. All other apps: upgrade the shell, run the audit, fix what it finds.
6. `marin-skills` and `marin-digital-standards`.
7. Run PageSpeed again on the five apps and compare with the table above. Spot-check two untested apps.
