# Marin App Shell

Use shared page parts in MarinOS apps

Marin App Shell is the pinned, locally installed runtime for independent MarinOS
apps. It owns the banner, header, standard information sections, footer, navigation,
shared styling, and shared behavior. Apps own their workflows, content, security
configuration, and app-specific CSS/JavaScript.

## Releases

The current release is in `SHELL_VERSION`. What each release changed, why, and what an app has to do is in [CHANGELOG.md](CHANGELOG.md), newest first; this README does not repeat it. The icon stroke upgrade contract is in [Icon stroke compatibility](docs/icon-compatibility.md).

## Install into an app

Keep this checkout and `marin-ui` beside each other, then run:

```bash
bash scripts/install.sh ../marin-unzipper
```

The target app must already contain a supported `marin.yml` with one
`platform.shell` scalar. The installer updates only that scalar to the release being
installed. It refuses missing, duplicate, or unsupported manifest structures rather
than attempting a first-time structural migration. See [migration](docs/migration.md)
for the one-time conversion of an older app.

The installer automatically synchronizes the required fonts; no separate per-app
font-copy step is needed. For another source location:

```bash
bash scripts/install.sh ../marin-unzipper --font-source /path/to/marin-ui
```

Font sources must match the release's locked byte counts and SHA-256 hashes.
A matching local cache at `fonts/` is preferred over a sibling checkout; an explicit
`--font-source` takes precedence. An incomplete/mismatched cache fails with a clear
error rather than silently substituting another typeface. Prepare a verified
cache (also used by the root demo) when needed:

```bash
bash scripts/sync-fonts.sh ../marin-ui
```

Font binaries are hydrated from local source and ignored by Git. A fresh
checkout needs either a matching local `marin-ui` checkout or a prepared cache.
No script fetches fonts from the network. After installation the **app is fully
self-contained** and needs neither source repository at runtime.

### Managed paths

The installer replaces `vendor/marinos/`, synchronizes only these companion files,
and updates the existing `marin.yml` shell-version scalar:

```text
vendor/marinos/
vendor/fonts/Jost-wght.ttf
vendor/fonts/open-sans/OpenSans-VariableFont_wdth,wght.woff2
vendor/fonts/open-sans/OFL.txt
vendor/icons/lucide/layout-grid.svg
vendor/icons/lucide/chevron-down.svg
vendor/icons/lucide/copy.svg
vendor/icons/lucide/check.svg
vendor/icons/lucide/LICENSE
marin.yml -> platform.shell only
```

Unrelated fonts, app-specific icons, other vendor libraries, `index.html`, app code,
and security files are not changed. Within `marin.yml`, unrelated content,
comments, quoting, line endings, and file permissions are preserved wherever the
supported manifest format permits.

Inspect or verify without writing:

```bash
bash scripts/install.sh ../marin-unzipper --dry-run
bash scripts/install.sh ../marin-unzipper --check
```

`--dry-run` reports the `platform.shell` transition and managed asset changes without
writing them. `--check` verifies the installed shell and companion hashes and also
requires `marin.yml` `platform.shell` to match the installed release. An app that is on
an older release than this checkout passes when its own installed files are intact (checked
against the manifest it was installed with) and the check prints a note that a newer shell is
available, so a new shell release does not make every app's check fail until it is reinstalled.

To see which apps still need the new release, run this from the shell repo. It reads every app checked out next to it and fails for each one that is on an older shell, with the install command to run:

```bash
bash scripts/check.sh --apps
```

`--apps` also runs `scripts/sweep-apps.py --fail`: this release's `audit-footer.py`, `audit-header.py`, `audit-links.py`, `audit-actions.py`, `audit-descriptions.py` and `audit-charts.py` against every repo checked out next to this one, plus a check that each repo's `scripts/check.sh` runs them, and for a repo with a `home.json`, `build-home.py --check` and its line in `scripts/check.sh`. It runs `audit-results.py` on every repo and lists a repo with a filter column whose `scripts/check.sh` does not run it. It runs `audit-pwa.py` on every repo and lists a repo with `pwa:` in its marin.yml whose `scripts/check.sh` does not run it. It also lists a workflow that runs `playwright install --with-deps` instead of using Playwright's container, a container job with no `timeout-minutes`, and a container tag that differs from the repo's `playwright==` pin. It runs `audit-dependencies.py` on every repo, with the approved list in `marin-digital-standards`, and lists a repo that does not run the shared checks. Run `python3 scripts/sweep-apps.py` on its own before a roll-out to get the whole list of fixes at once, and again at the end: done means it lists nothing.

A damaged install, a `marin.yml` that names a different shell than the one installed, or an app
newer than this checkout still fails. It does not
claim icon/catalog parity, deployment, accessibility, or security review has been
completed.

### Checks every repo shares

Two checks run on GitHub straight from this repo's `main`, so a change here reaches every repo at once. An app calls them from `.github/workflows/shared-checks.yml` (copy it from the app template):

- `.github/workflows/dependencies.yml` runs `scripts/audit-dependencies.py`: outside code must be on the approved list (`marin-digital-standards/security/dependencies.md`).
- `.github/workflows/accessibility.yml` runs `scripts/scan-a11y.py`: axe-core on the app's pages, in light and dark.

