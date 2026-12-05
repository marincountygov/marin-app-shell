# Action buttons plan

One shared component draws every Copy, Download, Share, Bookmark, Print, RSS and Expand button in every app, on every page. Apps say what they want and where. The shell decides the order, the look, the menus, the wording, the messages and the accessibility. No app writes these buttons by hand.

Status: steps 1 (marin-ui 1.54.0), 2 (App Shell 2.21.0), 3 (standards, skills, template), 4 (marin-docs, marin-pulse, marin-budget, marin-brand on App Shell 2.21.2), 5 (Sort: marin-ui 1.55.0, App Shell 2.22.0, standards, skills, template, marin-budget) and 6 (all apps on App Shell 2.22.1; App Shell 2.22.2 keeps a dialog's card messages in the dialog) and 7 (marin-qr, marin-magic, marin-zipper, marin-anonymizer and marin-spec on App Shell 2.22.2; App Shell 2.22.3 lists hand-built Copy and Download menus and Copy buttons) and 8 (marin-os on App Shell 2.22.3) built; step 9 not started. Delete this file once every step is built.

Step 4 added to the shell (2.21.2): a format an app describes (`{ label, as, fileName, make }`), a format's own failure words (`marinMessage`), and Copy that leaves the buttons out of copied content. A tool whose title is hidden makes its toolbar group the page group (Marin Budget's tools). The apps in steps 6 and 7 can use the same.

## Decisions

