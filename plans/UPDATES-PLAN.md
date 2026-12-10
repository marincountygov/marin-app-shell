# Updates pages plan

Written 2026-12-10. Delete this file once the work is built and merged.

## Goal

Every app's Updates page lists its merged pull requests, newest first. Each one shows:

- the pull request title, as a link to the pull request
- the date it merged
- a short list of what changed

All titles and list items use plain language, active voice, about an 8th-grade reading level. The page shows 10 at first, and a button adds 10 more at a time, up to 100.

Examples today:

- https://marincountygov.github.io/marin-os/#updates
- https://marincountygov.github.io/marin-mentions/#updates

## What is wrong now

The shell code is in `src/marinos.js` (the `[data-updates-repo]` block, about line 4866).

- It reads **commits**, not pull requests. One pull request shows up as several cards, and the title links to a commit.
- Commits pushed straight to main by robots show up with no details: "Update tech data", "Update accessibility scores", data syncs.
- Many commits have no body, so the card has a title and nothing else.
- Titles carry file names and technical words: "marin.yml", "App Shell 3.5.0", "Markdown, CSV, JSON".
- GitHub cuts long titles at 72 characters, so some end in "…" and the rest spills into the body ("Charts copy and download their data too (Markdown, CSV, JSON), and a …").
- Every pull request body also holds the unfilled template checklist ("## Summary / Describe the change." and a list of empty checkboxes). Reading bodies as-is would put that checklist on the page.
- It fetches 15 commits and shows at most 10. There is no way to see more.
- Nothing checks the words before a pull request merges.

## The fix

### 1. Shell: read merged pull requests (marin-app-shell)

