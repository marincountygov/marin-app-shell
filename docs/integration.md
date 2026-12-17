> **1.1.1 installation:** Use `bash scripts/install.sh /path/to/app`, not a
> manual `dist/`-only copy. The installer synchronizes the shell, hash-verified
> fonts, Open Sans license, shell Lucide assets, and the app's existing
> `marin.yml` `platform.shell` value as one rollback-protected installation.
> Read the current README for source/cache requirements and recovery behavior.

# Integration contract

## Required document structure

A shell-based app should contain, in order:

1. `marin-os-banner`, unless the app has an approved reason to omit the MarinOS banner.
2. `marin-app-header`.
3. `main#main` containing the application-owned default section and `marin-app-info`.
4. `marin-app-footer`.

The primary application workflow must be inside a named tab section:

```html
<section id="start" data-tab-section="start">
  ...
</section>
```

The first `data-tab-section` in document order is the default when the URL has no recognized hash. Shell-generated information sections share the same routing group.

## Asset order

```html
<link rel="stylesheet" href="vendor/marinos/marinos.css">
<link rel="stylesheet" href="assets/app.css">
<script src="vendor/marinos/marinos.js" defer></script>
<script src="assets/app.js" defer></script>
```

App CSS loads after the shell to support legitimate app-specific rules. App CSS must not redefine shell-owned selectors such as `.app-header`, `.app-footer`, `.marinos-banner`, or their descendants. Scope application rules to application-specific classes or a workflow container.

## Font path contract

The vendored shell lives at `vendor/marinos/`. Its CSS resolves fonts one directory above:

```text
vendor/fonts/Jost-wght.ttf
vendor/fonts/open-sans/OpenSans-VariableFont_wdth,wght.woff2
vendor/fonts/open-sans/OFL.txt
```

The installer verifies and synchronizes these files automatically from the release's
pinned local source. They remain outside `vendor/marinos/`, so URLs are stable and
unrelated fonts are preserved. Missing or mismatched required assets block installation.
Use the installer for each upgrade rather than copying only `dist/`.

## MarinOS addresses

Every MarinOS site (MarinOS itself, `marin-data`, each app) can live on any domain. Its address is written once, as the `url` of its entry in `marin-os/catalog.json`, and its catalog id is its repo name. A site MarinOS does not show has an entry with `"unlisted": true`.

- The shell writes one address, `CATALOG_URL` in `src/marinos.js`. If MarinOS moves, change it and release the shell. `scripts/sync-sites.py --check` fails when it is not the catalog inside the `marin-os` entry.
- `src/sites.json` is the catalog's ids, names and addresses, built into `marinos.js` and shipped as `dist/sites.json`. Write it with `python3 scripts/sync-sites.py` after the catalog changes, then `bash scripts/build.sh`. In the browser, the live catalog replaces it once the MarinOS menu loads it.
- App code never writes another site's address. Read the data address from `window.marinDataUrl` and another site's address from `window.marinSite("<catalog id>")`, which gives `""` for an id the catalog does not have. Let the shell draw links to MarinOS.
- A link to another site in a page names it: `<a href="../marin-anonymizer/" data-marin-site="marin-anonymizer">`. The shell points it at the catalog address and keeps what follows the site's folder (`../../marin-pulse/programs/x.html` keeps `programs/x.html`). The relative `href` is the fallback. Call `window.marinSiteLinks(container)` after adding such links.
- A script that builds pages or data with other sites' addresses in them reads them from `vendor/marinos/sites.json`, and the repo lists what it builds in marin.yml: `platform.catalog-built: index.html search-index.json organization/*.html` (space-separated: a file, a folder ending with `/`, or a pattern with `*`). Build again after installing a shell whose catalog copy changed.
- Install writes every MarinOS address in `security.json` from `dist/sites.json`: an address in a site's folder (`https://<host>/<id>/<rest>`) becomes that site's catalog address plus `<rest>`, and a bare MarinOS domain becomes every domain in the catalog. Then it runs `scripts/sync-security-meta.py --write`.
- `audit-hosts.py` lists hand-written addresses. The app's own address, data IDs (`<site>/id/...`) and the security settings are allowed, and so are the catalog's addresses in files listed in `platform.catalog-built`. A built file with an address the catalog no longer has is listed.
- Any host for `marin-os` must let other sites read `catalog.json` (`Access-Control-Allow-Origin: *`, as GitHub Pages sends), or apps on other domains cannot load it.

## Install, offline and updates

An app can be added to a phone's or computer's home screen, open offline and take updates (App Shell 3.16.0 and later). The rules every app follows (the three modes, what is never saved, updates that never lose work) are in `marin-digital-standards/product-design/home-screen-and-offline.md`. It turns this on in `marin.yml`:

```yaml
pwa:
  install: true        # default true: the app can be added to a home screen
  offline: shell       # none (default) | shell | full
  short_name: Meter    # optional: the name under the icon, 12 characters at most
```

