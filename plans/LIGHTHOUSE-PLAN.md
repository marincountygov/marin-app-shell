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

## Done

- Marin UI 1.45.0: `h2` card titles and result groups, hidden status line in the template, Open Sans at 160 KB.
- App Shell 2.11.0: no jump as the header or home search arrives, hidden status line, `audit-a11y.py`.
- Layout shift measured locally with the new shell: 0 on Meeting Meter, Pulse, Docs and MarinOS, 0.023 on CSV (the app
  status badge), 0.01 or less on Budget. Meeting Meter's live `section#start` shift needs a PageSpeed run to confirm.

Still to do in apps when they upgrade:

- Jobs, QR, Links, CSV, Meeting Meter: write `#app-status-message` in the HTML if people need to read its messages.
- Pulse, Docs: use `h2` for result groups in `home-search.js` and for card titles.
- Budget: add visually hidden section headings above the chart cards where an `h3` follows the `h1`.

Jost stays a `.ttf`: converting it saves about 14 KB on the wire and changes a file path every app depends on.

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

## 2. Accessibility

Apps run the new audit from `vendor/marinos/` in `scripts/check.sh`.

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

- Budget: render-blocking files cost 1.65 s on mobile. Link style sheets directly instead of chaining `@import`, and add
  `defer` to `shared/results-line.js` if its callers allow it. `gate.js` stays blocking. Change the build scripts that
  write these links. Apply the same to Pulse and Docs.

Not planned:

- Cache lifetime: GitHub Pages sets 10 minutes and the apps cannot change it.
- Minifying CSS and JavaScript: saves about 30 KB and needs a new build dependency and less readable vendored files.
- Unused CSS and JavaScript: the shell and Tabulator are shared libraries. Splitting them costs more than it saves.
- Render-blocking `marinos.css`: the page needs it before first paint.
- Forced reflow on Pulse desktop: informational only.

## Shared layer updates left

- `marin-app-template`: hidden status line and `tabindex="-1"` on `main` in `index.html`; run `audit-a11y.py` in
  `scripts/check.sh`; update its tests.
- `marin-skills`: `marin-app-builder` gets the rules above and the audit command. Check `accessibility-review` and
  `quality-assurance-skill`; add a PageSpeed check on phone and desktop with layout shift below 0.1.
- `marin-digital-standards`: add the rules to `accessibility/testing.md` and the related standard, with a dated entry in
  `changes/`.

## Order

1. `marin-app-template`.
2. Five tested apps: upgrade the shell and make their own fixes.
3. All other apps: upgrade the shell, run the audit, fix what it finds.
4. `marin-ui`: install the new shell, which also clears its font check.
5. `marin-skills` and `marin-digital-standards`.
6. Run PageSpeed again on the five apps and compare with the table above. Spot-check two untested apps.
