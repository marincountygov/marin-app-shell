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

- App Shell 2.11.1: no heading link on a visually hidden heading.
- App template 2.0.21.
- Meeting Meter, CSV, Docs, Pulse and Budget: upgraded and fixed. Budget preloads its chained style sheets on the home and
  search pages instead of relinking every page. `results-line.js` stays blocking because later scripts need it. Docs and
  Pulse inner pages still use `@import`; PageSpeed did not measure them.

Jost stays a `.ttf`: converting it saves about 14 KB on the wire and changes a file path every app depends on.

## Shared layer updates left

- `marin-skills`: `marin-app-builder` gets the rules in the template's "Accessibility and loading" section and the audit
  command. Check `accessibility-review` and `quality-assurance-skill`.
- `marin-digital-standards`: add the rules to `accessibility/testing.md` and the related standard, with a dated entry in
  `changes/`.

## Order

1. All other apps: upgrade the shell, run the audit, fix what it finds. Jobs, QR and Links: write `#app-status-message`
   in the HTML if people need to read its messages. Zipper: the audit finds nothing to fix.
2. `marin-ui`: install the new shell, which also clears its font check.
3. `marin-skills` and `marin-digital-standards`.
4. Run PageSpeed again on the five apps and compare with the table above. Spot-check two untested apps. Test Budget's
   dashboard after logging in.
