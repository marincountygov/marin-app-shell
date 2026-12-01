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

## 1. Layout shift

The only finding that lowers performance scores much. Target: below 0.1.

1. Reproduce each shift locally on a slowed connection before changing anything.
2. `main` moves on CSV (mobile) and on Meeting Meter and Pulse (desktop). Likely cause, not yet confirmed: the banner and
   header are empty until the deferred `marinos.js` runs. Likely fix, in `src/shell.css`: reserve their height before the
   elements are defined. Check at phone and desktop widths.
3. Meeting Meter mobile: `section#start` moves (0.664). Cause not confirmed. One confirmed contributor: the page has no
   `#app-status-message`, so the shell adds a visible one, and "Loaded N job classifications…" appears above the app
   after load. That text is also the largest paint, at 4.4 s. Fix: add the element with `class="visually-hidden"` to
   `index.html`. Check that import and copy failures still show on screen somewhere. One line of text is unlikely to
   explain the whole shift, so measure again afterward.
4. Pulse and Docs: the card grid moves when the hidden search box appears (0.036 on Pulse). Show the box in the HTML or
   reserve its space.

## 2. Accessibility

| App | Finding | Fix |
| --- | --- | --- |
| CSV | `#csv-file-input` has no label | Add `aria-label="Choose a file to open"` |
| Docs, Pulse | Card titles are `h3` directly under `h1` | Change to `h2`, keeping the current look |
| Meeting Meter | Headings start at `h3` | Move `h3` to `h2` and `h4` to `h3`, keeping the current look |
| Budget | No main landmark | The report measured the password screen, which hides `main`. Wrap the form in `main` in `shared/gate.js` |

- The same card markup is in marin-os and marin-brand (`scripts/build-all.js`). Check both. marin-os also has
  `scripts/check-catalog-sync.js`, which reads the card markup.
- Budget's scores describe the password screen, not the dashboard. Test the dashboard separately after logging in.

## 3. Load speed

Worth doing:

- Budget: render-blocking files cost 1.65 s on mobile. `styles.css` uses `@import`, which chains requests. Link the style
  sheets directly and add `defer` to `shared/results-line.js` if its callers allow it. `gate.js` stays blocking.
- All apps: the Open Sans font is 281 KB and Jost is a `.ttf`. Subset Open Sans and ship Jost as `.woff2`, if the font
  hash checks and licences allow it.

Not planned:

- Cache lifetime: GitHub Pages sets 10 minutes and the apps cannot change it.
- Minifying CSS and JavaScript: saves about 30 KB and needs a new build dependency and less readable vendored files.
- Unused CSS and JavaScript: the shell and Tabulator are shared libraries. Splitting them costs more than it saves.
- Render-blocking `marinos.css`: the page needs it before first paint.
- Forced reflow on Pulse desktop: informational only.

## Order

1. App fixes: CSV label, headings, Meeting Meter status line, Budget landmark and style sheets.
2. Shell release: reserved header space, then fonts. Roll out to all apps.
3. Run PageSpeed again on the five apps and compare with the table above.
