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
