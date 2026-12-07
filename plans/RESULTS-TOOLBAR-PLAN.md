# One toolbar on results pages

## Rule

A results page (a list or table with a count line, usually beside a filter column) has one toolbar above the results. It holds Sort (when the list sorts), any layout choice, then the page's one group of action buttons. There is no separate action button line at the top of the page.

- The group is `<marin-actions context="page" for="…the results…">`. It must be the page context: with any other, the shell adds a page group back at the top.
- It always has Share, Bookmark and Print, plus Copy, Download, RSS and Expand where they work.
- A home page with a search box has no action buttons.
- Other pages keep the group below the H1.
- A results list offers Sort wherever another order helps.
- Examples in place today: `marin-emergency/index.html` and the Marin Budget list pages.

## Affected pages

| Page | Today | Change |
|---|---|---|
| Mentions, Latest | Page line on top, second group in the toolbar | One page group in the toolbar; add Print |
| Jobs, home | Page line on top, results group outside a toolbar, Sort as two dropdowns | One toolbar with Sort and one group; keep the CSV and JSON downloads |
| Census, Places | Page line on top, Sort and a second group in the toolbar | One group in the toolbar; the single-place view keeps Share, Bookmark and Print in its own toolbar |
| Software, home | Page line on top, no toolbar | Add the toolbar above the list and move the group into it |
| Learn, home | Page line on top, no toolbar | Same as Software, below the "Catalog" heading |
| Budget, 122 department account pages (`budget/accounting/departments/*.html`) | Page line under the title, second group above the table | One group in the table toolbar; change `scripts/build-spending.js` and rebuild |

## Search home pages: remove the buttons

OS, Docs, Pulse and Budget (`index.html`). Remove the page group. On OS this also removes it from the About, Projects, Tech and other tabs on the same page.

## Add Sort

| List | Sort choices | Opens on |
|---|---|---|
| Mentions, Latest | Newest, Oldest | Newest |
| Jobs | Title A to Z, Z to A, Maximum yearly pay high to low, low to high (replaces the two dropdowns; other sort fields go) | A to Z |
| Software | Name A to Z, Z to A | A to Z |
| Learn | Catalog order, A to Z, Z to A | Catalog order |

No change: Census, Emergency and the Budget lists already have Sort. Department account tables sort by their column headers. Search results grouped by kind and report builders get none.

## Already correct

Emergency, and Budget's `budget/`, `budget/accounting/`, `budget/fy2025-26/`, `capital/projects.html` and `contracts/`.

## Not results pages (unchanged)

- Step or document tools with a side column: Spec, Anonymizer, Magic, Engage Marin Playbook
- Report builders: Budget `reports/`, Census Reports, Mentions Reports
- Budget `search.html` and `budget/funds.html`
- Pages about one thing (capital project, fund, organization)

## Shared changes (built, waiting for merge)

`marin-ui` 1.57.0, `marin-app-shell` 2.24.0 (placement, audit, tests), `marin-digital-standards`, `marin-app-template` and `marin-skills`.

## Order for what is left

1. Merge `marin-ui`, then `marin-app-shell`, and tag shell 2.24.0. Merge the other three in any order.
2. One PR each for Mentions, Jobs, Census, Software, Learn, Budget, OS, Docs and Pulse: new shell copy, page change and Sort. Test each page once.
3. Final sweep, then delete this plan.

## Limits of the check so far

Pages were checked from their markup and one desktop load of each main page. Other tabs, narrow screens and script-drawn views were not all loaded. Emergency has uncommitted work and is left alone.
