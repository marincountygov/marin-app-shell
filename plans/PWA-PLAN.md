# Plan: every MarinOS app can be added to a home screen

Status: Approved 2026-12-16. Step 1 built and tagged (App Shell 3.16.0). Step 2 (Meeting Meter) built; device tests by hand are open. Step 3 (Emergency) is built on 3.16.2; device tests by hand are open. Step 4 is built: 15 apps on 3.16.2, Learn on 3.16.3. [BASE-URL-PLAN.md](BASE-URL-PLAN.md) steps 1 to 3 are built; its step 4 (lasting data IDs) does not block this plan. Replaces `marin-emergency/plans/PWA-PLAN.md`, which was on hold since 2026-12-07.

## Problem

MarinOS apps suit home-screen install (a progressive web app, or PWA), but none has a shared way to install, work offline, keep saved files or take updates. Only Marin Emergency has offline use, in its own `sw.js`. Building this in each repo would copy code and make each app behave differently.

## Goal

The App Shell gives every app install, offline use and updates. Each app turns it on and picks its offline mode in `marin.yml`. Apps stay on GitHub Pages, stay plain JavaScript, and get it through a normal shell update. New apps get it from the template.

## Limits

- No new hosting, backend, framework or build system.
- Keep MarinOS accessibility (WCAG 2.2 AA), security, privacy and brand rules.
- Offline use never gets in the way of live data, outside APIs, analytics or unsaved work.
- No app store. The link keeps working in any browser.

## Decisions

- **Settings live in `marin.yml`:**

  ```yaml
  pwa:
    install: true        # default true
    offline: shell       # none | shell | full
    short_name: Meter    # optional; defaults to project.name, cut to fit under an icon
  ```

- **Three offline modes:**
  - `none`: can be installed, needs a connection. No saved files.
  - `shell`: the page frame, styles and scripts open offline; a clear notice says what needs a connection.
  - `full`: the app's own files and its own data open offline. Network first, saved copy when the network fails or is slow (the Emergency rule).
- **Any domain:** apps may share a domain or each have their own (see [BASE-URL-PLAN.md](BASE-URL-PLAN.md)). Each app's scope is its own folder (`/marin-meeting-meter/`), and every cache name starts with the repo name, so apps on a shared domain never read or delete each other's caches. No app claims a domain's root.
- **Never saved:** requests to other sites, anything that is not a GET, responses marked `no-store` or private, responses with cookies or sign-in, chat or AI replies, analytics.
- **Updates:** the cache version is the shell version plus a hash of the app's file list. A new version waits, then a shell message offers "Update now". It never reloads a page with unsaved work. Old caches with the app's own prefix are removed.
- **Messages:** offline, back-online and update messages use the shell's status area (`role="status"`), so screen readers announce them. Keyboard reachable, 24px targets, light and dark.
- **Deploy:** apps publish from their branch, with no deploy workflow. `install.py` writes `manifest.webmanifest`, `sw.js` and icons into the repo, so they ship with the next merge. `check.yml` runs the new audit, so nothing goes out of step.
- **Icons:** made from each app's catalog icon (`catalog-entry.json`) in the brand colors: 192, 512, maskable 512 and a 180 Apple touch icon.
- **Security settings:** the page's `default-src 'self'` already allows the manifest and worker. The audit checks that no app blocks them.

## Proposed offline mode per app

Picked with each app owner in step 4. Budget waits while it is on hold.

- `full`: Emergency, Meeting Meter, Anonymizer, CSV, QR, Zipper, Magic
- `shell`: Brand, Census, Docs, Jobs, Learn, Links, Mentions, OS, Pulse, Software
- `none`: Chat (live answers only)

## Steps

### 1. Shell: install, offline and updates (marin-app-shell)

- Add the `pwa:` block to the `marin.yml` reader (`scripts/marin_manifest.py`) with defaults and checks.
- Teach `install.py` to write `manifest.webmanifest`, `sw.js` and icons for the app, built from one shared worker in `src/sw.js`. Start from `marin-emergency/sw.js`; it already covers prefixes, timeouts and the file list.
- Build the file list from what the app's pages load, so it cannot fall behind.
- Add registration, the update offer and online/offline messages to `marinos.js`, with styles in `shell.css`.
- Add `audit-pwa.py` (manifest, icons, scope, cache prefix, never-saved rules, security settings) and add it to `sweep-apps.py`.
- Move Emergency's `tests/browser_offline.py` into a shared browser test: install, offline per mode, update, and old caches removed.
- Document it in `docs/integration.md` and `docs/components.md`. Release as a minor shell version.
- **Check:** `bash scripts/check.sh`, the browser test, axe-core (wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa) on each message in light and dark.