- Fetch `GET /repos/{owner}/pulls?state=closed&base=main&sort=updated&direction=desc&per_page=100`. One request, same rate limit as today (60 an hour per visitor, no key).
- Keep only pull requests with `merged_at`, sorted by `merged_at`, newest first. Keep at most 100.
- Card: `<h3>` title linked to the pull request `html_url`, then the merge date, then a `<ul>` of updates.
- Where the list comes from, in this order:
  1. The bullets under a `## Updates` heading.
  2. If there is no such heading: the top-level `- ` bullets in the body, leaving out checkboxes (`- [ ]`, `- [x]`), headings and HTML comments.
  3. If there are no bullets: the sentences of the first paragraph before any heading (today's prose split, kept).
  4. If none of these: no list. The check in step 3 stops this from happening on new pull requests, and step 5 fixes old ones.
- Drop the template boilerplate on sight ("Describe the change.", checklist sections) so old pull requests never show it.
- Keep the title cleanup that strips "fix:" style prefixes, and keep Copy on each card as it is now.
- Show 10, then add 10 at a time with the same button the shared search already uses (`list()` near line 4699: "Show more (10 of N left)", then "Show all N"). Move that button into a small shared helper so search and Updates draw it from one place. Focus moves to the first new card.
- Status line stays "{App name} release notes." Empty text becomes "No updates yet." Error text stays.
- Robot commits pushed straight to main drop out on their own, since they are not pull requests.
- Update `docs/components.md` (Updates section), `CHANGELOG.md`, the browser tests that read the Updates list, and bump `SHELL_VERSION` to 3.8.0.

### 2. Pull request text standard (marin-digital-standards)

- New page `content-design/release-notes.md`, and a dated note `changes/2026-12-xx-updates-pages.md`. The rules:
  - Title: one plain sentence, active voice, starts with a verb, 72 characters or less, no period, no "…".
  - Body: a `## Updates` heading, then 1 to 5 bullets. Each bullet says what a person using the app will notice, in one short sentence.
  - No file names, code names, version numbers, tool names or words like "refactor", "commit", "repo", "schema", "CSS", "JSON", "API". Say what changed for the reader instead.
  - Only changes a reader would notice. Work with nothing visible ("Update the shell") still gets one bullet that says what got better for the reader.
  - No mention of AI tools, no attribution lines.
- Link it from `content-design/plain-language.md` and `README.md`.

### 3. A check that runs on every pull request (marin-app-shell, then every app)

- New `scripts/audit-pr-text.py` that ships in the shell release (`vendor/marinos/`), like the other audits. It reads the title and body and fails when:
  - the title is over 72 characters, ends in "…" or a period, or starts with a "fix:" style prefix
  - there is no `## Updates` list, or it has 0 or more than 5 bullets
  - unchecked template checkboxes are left in
  - a word from the jargon list shows up (file extensions, version numbers, the words above); the list lives in the script and the standard names it
  - the reading level of the title and bullets is above grade 8 (Flesch-Kincaid, worked out in the script with no outside packages)
  - it mentions AI tools or has attribution lines
- Every message says what to change in plain words.
- New workflow `.github/workflows/pr-text.yml` in each app: runs on pull request opened, edited, reopened and synchronize. It passes the title and body through environment variables, never written into the command, so text in a pull request cannot run as code.
- `scripts/sweep-apps.py` lists any app that lacks the workflow.

### 4. Pull request template and how pull requests get written (every app, template, skills)

- Replace `.github/pull_request_template.md` with just:

  ```
  ## Updates

  - 
  ```

  The checklist moves out of the body. Its items are already run by `check.sh` and the audits, or listed in `AGENTS.md`.
- Compare links carry the title and body ready to go: `.../compare/<branch>?expand=1&title=...&body=...` with the `## Updates` bullets, so the pull request opens already filled in.
- Commit messages follow the same rules: a plain subject line, then the same bullets. A pull request with one commit then gets the right text even without the prefilled link.
- Update `marin-skills/app-maintainer/SKILL.md` (a "Pull request text" section), `marin-skills/plain-language-review/SKILL.md` (pull requests and Updates as a target), `marin-app-template` (template, workflow, `AGENTS.md`, `check.sh` notes), and `marin-new-project` so new apps start with all of it.

### 5. Fix the old pull requests (one-time)

- A script in `marin-app-shell/scripts/rewrite-pr-text.py` lists the last 100 merged pull requests in each app and writes a review file (`plans/pr-rewrites/<repo>.md`): today's title and body next to a proposed plain-language title and `## Updates` list.
- The user reads and approves each file. Then the script applies it with `gh pr edit`, one request at a time, 1 second apart, stopping on any rate-limit reply.
- Run the new audit on each rewritten pull request so the old ones meet the same bar as new ones.

## Repos

Apps with an Updates section (template, workflow and shell update in each):

- marin-anonymizer, marin-brand, marin-census, marin-chat, marin-csv, marin-docs, marin-emergency, marin-jobs, marin-learn, marin-links, marin-magic, marin-meeting-meter, marin-mentions, marin-os, marin-pulse, marin-qr, marin-software, marin-zipper

Shared layers:

- marin-app-shell, marin-app-template, marin-digital-standards, marin-skills

Waiting:

- marin-budget stays on hold until the user says it is ready. It picks up shell 3.8.0, the template and the workflow then.

## Build order

1. Done 2026-12-10: marin-digital-standards: release notes rules and dated change note.
2. Done 2026-12-10 (merge, then tag v3.8.0): marin-app-shell: new Updates loader, shared "Show more" helper, `audit-pr-text.py`, `rewrite-pr-text.py`, docs, tests, release 3.8.0.
3. Done 2026-12-10: marin-skills and marin-app-template: rules, template, workflow, test fixtures.
4. Each app, one pull request per repo: install shell 3.8.0, copy the template's `.github/pull_request_template.md` and `.github/workflows/pr-text.yml`, and change the browser tests' fake GitHub data from `/commits` to `/pulls` (see the template's `tests/browser_smoke.py` `PULLS` and `tests/browser_security.py`). Run `sweep-apps.py` until it lists nothing. The pull request for each app must itself pass `audit-pr-text.py`.
5. Old pull requests: review files, user approval, apply.
6. Check marin-os and marin-mentions Updates pages by hand, then delete this plan.

## Checks before done

- Shell tests cover: merged-only filter, order by merge date, the four body sources, template boilerplate dropped, 10 first, "Show more" to 100, focus on the first new card.
- `audit-pr-text.py` has tests with good and bad titles and bodies.
- Each app's `check.sh` and browser tests pass.
- Both example pages show pull request titles, links and bullet lists, with no empty cards.