- Share is a menu (Copy link, Email, and the phone's share sheet where there is one). It replaces the lone Copy link button. This reverses the "never Share" rule.
- Print is its own button. "Print or save as PDF" comes out of every Download menu.
- Every action button is an icon only, in every group and at every width (changed in step 5; the page and results groups first had a word beside each icon on wide screens).
- Bookmark adds the page to the browser's own bookmarks by giving the steps for the device. The app saves nothing.
- View is Expand: Budget's fullscreen, moved into the shell.
- Every page has an action group below its H1.

## Where things stand today

- The shell already has the parts: `.action-button`, `.action-group`, `.menu`, `data-action="share"` (Copy link), `[data-copy-value]`, `marinFormatMenus` with Text, HTML and Markdown, `marinDownload`, `marinCopyRich`, and Lucide icons for copy, download, link, share, printer, rss, maximize and minimize.
- Expand exists twice, built differently:
  - Budget: `marin-budget/shared/table-fullscreen.js` and the `.is-expanded` CSS in `shared/styles.css`. It works on tables, charts, results and tools (`data-fullscreen-target`). It swaps the icon from maximize to minimize, renames the button "Fullscreen" or "Exit fullscreen", keeps focus inside, closes with Escape, returns focus to the button, says "Fullscreen. Press Escape to exit." and falls back to a fixed overlay when the browser refuses fullscreen.
  - Learn slides: `marin-learn/js/viewer/slides.js` calls `requestFullscreen` directly. It does not rename the button, return focus or say anything.
- Each app builds its action buttons by hand, so they drift:
  - Docs: Copy link, Download (HTML, JSON, Print or save as PDF). No Copy.
  - Pulse: Copy (Text, HTML, Markdown, JSON), Copy link, Download (Text, HTML, Markdown, JSON, Mentions).
  - Budget: Copy (Image, Text), Copy link, Download (PNG), Fullscreen, on about 7,300 generated pages.
  - Brand: Copy link only.
  - Mentions: two hand-built `.copy-button`s on each card and an RSS link that greys out with `aria-disabled`.
  - Learn: Print inside a note. CSV, Meeting Meter, Software: hand-built `.copy-button`s.
  - Many pages have no actions at all: app home pages, tool apps, Help and About tabs.
  - Zipper and Unzipper use `eye` for Show password. That is not an action button and stays as it is.
- Messages don't match. The shell alone says "Could not copy.", "Couldn't copy {value} — copy it manually", "Couldn't copy — copy the address bar link instead" and "Link copied" (no period). Some failures say nothing.
- Nobody has Email or Bookmark yet.
- Sort is built by hand in each app, so it drifts too:
  - Sort groups (`.action-group` with `aria-label="Sort"`) with inline SVG icons, because the sort icons are not bundled: Budget's Contracts (4 choices), Capital and the budget tool (Book order and more), Census (Population and Name), Reach ("Sort by date": Newest and Oldest).
  - Table header sort: the shell's `data-sort-key` sorting is used by marin-os, but Mentions and Census wire their own `.sort-button` and `aria-sort` code.
  - Pulse's lists sort with the shell's `data-sort` on the record list and need no change.
  - No app says anything when the order changes. Census and Reach keep `sort` in the address; the others do not.
- The written order today (`marin-digital-standards/product-design/interaction-design.md`) is Copy link, Copy, Download, Print. This plan replaces it.

## Order

Always this order, left to right, whatever order the app lists them in:

1. Copy
2. Download
3. Share
4. Bookmark
5. Print
6. RSS
7. Expand

Sort stays its own group before these (`<marin-sort>`, see "Sort"), then Layout, and Reset sits apart, as today.

## The types

| Type | Control | Icon | Name | What it does |
|---|---|---|---|---|
| Copy | menu button | `copy` | Copy, choose a format | The formats for the context (below). One format means a plain button with no menu. |
| Download | menu button | `download` | Download, choose a format | The formats for the context (below). |
| Share | menu button | `share-2` | Share, choose how | Copy link, Email. On phones that have it, a third item "More ways to share" opens the phone's own share sheet (`navigator.share`). |
| Bookmark | button | `bookmark` | Bookmark this page | Helps the person add this page to their browser's bookmarks. See "Bookmark". |
| Print | button | `printer` | Print or save as PDF | `window.print()`. Its own button, never a Download menu item. The print styles in Docs move into the shell. |
| RSS | link | `rss` | RSS feed | A link to the feed. It opens in a new tab and says so (Link context already does this). |
| Expand | toggle button | `maximize` / `minimize` | Fullscreen / Exit fullscreen | Opens a table, chart, image, presentation, map, results list or tool at the size of the screen, with its own action buttons still above it. Budget's `table-fullscreen.js` moves into the shell, and Learn's slides switch to it. |

### Formats by context

| Context | Copy | Download |
|---|---|---|
| Page or document | Text, HTML, Markdown, Citation (documents only) | Text, HTML, Markdown, JSON (when the page has data) |
| Search results or list | Text, HTML, Markdown (the list as shown) | CSV, JSON |
| Card (one item) | Text, HTML, Markdown | none |
| Table | Text (tab-separated, pastes into a spreadsheet), HTML, Markdown | CSV, JSON |
| Chart | Image, Text (the data) | PNG, SVG, CSV (the data) |
| Image | Image | Original file (PNG, JPG or SVG as it is) |
| Presentation | Text (the slides' words), Markdown | HTML |
| Map | Text (the places listed) | CSV, GeoJSON |
| Section of a page | Text, HTML, Markdown | none |
| Event | Text | Calendar file (.ics) |

Formats are always listed in that order. A format with nothing in it is left out.

## Every page has actions

- **Every page has a page group directly below its H1.** That includes app home pages, Help, About, Security, tool apps and pages about one thing. `audit-h1.py` already makes sure every page has one H1.
- **The shell adds it when the app doesn't.** If a page has no `<marin-actions context="page">`, the shell puts one below the H1 with the actions that work anywhere: Share, Bookmark and Print. An app adds Copy, Download, RSS and Expand where the page has something for them to act on.
- **The audit lists a page whose group the shell had to add,** so each app places its own on purpose. With `--fail`, it fails.
- **Smaller groups go inside the page** for results, cards, tables, charts, images, presentations, maps and sections, as below.

## Where they go and what shows

| Where | Location | Shows |
|---|---|---|
| Page (every page) | One row directly below the H1, with the `doc-updated` line | Always Share, Bookmark and Print. Adds Copy, Download, RSS and Expand when the page has something for them. |
| Search results or list | In the results toolbar, after the Sort group, below the "Showing:" line and above the first result | Copy, Download, Share (the link holds the filters), Bookmark (the page with its filters, since the address holds them), RSS (a feed of this filter, if one exists), Expand |
| Card | Bottom of the card, right-aligned, after `.mm-card__meta` | Copy, Share. Never Download, Bookmark, Print, RSS or Expand: a browser bookmark is for the page that is open, and the card's own page has its own Bookmark. |
| Table | One row directly above the table, never below | Copy, Download, Expand |
| Chart or image | Top right of the figure, on the same line as its caption heading | Copy, Download, Expand |
| Presentation | The slide toolbar | Copy, Download, Print, Expand. Speaker notes stays in its own group. |
| Map | Above the map | Copy, Download, Expand |
| Section of a page (opt-in) | Right of the section's H2 | Copy, Share (a link to the section) |
| Tool app (Zipper, Anonymizer, QR, Magic) | Page group below the H1 like every page | The tool's main Download stays its one solid button, outside the group. |

### Rules for when a button shows

- **Show only what works.** No feed, no RSS. Nothing to save, no Download. Nothing big, no Expand. A button is never greyed out. Mentions' greyed-out RSS link becomes hidden instead.
- **Ready before shown.** A button whose content is still loading stays hidden until the content is there, then shows. Nothing is announced when it shows.
- **One group for each scope.** A page group does not repeat on the results toolbar of the same page. A card's group acts on that card only.
- **Smaller scopes get fewer buttons.** A page has up to seven, results up to six, and a card, table, chart, section or map up to three.
- **No script, no buttons.** The buttons need script, so they start `hidden` and the shell shows them once wired. RSS is a link and shows without script.
- **Not on paper.** The whole group is left off when printing.

## The component

A light-DOM custom element, like `<marin-app-header>`:

```html
<marin-actions context="page" for="article.content" file-name="road-maintenance"
  actions="copy download share bookmark print" feed="feeds/roads.xml"></marin-actions>

<marin-actions context="table" for="#accounts" expand="#accounts-block" file-name="accounts"></marin-actions>
```

- `context`: `page`, `results`, `card`, `table`, `chart`, `image`, `presentation`, `map`, `section`, `event`. Picks the default actions, the formats and the size.
- `actions`: which ones to show, in any order. The shell sorts them. Leave it out to get the defaults for the context.
- `for`: the element whose content Copy and Download read (as `data-formats-for` does today).
- `expand`: the element that Expand opens. It holds the group and what the group acts on, so the buttons stay above it while open (as `data-fullscreen-target` does today).
- `copy`, `download`: change the formats, for example `download="csv json"`.
- `feed`, `share-title`, `bookmark-id`: what those buttons need.
- `label`: the group's name for screen readers. Defaults to "Page actions", "Actions for {card title}", "Table actions" and so on.

Script that builds cards calls `marinActions(container, { context: "card", title, url, provider })`. Generated pages (Docs, Pulse, Budget) write the one element tag in their generators, not the buttons.

The shell renders it into the existing pieces (`.action-group`, `.action-button`, `.menu`, `.doc-action-status`), so the look does not change. The old `data-action="share"`, `[data-copy-value]`, `data-formats-for` and `data-fullscreen-target` hooks keep working for one minor release, then go.

### Bookmark

- Bookmark adds the page to the person's own browser bookmarks. Nothing is saved by the app.
- No browser lets a page add a bookmark by itself (the old "add to favorites" calls are gone from every major browser). So the button tells the person how to do it in the browser they are using, and the browser adds it.
- Pressing it shows the steps in the group's status line, worded for what the shell can tell about the device:
  - Mac: "Press Command and D to bookmark this page."
  - Windows, Linux, ChromeOS: "Press Control and D to bookmark this page."
  - iPhone and iPad: "Tap Share, then Add Bookmark."
  - Android: "Tap the menu, then the star."
  - Anything else: "Use your browser's menu to bookmark this page."
- The page title is the bookmark's name, so every page's `<title>` must name the page first and the app second (`Road maintenance | Marin Docs`). `audit-h1.py` already checks titles; it gets this rule.
- The address already holds filters, sort and layout, so a bookmark of a results page brings back the same results.
- The button is a plain button, not a toggle: the page cannot know whether it is bookmarked.

### Share

- Copy link copies the page address, which already holds the filters, sort and layout.
- Email opens `mailto:` with the page title as the subject and the link as the body. Nothing else is filled in.
- The Share menu replaces today's lone Copy link button.

### Expand

- One shell script, made from Budget's `table-fullscreen.js`, with its CSS (`.is-expanded`, `html.has-expanded`) in `shell.css`.
- Opens with the browser's fullscreen where it can. Where the browser refuses (an iPhone, an embedded page), the element covers the page instead and looks the same.
- While open, the element is a modal dialog named "Fullscreen: {caption or heading}". Tab stays inside it. Escape closes it. Focus goes back to the button.
- The button becomes Exit fullscreen with the `minimize` icon, in the same place.
- A chart is redrawn to fill the screen, and a table scrolls inside.
- Learn's slides, Reach's map and Budget's charts, tables, results and tools all use it.

## Sort

Sort changes what a list shows; the actions act on what it shows. So Sort is its own component beside `<marin-actions>`, not a type inside it: a group of toggle buttons, not a menu. Copy and Download already give the rows in the order on screen.

```html
<marin-sort for=".search-results-list" choices="high low az za" field="Value"></marin-sort>
```

- `choices`: the shell's set, shown in the order given: `newest`, `oldest`, `high`, `low`, `az`, `za`. `default` names the one a page opens on (the first when left out). Each has its icon (Lucide `calendar-arrow-down`, `calendar-arrow-up`, `arrow-down-wide-narrow`, `arrow-up-narrow-wide`, `arrow-down-a-z`, `arrow-down-z-a`) and its name ("Newest first", "Value, high to low", "Name, A to Z"). `field` names what high and low mean ("Population, high to low"). The first choice is the default.
- An app's own choice comes from script: `marinSort(group, { choices: [{ key: "book", label: "Book order", icon: "list-ordered" }, "high", "low"] })`.
- Icon-only, like every action button: the name is the `aria-label` and `title`, 44 by 44 pixels, the pressed one has `aria-pressed="true"` and the `--app-tint` behind it.
- The address keeps the choice as `?sort=key` (left out for the default), so Share, Copy link and Bookmark bring back the same order. A link with `?sort=` presses that choice on load.
- On a change the group says "Sorted by name, A to Z." ("Sorted newest first.") in a status line only screen readers hear, since the list shows the new order, and sends a `marin-sort` event with the key. The app sorts its own data. When the list's items carry `data-sort-{key}` values, the shell sorts them itself and the app writes no code.
- Table headers keep `.sort-button` with `data-sort-key` inside a `th` with `aria-sort`, sorted by the shell. They gain the same message, the same event and, for the one sortable table of a page with no `<marin-sort>`, `?sort=name-desc`, and a table built by script can call `marinSortTable(table)` after drawing.
- Not on paper: the group is left off when printing, like the action groups.

## Messages and errors

Every action tells the person what happened. A success is short. A failure says what went wrong and what to do next. The words are the shell's, the same in every app.

### Where messages show

- Each group has one status line (`.doc-action-status`) next to its buttons. The text shows on screen and is read by screen readers.
- A success uses `role="status"` (polite). A failure uses `role="alert"` (read right away) and an alert icon plus words, so color is not the only signal (1.4.1).
- A message stays until the person's next action in that group. It is not cleared on a timer (2.2.1, 2.2.3 AAA).
- A card's messages go to the results toolbar's status line, naming the item ("Link to Road maintenance copied."). The card does not grow.
- While a fullscreen element is open, its group's status line is inside it.
- The copied check mark on a button lasts 1.5 seconds and is a second signal only. The status line is the message.

### What each action says

| Action | Success | Failure | What happens on failure |
|---|---|---|---|
| Copy | Copied as text. / Copied as HTML. / Copied as Markdown. / Image copied. | Couldn't copy. Select the text below and copy it yourself. | A box opens under the group with the text selected, and focus moves to it. For an image: "Couldn't copy the image. Download it instead." |
| Download | CSV file downloaded. (one for each format) | Couldn't download the file. Try again, or use Copy instead. | Nothing else changes. |
| Share: Copy link | Link copied. | Couldn't copy the link. Select it below and copy it yourself. | The link shows in a box, selected, with focus on it. |
| Share: Email | Opening your email app. | (the page can't tell if an email app opened) | The message adds "If nothing opened, use Copy link." |
| Share: More ways to share | (says nothing: the phone shows its own sheet) | Couldn't open sharing. Link copied instead. | Copies the link. If the person closes the sheet, nothing is said. |
| Bookmark | Press Command and D to bookmark this page. (worded for the device, see "Bookmark") | (no failure: it only gives the steps) | |
| Print | (says nothing: the browser's dialog opens) | Couldn't open printing. Use your browser's Print command. | Only if `window.print` throws. |
| RSS | (a link: the browser opens the feed) | (none on the page) | The build checks that every feed it links to exists. |
| Expand | Fullscreen. Press Escape to exit. / Exited fullscreen. | (no failure: the cover-the-page fallback always works) | |

### Rules for message words

- Plain words, a full sentence, ending in a period.
- Say what happened, then what to do. No "Error:", no codes, no "Oops", no "Sorry".
- Name the format or the item when it helps ("CSV file downloaded.", "Link to Road maintenance copied.").
- Say nothing when nothing needs saying: a cancelled share sheet, the print dialog opening.
- Script errors also go to the console with the action's name, for whoever fixes it. People never see the technical details.
- The words live in one table in the shell, so a change is made once.

## Spacing

Every button stands on its own with space around it, so a person with a tremor, a stylus, a wide finger or a switch can press the one they mean, and a focus ring is never hidden by the next button.

- **Separate buttons, not joined.** Each button has its own border and rounded corners. The joined look (buttons sharing one border with a line between them) goes. Today's `action-group--spaced` becomes how every group looks, and the modifier is removed.
- **Size.** Every button, link and menu item is at least 44 by 44 pixels (2.5.5 AAA). Today's buttons are 36 pixels high.
- **Space between buttons.** At least 8 pixels (0.5rem) side to side, and the same between rows when the group wraps. Together with the 44-pixel size, this is well past the 24-pixel spacing test of 2.5.8.
- **Space between groups.** 16 pixels (1rem) between Sort, the action group and Reset, so it is clear which buttons belong together.
- **Inside a button with words.** 6 pixels between the icon and the word, and 12 pixels of padding on each side.
- **Menu items.** 44 pixels high, full width of the menu, with no gap that makes the pointer fall out of the menu.
- **Focus ring room.** The ring sits 2 pixels outside the button (`outline-offset: 2px`), and the 8-pixel gap leaves room for it, so it is never covered by the next button.
- **On cards.** The same sizes and gaps. The card's buttons are at least 8 pixels from the card's link.
- **Zoom and text spacing.** Sizes and gaps are in `rem`, so they grow with the text. At 400% zoom or 320 pixels wide the row wraps, keeping the same gaps (1.4.10, 1.4.12).
- **One place.** These sizes live in `shell.css` as custom properties (`--action-size`, `--action-gap`, `--action-group-gap`). An app does not change them.

## Accessibility (aim: WCAG 2.2 AAA where it can be met)

- **Real controls.** Actions are `<button type="button">`. RSS and Email go somewhere, so they are `<a href>`.
- **Named groups.** Each row is `role="group"` with an `aria-label` that says what it acts on ("Actions for Road maintenance").
- **Names.** Every icon button has `aria-label` and `title`. A card's buttons name the item ("Copy: Road maintenance"). If a word shows, the name starts with that word (2.5.3).
- **Icons only.** Every action button is an icon with no visible word; its name is its `aria-label` and `title`. WCAG 2.2 AAA asks for a name (1.1.1), 44-pixel targets (2.5.5), 3:1 icon contrast (1.4.11) and a clear focus ring (2.4.13), not visible words.
- **Target size and spacing.** 44 by 44 pixels with at least 8 pixels between (2.5.5 AAA, 2.5.8). See "Spacing".
- **Menus.** Use the shell's disclosure pattern (`aria-expanded`, `aria-controls`), not `role="menu"`. Escape closes the menu and puts focus back on its button. Arrow keys move between items. Tab leaves the menu. A menu never opens on hover.
- **Expand.** A modal dialog with a name, focus kept inside, Escape to close, focus returned, and a spoken message both ways.
- **Messages.** As in "Messages and errors": on screen and spoken, failures right away, no timers, a box to copy by hand when copying fails.
- **Focus.** A visible ring of at least 2 pixels at 3:1, also in forced colors (2.4.7, 2.4.11, 2.4.13 AAA). Focus never lands behind a sticky header (2.4.12).
- **Contrast.** Icons and borders at least 3:1. Words at 7:1 (1.4.6 AAA).
- **Forced colors and zoom.** Buttons keep their borders in Windows contrast mode. The row wraps at 400% zoom and 320 pixels wide without sideways scrolling (1.4.10). Text spacing changes do not clip words (1.4.12).
- **Motion.** The copied check mark changes without animation when the person has set reduced motion.
- **No shortcuts.** No single-key shortcuts (2.1.4).
- **Card links.** Card buttons sit outside the card's link area, so a tap never lands on the wrong one.
- **Language.** Plain words: Copy, Download, Share, Bookmark this page, Print or save as PDF, RSS feed, Email, Fullscreen.
- **Tests.** Axe in each app's check. By hand, once for each context, on the shell demo: VoiceOver with Safari (Mac and iPhone), NVDA with Firefox, JAWS with Chrome, keyboard only, Windows contrast mode, and 400% zoom. Each message, success and failure, is forced and checked to be shown and read.

## Checks

- `scripts/audit-actions.py` (shipped in `dist/`, run by each app with `--fail`) lists:
  - a page with no `<marin-actions context="page">` below its H1
  - action buttons written by hand outside `<marin-actions>`: `data-action="share"`, `.copy-button`, a Copy or Download `.menu`, `data-fullscreen-target`, and `window.print`, `navigator.share` or `requestFullscreen` in app code
  - a "Print or save as PDF" item inside a Download menu
  - a stand-alone "Copy link", "Copy text", "Print" or "Fullscreen" button
  - an RSS link with `aria-disabled`
  - `action-group--spaced`, and app CSS that changes the size, gap, border or radius of `.action-button` or `.action-group`
  - `window.external.AddFavorite`, `sidebar.addPanel` or an app's own bookmark storage
  - a status message written in app code for one of these actions
  - a `<marin-actions>` with an unknown action or context
- Shell tests force each failure (clipboard refused, download blocked, fullscreen refused, share cancelled), check the bookmark steps for each device, and measure that every button is at least 44 pixels with at least 8 pixels between and check its message and focus.
- `audit-buttons.py` stops counting `.copy-button` as a passing class once the old hooks are removed.
- `audit-actions.py` also lists a Sort group built by hand (an `.action-group` named "Sort…" outside `<marin-sort>`), app code that sets `aria-sort` or wires `.sort-button`, and an inline SVG sort icon.
- Shell tests check each sort choice's name and icon, `?sort=` on load and on change, the message, the event, and the shell's own sorting of `data-sort-{key}` items and table headers.
- `sweep-apps.py` gets the new audit.

## Shared layers to update in the same work

- **marin-ui** (step 5): add the Lucide sort icons `arrow-down-a-z`, `arrow-down-z-a`, `arrow-down-wide-narrow`, `arrow-up-narrow-wide`, `calendar-arrow-down`, `calendar-arrow-up` and `list-ordered`, and a "Sort" part in "Action buttons".
- **marin-ui** (done): add the Lucide `bookmark`, `mail`, `share-2`, `image` and `circle-alert` files. Rewrite "Action buttons", "Copy-to-clipboard buttons", "Copy link button" and "Printing a document" in `docs/components.md` into one "Action buttons" section with the messages table. Move the print CSS from `marin-docs/doc-nav.css` into the shared CSS.
- **marin-app-shell**: the component, `marinActions`, Expand (from Budget), the bookmark steps, email and native share, the new spacing, the messages table, the auto-added page group, the audit, `docs/components.md`, a demo page with every context and every message, and a minor release.
- **marin-digital-standards**: replace the order rule and the "never Share" rule in `product-design/interaction-design.md`. Add the placement table, "every page has actions", the spacing rules and the message rules.
- **marin-skills**: `marin-app-builder`, `web-design-standards` and `accessibility-review` point to the component, the messages and the audit.
- **marin-app-template**: a page group below the H1 and the audit in `check.sh`.

## Build order

1. marin-ui: icons, docs, print CSS.
2. marin-app-shell: component, Expand, messages, audit, demo, docs. Tag the release.
3. marin-digital-standards, marin-skills, marin-app-template.
4. Generated apps (generator changes, then rebuild): marin-docs, marin-pulse, marin-budget (also delete `shared/table-fullscreen.js` and its CSS), marin-brand.
5. Sort: marin-ui (sort icons, docs), marin-app-shell (`<marin-sort>`, `marinSort`, header sort message and address, audit lines, tests, demo, docs, minor release), marin-digital-standards, marin-skills, marin-app-template. Then marin-budget moves its three Sort groups (Contracts, Capital, budget tool) and the department table headers to the shell, and drops their inline SVG.
6. Apps with cards, lists and presentations: marin-mentions (cards, RSS, table headers), marin-learn (slides switch to the shell's Expand, note Print), marin-census (Sort group, table headers), marin-csv, marin-meeting-meter, marin-software, marin-jobs, marin-links.
7. Tool apps get their page group: marin-qr, marin-magic, marin-zipper, marin-anonymizer, marin-spec.
8. marin-os: its own pages get the page group. Its table headers already use the shell's sort. No change to the catalog.
9. A later shell release removes the old hooks once the sweep is clean.

## Ideas to consider

- **Hidden action buttons.** A visually hidden `.action-button` (Census's "Skip to the report") needs `min-width: 0; min-height: 0`, or the shell's minimum size makes it a clipped 44 px box.
- **Add to calendar** (.ics) for meeting dates in Pulse.
- **Bulk actions**: when cards are checked (`.mm-card__select`), the results toolbar's Copy, Download and Share act on the checked items only, and the group's name says how many.
- **File size and type** in each Download item ("CSV, 48 KB").
- **Cite** in Copy for every document, with APA and plain formats.
- **Embed** for charts: copy a snippet that shows the chart on another County page.
- **Copy a section link** on every heading, merged with today's `.heading-anchor`.
- **Print a list**: results and tables print as a clean table with the "Showing:" line on top.
