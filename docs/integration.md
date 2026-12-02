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

## Content Security Policy

The shell itself is same-origin. Optional features can make these requests:

- MarinOS catalog menu: `https://marincountygov.github.io/marin-os/catalog.json`
- Accessibility section score: `https://marincountygov.github.io/marin-os/data/lighthouse.json`
- Tech section: `https://marincountygov.github.io/marin-os/data/tech.json`
- Updates section: `https://api.github.com`
- Security section: the app's same-origin `security.json`

A meta-delivered CSP that enables all shell features needs an appropriate `connect-src`, for example:

```html
<meta
  http-equiv="Content-Security-Policy"
  content="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self' https://api.github.com https://marincountygov.github.io; object-src 'none'; base-uri 'self'; form-action 'self'"
>
```

An app that disables the catalog or Updates behavior can use a narrower policy.

An app that lists the three MarinOS URLs individually (as `marin-app-template` does) must include the score and Tech URLs. If they are missing, the Accessibility and Tech sections show that they couldn't load.

When the page is served from `localhost`, the Accessibility and Tech sections request `http://localhost:8935/data/lighthouse.json` and `http://localhost:8935/data/tech.json` (a local MarinOS server) instead. A CSP that follows the guidance above blocks those requests, so expect a blocked-request message in the console and a "couldn't load" note in those sections during local development. Check them on the deployed app.


## Footer contract

Every MarinOS application footer shows a MarinOS link group and the app's own **About**, **Security**, **Accessibility**, **Tech**, and **Updates** links, in that order, plus one feedback link. Pages below the home page set `app-url`; an app with its own feedback form sets `feedback-url`. See `components.md`.

Application-specific footer destinations may be prepended with top-level anchors inside `template[data-footer-links]`. Use this only for durable local navigation that belongs alongside the standard information links. Duplicate destinations are suppressed.

```html
<marin-app-footer app-name="MarinOS" hide-platform-link>
  <template data-footer-links>
    <a href="#projects">Projects</a>
    <a href="#status">Status</a>
  </template>
</marin-app-footer>
```

`hide-platform-link` suppresses only the separate bottom MarinOS platform link. It does not remove the local app name or any required information link. This is intended for the MarinOS platform home and comparable platform-level pages; ordinary applications should keep the default footer.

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
