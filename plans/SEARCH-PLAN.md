# One search for every MarinOS app: plan

Status: step 1 built 8 December 2026 (Marin UI 1.59.0, App Shell 2.26.0, standards, skills, template). Step 3 (Marin Pulse) and the Marin Docs part of step 4 built the same day. All four decisions approved. Marin Budget is out until the owner says it is ready.

The rules as built are "Search" in Marin UI's `docs/components.md`; the setup steps are "Search" in this repo's `docs/components.md`.

## Goal

Search looks and works the same in every app, from one shared component. Results sit under the name of the app they open.

## Where it applies

| App | Search today | Change |
|---|---|---|
| MarinOS | Home page | Shared search, new results page |
| Marin Docs | Home page, document set pages, left navigation | Shared search, new results page; set searches stay in place and use the shared matching |
| Marin Pulse | Home page | Shared search, new results page |

Not included, because they filter a list: Mentions, Learn, Jobs, Software, Census, Emergency, CSV and Meeting Meter. Marin Budget has a search, and is on hold. Census changes only the list it gives MarinOS.

## What is wrong today

1. **Headings name a kind, not the app.** Census results say "Statistics". The word is typed into `marin-os/assets/app.js` and `marin-census/scripts/build_data.py`. The same guide pages are "Guides" in MarinOS and "Engage Marin Playbook" in Docs.
2. **Four copies of the code.** MarinOS, Docs (two) and Pulse have near-identical copies; Budget has a fifth, different one. Budget matches letters anywhere in a word; the others match the start of a word.
3. **Only Budget has a results page.** The standard calls for `search.html?q=`. Elsewhere the search is not in the address, so it cannot be shared and is lost on reload.
4. **Enter does two things.** It opens the first result in MarinOS, Docs and Pulse, and the results page in Budget.
5. **Some results cannot be reached.** Only the first 60 are listed, with no way to get the rest. Headings still count them all, and a whole group can drop out.
6. **A failed load looks like no match.** If a list does not load, the page says "0 results".
7. **Results are hard to tell apart.** "Health and Human Services" shows twice: one is the department, one is the service area.
8. **Another app's results can come first.** A search for "health" in Docs lists Pulse organizations above the regulations.
9. **Small drift.** All four boxes have placeholder text, which the standard does not allow. Group headings are h3 in MarinOS and h2 elsewhere. Budget has its own copy of the CSS. Lists are downloaded again on every visit.

## The standard

### Home page

- Label "Search", the box, no placeholder, no action buttons.
- Typing shows the best 8 results in place of the cards, then a link: "All 55 results".
- Enter opens the results page. Down and Up move through results. Escape clears the box and brings the cards back.

### Results page (`search.html?q=health`)

```
Search                                      h1

Search
[ health                              x ]

55 results / matching "health"
[ Share ] [ Bookmark ] [ Print ]

Marin Pulse (32)                            h2: the app's name
------------------------------------------
Health and Human Services (100)             link, code
Department                                  kind, and what it is part of
The Department of Health & Human ...        text, matched words marked
------------------------------------------
Public Health
Division of Health and Human Services
------------------------------------------
[ Show all 32 ]

Marin Docs (22)
...
```

- Same page frame as the home page (`main.container.app-main`). Tab title: `health | Search | Marin Docs`.
- **Headings are app names.** An app that searches only itself (Pulse) uses kinds instead (Organizations, Programs).
- **Order:** in an app, its own results first. In MarinOS, the app with the best match first.
- Each group lists 10, then "Show all N". Counts always match what can be reached.
- No Sort: the order is best match.
- Three lines at most for a result, on every screen size: name; kind; text.
- **No match:** `0 results / matching "xyz"` and a link to the home page.
- **Loading:** "Loading results…". **Failed:** "Search could not load. Try again." with a button, never "0 results".
- The address keeps the search, so Share, Bookmark, Back and reload work.
- The count is read to screen readers after a pause in typing, not on every key.

### Matching

- Every typed word must start a word in the name, other names, code or text. Case and accents do not matter.
- Exact name or code first, then names that start with the words, then other names, then text.

### Search inside a document set

Stays in place (it is a narrow search of one set). It uses the same matching, count line and result layout. The left navigation still lists names only.

## How it is built

- **`<marin-search>`** in the App Shell draws the box, the short list and the results page, and does the matching. Apps write no search code or CSS.
- **`search-sources.json`** in each app names the lists to search, checked against a Marin UI schema, the way `filters.json` works.
- **Headings come from `search-sources.json`.** It names this app, and the app of any list that opens another one. MarinOS takes names from `catalog.json`. No list needs a new field for this.
- **`w` in a search list** says what an entry is and what it is part of ("Division of Health and Human Services"), so look-alikes can be told apart.
- **MarinOS gets a built list** of its apps, pages and projects. Today it reads its tabs from the open home page, which a results page cannot do. Apps marked unlisted stay out.
- **Census** changes kind "Statistic" to "Place" and "Measure".
- **`audit-search.py`** lists hand-written search code, search CSS and placeholder text. The sweep runs it on every repo.
- Lists use normal browser caching, and load when a person first uses the box.
- Marin Budget's lists stay inside Marin Budget, behind its sign-in. MarinOS does not read them.

## Build order

1. **Done: shared rules and code**
   - marin-ui: layout, CSS, schema; one "Search" section in `docs/components.md` in place of the four separate passages.
   - marin-app-shell 2.26.0: `<marin-search>`, matching, `audit-search.py`, tests. Remove the `.home-search` rules; apps keep their installed copy until they upgrade.
   - marin-digital-standards: "Search" in `product-design/interaction-design.md`, and a change note.
   - marin-skills: `marin-app-builder` and `seo-and-search`. marin-app-template: `docs/development.md`.
2. **Lists** (short): marin-data splits "what it is" (`w`) from the description (`d`) in `build_search_index.py`; marin-census changes its kinds. Ship both with or after the MarinOS change in step 4, or the old MarinOS search shows the new kinds as headings.
3. **Done: first app,** marin-pulse. Its `search.html` and `tests/browser_search.py` are the ones to copy. Its test that every result opens a page found five service areas with wrong addresses, fixed in marin-data.
4. **Other apps:** marin-docs (done), marin-os. One pull request each. Delete the old search scripts, CSS and tests.
5. **Close:** run the sweep until it lists nothing, then delete this plan and the built `marin-os/plans/HOME-SEARCH-PLAN.md`.

Merge first, in order: marin-ui, marin-app-shell (then tag 2.26.0). Apps come after the tag.

## Done when

- "novato" in MarinOS shows "Marin Pulse" and "Marin Census" headings, and "Statistics" appears nowhere.
- The same search gives the same layout in all three apps, at phone and desktop widths.
- A copied results link opens the same results.
- Every counted result can be reached.
- A blocked list shows the failed message.
- Keyboard, screen reader and contrast checks pass.
- `audit-search.py` lists nothing in any repo except marin-budget (on hold).

## Later, if wanted

- Everyday words: "trash" finds Zero Waste Marin, "permits" finds Community Development. A short list in marin-data that the County reviews.
- Add Learn, Software and Jobs to MarinOS search, each with its own list.

## Decisions

1. App names as headings where a search covers more than one app; kinds in Pulse. Approved.
2. Enter opens the results page everywhere, instead of the first result. Approved.
3. Docs keeps showing Pulse results, below its own. Approved.
4. Both "Later" items wait until this is done. Approved.
