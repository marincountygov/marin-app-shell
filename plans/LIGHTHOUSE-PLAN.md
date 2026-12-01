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

- `marin-app-template`: describe `data-loading` in "Accessibility and loading".
- `marin-skills`: `marin-app-builder` gets the rules in the template's section and the audit command. Check
  `accessibility-review` and `quality-assurance-skill`.
- `marin-digital-standards`: add the rules to `accessibility/testing.md` and the related standard, with a dated entry in
  `changes/`.

## Data-load shifts

Fixed in App Shell 2.12.0 (and `data-loading` in Learn) for Reach, Learn, Mentions, Census and Jobs. The other apps get
2.12.0 with their next shell upgrade.

`marin-ui`'s own site still shifts 0.15 on phone. The cause is the web font swapping in, not data (0 with fonts blocked).
Preloading the font in each app's HTML would fix it, and CSV's and Docs' smaller shifts of the same kind. Not decided.

## Order

1. `marin-skills` and `marin-digital-standards`, with the template.
2. Run PageSpeed again on the five tested apps and compare with the table above. Spot-check two others. Test Budget's
   dashboard after logging in.