- `offline: none`: can be installed, needs a connection. Nothing is saved.
- `offline: shell`: pages, styles, scripts, fonts and pictures open offline. Data (`.json`, `.csv`, `.yml` and the like) needs a connection.
- `offline: full`: the app's own files and its own data open offline.

Without `short_name`, the name under the icon is `project.name`, or without "Marin ", or its last words that fit (Meeting Meter becomes Meter). `project.name` and `project.repo` are required.

**What install writes.** `bash scripts/install.sh /path/to/app` writes, from `pwa:`:

- `sw.js`, the shared worker (`dist/pwa-worker.js`) with the app's settings and the list of files to save. Never edit it; change `pwa:` and install again. Install refuses to overwrite an `sw.js` it did not write: remove the app's own worker and the code that registers it first.
- `manifest.webmanifest` and the icons in `pwa/` (192, 512, a maskable 512 and a 180 Apple touch icon), drawn from the icon in `catalog-entry.json` in white on Marin blue. Not with `install: false`.

The list of files to save is built from the app's top-level pages: what they link, and the files their styles and scripts name that exist in the app, also from `./` or `../` (a module's `import`). Name a data file in a script in full (`"data/items.json"`), or it is not saved before it is first opened. The worker's version is the shell version plus a fingerprint of the list, so adding or removing a file makes a new version. Commit the written files with the app; GitHub Pages serves them with the next merge.

**In the browser.** `marinos.js` reads `pwa:` from `marin.yml`, adds the manifest and Apple touch icon links to the page, and registers `sw.js` for the app's folder (the folder above `vendor/marinos/`). Pages need no change.

- The network comes first: a connected device always gets the published files. The saved copy is used when the network fails, gives a server error, or takes more than 5 seconds.
- Never saved: requests to other sites (catalog, data address, outside APIs, chat answers, analytics), anything that is not a GET, requests that sign in or ask for part of a file, responses marked `no-store` or `private`, and redirected responses.
- Every cache name starts with the repo name and a colon (`marin-meeting-meter:3.16.0-…`). A new version removes this app's older caches, and caches named `<repo>-v1` that an app made before the shared worker, and never touches another app's.
- One status line at the top of `main#main` (`role="status"`) says when the device goes offline, in words for the mode, and when it is back online. When a new version is ready it offers **Update now**. A new version waits until it is chosen or every window of the app is closed.
- The shell never reloads a page with unsaved work. An app marks it with `<body data-unsaved-work>` while there is work to lose and removes the attribute once it is saved; **Update now** then asks to save first.

**Content policy.** `default-src 'self'` allows the manifest and the worker. A policy that sets `manifest-src`, `worker-src`, `child-src` or `script-src` must include `'self'`.

**Checks.** Add these to the app's `scripts/check.sh`:

```bash
python3 "$ROOT_DIR/vendor/marinos/audit-pwa.py" "$ROOT_DIR" --fail
```

`audit-pwa.py` draws the files again from the app as it is and lists one that is missing, edited or out of date (a page now loads a file the list does not have), an app's own `sw.js` beside `pwa:`, files `pwa:` no longer asks for, a content policy that blocks the manifest or worker, and a missing `catalog-entry.json`. `sweep-apps.py` runs it on every repo.

The browser test needs Playwright: `python3 vendor/marinos/browser-pwa.py . --axe tests/vendor/axe-core/axe.min.js`. It serves the app at `/<repo>/`, then checks the manifest and icons, that every file a top-level page loads is listed, every page offline, a server error and a slow connection (`full`), the back-online message, and an update: refused with unsaved work, then applied, with this app's old caches removed and another app's kept. It runs axe-core on each message in light and dark. An app behind a password screen adds `--init-script tests/unlock.js`, a script run in every page before the page's own that opens the screen for the test.

Run it from the browser part of `scripts/check.sh`, with axe-core from the shell checked out next to the app:

```bash
  PWA_ARGS=()
  AXE="$ROOT_DIR/../marin-app-shell/tests/vendor/axe-core/axe.min.js"
  [[ -f "$AXE" ]] && PWA_ARGS+=(--axe "$AXE")
  python3 "$ROOT_DIR/vendor/marinos/browser-pwa.py" "$ROOT_DIR" ${PWA_ARGS[@]+"${PWA_ARGS[@]}"}
```

Write the last line this way: an empty array stops the script under `set -u` in bash 3.2 (the bash macOS ships), as it is in CI, where the shell is not next to the app.

An app's own browser test that blocks a file (`page.route(...)` with `route.abort()`) to check an error message runs that page in its own context with `service_workers="block"`: in a context where the worker is running, it answers with its saved copy, and the error never shows. Run the app's whole `scripts/check.sh --browser` after turning on `pwa:`, not only the shared test.

