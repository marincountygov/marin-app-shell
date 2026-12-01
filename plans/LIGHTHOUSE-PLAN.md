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

- App Shell: content that arrives with data still pushes the footer and what follows it. Decide whether the shell can
  hold the footer until an app says its data is in.
- `marin-skills`: `marin-app-builder` gets the rules in the template's "Accessibility and loading" section and the audit
  command. Check `accessibility-review` and `quality-assurance-skill`.
- `marin-digital-standards`: add the rules to `accessibility/testing.md` and the related standard, with a dated entry in
  `changes/`.

## Layout shift still to fix

All apps are on App Shell 2.11.1. A local run on 2026-12-01 with slowed scripts still found these, phone / desktop,
when data arrives:

| App | Phone | Desktop |
| --- | --- | --- |
| Reach | 0.66 | 0.76 |
| Learn | 0.60 | 0.16 |
| Mentions | 0.40 | 0.24 |
| Census | 0.22 | 0.08 |
| Jobs | 0.01 | 0.22 |

`marin-ui`'s own site: 0.15 on phone.

## Order

1. Fix the data-load shifts above, in the shell if the cause is shared.
2. `marin-skills` and `marin-digital-standards`.
3. Run PageSpeed again on the five tested apps and compare with the table above. Spot-check two others. Test Budget's
   dashboard after logging in.
