# Plan: apps can live on any domain

Status: Approved 2026-12-16. Steps 1 and 2 built (App Shell 3.14.0); step 3 built (App Shell 3.15.0). Step 4 waits for open decision 1. Must be done before step 1 of [PWA-PLAN.md](PWA-PLAN.md).

## Problem

The shell, app pages and data files have `marincountygov.github.io` written into them. When MarinOS moves, or one app moves to another domain, links, data, security settings and search break. The shell also keeps a hand-typed backup list of apps that has already drifted: it links to "Marin Decision Maker", which does not exist.

## Goal

Each app can live on any domain. The shell knows one address: where `catalog.json` lives. Every other address comes from the catalog. Moving an app means changing its catalog entry and releasing nothing else.

## Decisions

- **One starting address.** `marinos.js` keeps only `CATALOG_URL`. `MARINOS_URL`, `DATA_URL` and each app's site address come from the catalog.
- **The catalog lists every site.** Sites MarinOS does not show (`marin-os`, `marin-data`, Emergency, QR, Links, Brand) have entries with the existing `"unlisted": true`, so the MarinOS home page shows the same apps as before. An unlisted entry may have type `platform` or `data`. marin-data's Tech and Lighthouse scripts skip unlisted entries.
- **A saved copy ships with the shell.** `scripts/sync-sites.py` copies the catalog's ids, names and addresses from the `marin-os` checkout into `src/sites.json`. The build puts it into `marinos.js`, so a page has every address the moment it loads, and ships it as `dist/sites.json` for install and the audit. No network fetch at install. Built this way, not as a per-app download, because `marinos.js` is hash-locked and every app should get the same checked copy.
- **The saved copy replaces the backup list.** `FALLBACK_APPS` is removed. Until the live catalog loads, the menu lists the copy's listed apps. When the live catalog shows a site moved, the links the page drew follow it.
- **Known gap:** on a first visit, a site that moved after the shell was built counts as an outside link until the catalog is saved in the browser (from the second page on), or until the next shell release.
- **Security settings come from the catalog.** At install, every MarinOS address in `security.json` is rewritten from the copy: `https://<host>/<catalog id>/<rest>` becomes that site's address plus `<rest>`, and a bare MarinOS domain becomes every catalog domain. Then the app's `sync-security-meta.py --write` rewrites the page tags. No shared domain is assumed.
- **"Our own site" comes from the catalog.** `linkIsOurHost` uses every domain in the saved catalog, plus `localhost` and `marincounty.gov`. `marincountygov.github.io` is no longer written in.
- **Search words survive other domains.** A search result on the same domain keeps using `sessionStorage`. A result on another domain carries the words after `#` (`#marin-search=…`), which is never sent to a server. The shell takes them out of the address as soon as it loads, highlights, and goes to the section the address names.
- **The host must allow other domains to read the catalog.** Any host for `marin-os` must send `Access-Control-Allow-Origin: *` on `catalog.json`, as GitHub Pages does now. This goes in `docs/integration.md` and `marin-digital-standards`.
- **Data IDs get a lasting address.** IDs like `https://marincountygov.github.io/marin-data/id/...` are names, not links, and must not change when hosting moves. They move once to a path under `marincounty.gov`, once the County agrees to host it, then never again.
- **Local work keeps working.** `localhost` addresses for each repo's usual port stay as they are.

## Open decisions (owner)

1. The exact `marincounty.gov` path for data IDs, and the County's agreement to host it. Step 4 waits for this.

## Steps

### 1. Catalog covers every site (marin-os, marin-data) — built

- Six unlisted entries added; `check-catalog-sync.js` checks types and repeated ids; `check-projects.js` skips unlisted entries.
- marin-data's Tech and Lighthouse scripts skip unlisted entries (merge marin-data first).
- **Check:** MarinOS cards and search index unchanged (14 apps); `check.sh` passes in both repos.

### 2. Shell reads addresses from the catalog (marin-app-shell 3.14.0) — built

- Keep only `CATALOG_URL` in `marinos.js`; get the MarinOS, data and site addresses from the catalog by `id`.
- `scripts/sync-sites.py` writes `src/sites.json`; `install.py` writes security settings from `dist/sites.json`.
- Remove `FALLBACK_APPS`; use the saved copy until the live catalog loads.
- Build `linkIsOurHost` from the saved catalog.
- Release-notes address (`siteUrl`) comes from the app's catalog entry, not the repo name.
- Search: pass words after `#` for results on another domain.
- Update `audit-dependencies.py` (`OWN_HOST`) and `sweep-apps.py` (`DATA_ADDRESS`) to read the catalog.
- Add `audit-hosts.py`: fails on any `marincountygov.github.io` in code, pages or settings that did not come from the catalog. Add it to `sweep-apps.py`.
- Document the catalog address, unlisted entries and the host requirement in `docs/integration.md`.
- **Check:** `check.sh --browser` passes; `tests/browser_sites.py` (built-in copy, a moved site, axe on the open menu in light and dark at 320 px) and `tests/browser_search_text.py` (words across two domains).
- marin-ui `docs/components.md` says how search words travel to another domain.

### 3. Every app and the template (one session, one PR per repo) — built

- App Shell 3.15.0 adds `window.marinSite(id)`, `data-marin-site` links and `platform.catalog-built` in `audit-hosts.py` (files a script builds from `vendor/marinos/sites.json`; their addresses must be the catalog's).
- Pulse's builder reads app addresses by catalog id (`organization/links.json` `site`, `scripts/sites.js`). marin-os matches projects to the catalog by id; `projects.json` has no `url`. Docs' forwarding pages to Pulse, Software and Jobs are deleted (owner's decision); its Learn links and Chat's Anonymizer link use `data-marin-site`. Links reads the Brand Center with `marinSite`. Learn publishes other sites' addresses from the catalog copy. marin-ui's copies of the shell's MarinOS code are removed.

- Update the shell in every app, `marin-app-template` and `marin-os`. Budget waits while it is on hold; add its step to `marin-budget/plans/BUDGET-OFF-HOLD-PLAN.md`.
- Replace hand-written addresses in app code, pages, `security.json` and docs with catalog lookups or relative links. Add `audit-hosts.py` to each `scripts/check.sh`.
- Found while building step 2 (`audit-hosts.py`): Marin Pulse's built pages write about 1,470 links to Marin Budget by hand, so its page builder must read the catalog; marin-os's cards and `search-index.json` are built from the catalog and need the audit to accept files built that way; `marin-app-template/docs/development.md` names the catalog address; app browser tests write `https://marincountygov.github.io/marin-os/` (tests are not audited, but should read `vendor/marinos/sites.json`).
- Update `marin-skills/marin-new-project` and `marin-app-builder`: new apps get their address from the catalog, never typed in.
- **Check:** `sweep-apps.py` with `audit-hosts.py` shows zero hits; one browser check at a time.

### 4. Lasting data IDs (marin-data and apps that read IDs)

- Once decision 2 is made, move every `@id` to the lasting address in one change, with a script, not by hand.
- Data generators write the new address from one setting.
- **Check:** `audit-hosts.py` and a grep for the old ID address across every repo show zero hits. Delete this plan.