`pwa:` is a top-level block in `marin.yml`. Put it after the whole `platform:` block (after `catalog-built:` and `template:`), not between its lines.

## Content Security Policy

The shell itself is same-origin. Optional features can make these requests:

- MarinOS catalog menu: `catalog.json` in the `marin-os` entry's address (`CATALOG_URL`)
- Accessibility section score and Tech section: files under the data address, `data/` in the `marin-data` entry's address (`lighthouse/lighthouse.json`, `tech/tech.json` and the SBOMs in `tech/sbom/`). marin-data publishes them every week. App code can read the address as `window.marinDataUrl`.
- Updates section: `updates/<repo>.json` under the same data address. marin-data saves it every day from GitHub's list of merged pull requests, so a visitor's browser never calls GitHub, and a new update shows within a day.
- Security section: the app's same-origin `security.json`

A meta-delivered CSP that enables all shell features needs an appropriate `connect-src`, for example:

```html
<meta
  http-equiv="Content-Security-Policy"
  content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self' https://marincountygov.github.io; object-src 'none'; base-uri 'self'; form-action 'self'"
>
```

An app that disables the catalog or Updates behavior can use a narrower policy.

An app that lists the MarinOS URLs individually (as `marin-app-template` does) lists the catalog and the data address; install writes both from the catalog. The data address ends with `/`, so it covers every file under it. If it is missing, the Accessibility, Tech and Updates sections show that they couldn't load. `sweep-apps.py` lists a page or `security.json` that still names the old `marin-os/data/` files, and a page, `security.json`, doc or browser test that still names `api.github.com`.

When the page is served from `localhost`, the Accessibility and Tech sections read the data address from marin-data's own server, `http://localhost:8050/data/` (run `bash scripts/get-data.sh` in marin-data, then `python3 -m http.server 8050`). A CSP that follows the guidance above blocks those requests, so expect a blocked-request message in the console and a "couldn't load" note in those sections during local development. Check them on the deployed app.


## Footer contract

Every MarinOS application footer shows one row of the app's links (**About** first, then the app's own extra links, then **Security**, **Accessibility**, **Tech**, **Updates**, and **Data** last; each standard link only when the app has that section), one **MarinOS** link to the MarinOS homepage on the row below, and one feedback link above the footer. Pages below the home page set `app-url`; an app with its own feedback form sets `feedback-url`. See `components.md`.

Application-specific footer destinations go inside `template[data-footer-links]` as top-level anchors. Use this only for durable local navigation that belongs alongside the standard information links. Duplicate destinations are dropped.

```html
<marin-app-footer app-name="MarinOS" hide-platform-link>
  <template data-footer-links>
    <a href="#status">Status</a>
    <a href="#projects">Projects</a>
    <a href="#quality">Quality</a>
  </template>
</marin-app-footer>
```

`hide-platform-link` leaves out the MarinOS link. It is for MarinOS itself only; every other app keeps it.

## Application maturity status

For cataloged MarinOS applications, maturity uses the enum `alpha`, `beta`, or
`live`. The repository-level value belongs in `marin.yml` under `project.status`,
and the corresponding MarinOS `catalog.json` entry must be kept synchronized with it.

The local app header reads the recognized `alpha`, `beta`, or `live` value from
`marin.yml` `project.status` and renders that status beside the app name. This is a
narrow read of the known manifest scalar, not a general-purpose browser YAML parser.
The MarinOS menu continues to read status from the central catalog. If the local
manifest is unavailable or has no recognized maturity value, the shell falls back to
catalog matching: production matches by URL, while local development can use `app-id`
as the stable catalog ID.

```html
<marin-app-header
  app-id="marin-unzipper"
  app-name="Marin Unzipper"
  app-description="Decrypt and decompress ZIP files locally in your browser."
></marin-app-header>
```

Unknown or missing catalog statuses are omitted rather than rendered as an
unrecognized badge.

## Application metadata

A shell-based app must already declare one scalar `platform.shell` value in
`marin.yml`. For example, an app currently on 1.1.2 contains:

```yaml
platform:
  shell: 1.1.2
```

Installing 1.2.0 updates only that scalar to:

```yaml
platform:
  shell: 1.2.0
```

The installer preserves unrelated supported YAML content and formatting rather
than rewriting the manifest wholesale. Missing or duplicate `platform.shell`
keys and unsupported YAML structures are rejected before application mutation;
the installer does not silently perform a first-time migration.

The release in `vendor/marinos/manifest.json` must match `platform.shell`.
`bash scripts/install.sh /path/to/app --check` verifies that agreement in addition
to managed shell, font, and icon integrity. An app on an older release than the shell checkout
passes if its own install is intact, and is told a newer shell is available.

## No runtime central dependency

Do not link an app directly to files hosted from the `marin-app-shell` GitHub Pages site. Each app must vendor the release locally so a shell change cannot alter already deployed apps without review.