- **Built (3.16.0), with these choices:** no `pwa:` block means the app is not set up and install writes nothing; `offline` defaults to `none`. `marinos.js` reads `pwa:` from `marin.yml` and adds the manifest link itself, so pages need no change. Cache names are `<repo>:<version>` (a colon, so `marin-emergency` never matches `marin-emergency-tools`), and `<repo>-v1` caches from before are removed. Icons are drawn in plain Python (no image library). Unsaved work is marked with `<body data-unsaved-work>`. The shared browser test ships as `dist/browser-pwa.py`; Emergency's own `tests/browser_offline.py` stays until step 3.

### 2. Reference app: Meeting Meter (marin-meeting-meter)

- Update the shell, set `offline: full`, keep live County data network-only.
- Try install and airplane mode on a County iPhone, iPad and Android device. If County device settings block install, stop and report.
- **Check:** shared browser test, `check.sh --browser`, then by hand on devices.

- **Built (shell 3.16.0), with these choices:** `pwa: { install: true, offline: full }`, short name "Meter". The job-class list comes from data.marincounty.gov, another site, so the worker never saves it; the app's own 12-hour `localStorage` copy is unchanged. The shared browser test found a leftover `hideMeetingDropOverlay` call that threw on every page unload; it is removed. It also found that `audit-pwa.py` and `browser-pwa.py` leave `__pycache__` in `vendor/marinos/`, which fails the app's next check: fixed in shell 3.16.1, which steps 3 and 4 install.

### 3. Emergency moves to the shared worker (marin-emergency)

- Set `offline: full`, keep vendor data network-first and the password screen asked again after the app is fully closed.
- Remove its own `sw.js` and offline test once the shared ones cover them.
- Add to `SPEC.md` and get owner approval: REQ-033 (P2) install on a phone or tablet; AC-038 icon and name appear and it opens in its own window; AC-039 opened once while connected, then the password screen and vendor list work offline; AC-040 every page has a way back without browser buttons.
- Commit the removal of the old `marin-emergency/plans/PWA-PLAN.md` (already deleted on disk).
- **Check:** shared browser test, then airplane mode from the icon on a real device.

- **Built (shell 3.16.2), with these choices:** `pwa: { install: true, offline: full }`. Vendor data stays network-first (the worker treats `.json` as data). The password is kept per tab or app window in `sessionStorage`, so it is asked again after the app is fully closed. Emergency's `sw.js` and the two places that registered it are gone; the old `marin-emergency-v1` cache is removed by the shared worker. `tests/browser_offline.py` stays, cut to what is Emergency's own (password offline, saved vendor data and filters, newer data on reconnect, no-saved-data message); the shared test covers the rest. The shared test could not get past the password screen, so shell 3.16.2 adds `browser-pwa.py --init-script`. Emergency had no `catalog-entry.json`; it was copied from the marin-os catalog. The old `marin-emergency/plans/PWA-PLAN.md` was never committed, so there was no removal to commit. REQ-033 and AC-038 to AC-040 approved by the owner. With no connection only the shell says offline; Emergency's own message now shows only when a slow or failing connection makes it show saved vendor data.

### 4. Every other app (one session, one PR per repo)

- Update the shell and set `pwa:` in each app listed above, except Budget.
- Check each page has a way back in its own window, and that call, email and outside links still work.
- Add a line to each app's `CHANGELOG.md`, `README.md` and `security.json`.
- **Check:** `sweep-apps.py` first, then the shared browser test per app, one browser check at a time.

- **Built (shell 3.16.2; Learn 3.16.3), with these choices:** the 16 apps use the offline modes listed above, with the default short names (all fit). Each had no `catalog-entry.json`; each was copied from the marin-os catalog. Each `scripts/check.sh` runs `audit-pwa.py`, and `browser-pwa.py` in its browser checks (in either browser mode where an app has two). Every page has the header's link home, except "page moved" pages, which forward to one that has it. Call, email and outside links are untouched: the worker answers only GET requests inside the app's folder. The note in `security.json` is in `authentication.notes`, the one free-text field the schema allows. Changelog lines went to the 5 apps that keep their own (CSV, QR, Brand, Learn, Links); Census, Jobs and Software hold a copy of the template's changelog, and the rest have none, so the pull request's Updates list carries the change. The shared test found that Learn's module imports (`from '../js/viewer/router.js'`) were left out of the file list: fixed in shell 3.16.3, which Learn installs. Meeting Meter stays on 3.16.0 (step 2). After the pull requests opened, Magic's own browser test failed in CI: its check that a blocked Excel reader shows an error got the worker's saved copy instead. The test now runs that page with the worker off; `docs/integration.md` says to do so.

### 5. New projects and shared guidance

- `marin-app-template`: ship with `pwa: { install: true, offline: none }` and the generated files.
- `marin-skills/marin-new-project` and `marin-app-builder`: pick the offline mode during the spec stage.
- `marin-digital-standards`: add the install and offline rules.
- `marin-ui/docs/components.md`: replace "Offline use" (which says to copy Emergency's files) with a pointer to the shell.
- Add Budget's step to `marin-budget/plans/BUDGET-OFF-HOLD-PLAN.md`.
- Grep every repo for leftover per-app worker code; delete this plan once clean.