To run them by hand, with `marin-digital-standards` next to this repo:

```bash
python3 scripts/audit-dependencies.py ../marin-magic
python3 scripts/check-advisories.py          # published flaws in the approved list (weekly in marin-os)
python3 scripts/scan-a11y.py ../marin-magic
```

### How an install works

All inputs are checked and staged before replacement. The manifest update is part
of the same rollback-protected installation and is committed last after the managed
assets are prepared. Handled filesystem errors and interrupts roll back managed
paths and the original manifest. This is not a filesystem-wide atomic transaction:
a power failure or forced kill can leave a `.marinos-install.*` backup directory
and `.marinos-install.lock`. Stop concurrent work, inspect the lock's
`transaction.txt`, and recover the saved `old/` paths before removing them. Never
automatically delete a leftover backup or another process's lock.

## Minimal integration

```html
<link rel="stylesheet" href="vendor/marinos/marinos.css">
<link rel="stylesheet" href="assets/app.css">
<script src="vendor/marinos/marinos.js" defer></script>
<script src="assets/app.js" defer></script>

<marin-os-banner></marin-os-banner>
<marin-app-header app-name="APP_NAME" app-description="APP_DESCRIPTION" app-id="APP_ID">
  <!-- Supply template[data-icon] from the app's vendored Lucide SVG. -->
</marin-app-header>
<main id="main" class="container app-main">
  <section id="start" data-tab-section="start"><!-- App workflow --></section>
  <marin-app-info app-name="APP_NAME" repo="APP_REPO" security-src="security.json">
    <template data-about><p>App-specific About content.</p></template>
  </marin-app-info>
</main>
<marin-app-footer app-name="APP_NAME"></marin-app-footer>
```

Use one app-selected Lucide icon consistently in its header, favicon, and catalog
entry. A missing custom icon uses the bundled Lucide `layout-grid`, not invented
geometry. The shell does not rewrite app-specific icons or the separate MarinOS
catalog. See [components](docs/components.md) and [integration](docs/integration.md).

## Source layers and reproducible builds

```text
vendor/pico.min.css                    pinned base
vendor/marin-ui/app-brand.css          byte-identical reviewed UI snapshot
vendor/marin-ui/lock.json              provenance and hashes, including fonts
vendor/icons/lucide/                   only the six shell-owned icons + license
src/brand-compat.css                   documented policy corrections pending upstream
src/shell.css                         web-component integration and footer
src/marinos.js                        behavior; icon map generated from SVG files
             -> scripts/build.sh -> dist/
```

The current UI input is an explicit import of the supplied Marin UI 1.33.0 checkout.
The lock records its hashes and provenance. The build uses only these pinned inputs,
never whatever a sibling repo happens to contain.
Font URL rebasing and removal of legacy SVG stroke CSS are counted adapters;
upstream structure changes fail and require review rather than a fuzzy rewrite.

An intentional upstream refresh is separate from an app installation:

```bash
bash scripts/sync-ui.sh ../marin-ui
# Review the locked inputs, compatibility adapters, demo icon parity and metadata.
bash scripts/build.sh
bash scripts/check.sh
```

The source checkout is read-only. If it is a Git checkout, commit/review its changes
before importing. Update `MARIN_UI_VERSION`, `marin.yml`, demo references and docs
when adopting another version; the import updates the version pin and lock but
does not manufacture a completed visual review.

## Validation and local review

```bash
bash scripts/check.sh
bash scripts/check.sh --browser --font-source ../marin-ui
```

The default checks do not mutate `dist/`: they verify reproducibility, input hashes,
brand policy, source/manifest integrity, installer preflight, rollback, preservation
of unrelated files, and deterministic output. Python 3.10+ and Bash are required.
JavaScript syntax checks use Node when available and explicitly report a skip.
No production Node/runtime package manager is introduced.

`--browser` requires Python Playwright, Chromium and real, hash-verified fonts. It
runs an in-memory browser fixture: real local font bytes are loaded via Blob URLs,
then decoded/rendered fonts, header geometry, icons, routes, menus, dark mode and
focus are inspected. It is **not** a localhost navigation, network/CSP or deployed
HTTP test. `tests/browser_http.py` provides a separate HTTP-loading check:

```bash
python3 tests/browser_http.py --font-source ../marin-ui
```

For manual review of this repository, prepare the font cache, then serve the root:

```bash
bash scripts/sync-fonts.sh ../marin-ui
python3 -m http.server 8765 --bind 127.0.0.1
```

Open `http://127.0.0.1:8765/`. Confirm local font requests succeed, the app identity
returns home, information routes work, and the page is usable with a keyboard at
narrow widths in light/dark modes. Keep `font-src 'self'` in consuming apps; the
production CSS contains no `local()`, CDN, Blob, or data font sources.

See [versioning](docs/versioning.md), [migration](docs/migration.md) and
[brand implementation](docs/brand.md). Generated `dist/` is committed unchanged;
never patch vendor files in individual applications.
