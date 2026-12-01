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

## Done

The fixes are in Marin UI 1.45.0, App Shell 2.12.0, the app template, the apps, `marin-skills` and
`marin-digital-standards` (`product-design/loading.md`). All apps are on App Shell 2.12.0.

## Results, mobile, 2026-12-01 after release

| App | Performance | Accessibility | Layout shift |
| --- | --- | --- | --- |
| Meeting Meter | 79 | 100 | 0.013 |
| CSV | 100 | 100 | 0 |
| Pulse | 100 | 100 | 0.001 |
| Docs | 99 | 100 | 0 |
| Budget (password screen) | 99 | 100 | 0 |

The web font is not preloaded: the live apps measure no meaningful shift without it.

## Still to do

1. Meeting Meter: the calculator stays hidden until `data.marincounty.gov` answers, which took 12.9 s in the report
   (speed index 13.2 s). Decide whether to show the calculator at once and fill in job classes when they arrive.
2. Test Budget's dashboard after logging in; the public tool sees only the password screen.

Not planned: cache lifetime (GitHub Pages sets it), minifying, unused code in shared libraries, and render-blocking
`marinos.css`. Jost stays a `.ttf`. Docs and Pulse inner pages still use `@import`; PageSpeed did not measure them.
