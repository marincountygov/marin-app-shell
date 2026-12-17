#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
ROOT_DIR=$(cd -- "$SCRIPT_DIR/.." && pwd)
BROWSER=0
APPS=0
FONT_ARGS=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --browser) BROWSER=1; shift ;;
    --apps) APPS=1; shift ;;
    --font-source)
      [[ $# -ge 2 ]] || { printf 'Missing --font-source path\n' >&2; exit 2; }
      FONT_ARGS=(--font-source "$2"); shift 2 ;;
    -h|--help)
      printf 'Usage: bash scripts/check.sh [--browser] [--apps] [--font-source /path/to/marin-ui]\n'
      exit 0 ;;
    *) printf 'Unknown option: %s\n' "$1" >&2; exit 2 ;;
  esac
done
printf 'Checking shell syntax...\n'
for script in "$SCRIPT_DIR"/*.sh; do bash -n "$script"; done
printf 'Checking deterministic distribution and brand policy (no rebuild)...\n'
python3 "$ROOT_DIR/tests/validate_dist.py"
if command -v node >/dev/null 2>&1; then
  node --check "$ROOT_DIR/src/marinos.js"
  node --check "$ROOT_DIR/dist/marinos.js"
  node --check "$ROOT_DIR/dist/marincharts.js"
  node --check "$ROOT_DIR/demo/app.js"
  printf 'Checking viewBox-aware icon stroke defaults...\n'
  node "$ROOT_DIR/tests/icon_stroke_defaults.js"
  printf 'Checking the report core...\n'
  node --test "$ROOT_DIR/tests/reports-core.test.js" > /dev/null
  printf 'Checking the word list lookup (marinText)...\n'
  node --test "$ROOT_DIR/tests/text-core.test.js" > /dev/null
  node --check "$ROOT_DIR/src/text-core.js"
  node --check "$ROOT_DIR/src/reports-core.js"
else
  printf 'SKIP: Node unavailable; JavaScript syntax and icon-default unit checks not performed.\n' >&2
fi
if [[ -f "$ROOT_DIR/../marin-ui/scripts/check-contrast.js" ]] && command -v node >/dev/null 2>&1; then
  printf 'Checking color contrast in light and dark mode...\n'
  node "$ROOT_DIR/../marin-ui/scripts/check-contrast.js" "$ROOT_DIR/dist/marinos.css"
else
  printf 'SKIP: marin-ui checkout (scripts/check-contrast.js) not found next to this repo; contrast check not performed.\n' >&2
fi
if [[ -f "$ROOT_DIR/../marin-ui/BRAND_VERSION" ]]; then
  PINNED=$(tr -d '[:space:]' < "$ROOT_DIR/MARIN_UI_VERSION")
  UPSTREAM=$(tr -d '[:space:]' < "$ROOT_DIR/../marin-ui/BRAND_VERSION")
  if [[ "$PINNED" != "$UPSTREAM" && "$(printf '%s\n%s\n' "$PINNED" "$UPSTREAM" | sort -V | tail -n 1)" == "$UPSTREAM" ]]; then
    printf 'WARN: Marin UI %s is newer than the pinned baseline %s; plan a baseline refresh (see docs/brand.md).\n' "$UPSTREAM" "$PINNED" >&2
  else
    printf 'Marin UI baseline is current (%s).\n' "$PINNED"
  fi
fi
printf 'Running release and installer regression tests...\n'
python3 "$ROOT_DIR/tests/test_release.py"
python3 "$ROOT_DIR/tests/test_audit_buttons.py"
python3 "$ROOT_DIR/tests/test_audit_hosts.py"
python3 "$ROOT_DIR/tests/test_pwa.py"
printf 'Checking the MarinOS addresses against the catalog...\n'
python3 "$ROOT_DIR/scripts/sync-sites.py" --check
python3 "$ROOT_DIR/scripts/audit-hosts.py" "$ROOT_DIR" --fail
python3 "$ROOT_DIR/tests/test_audit_shared_helpers.py"
python3 "$ROOT_DIR/tests/test_audit_filter_column.py"
python3 "$ROOT_DIR/tests/test_audit_steps.py"
python3 "$ROOT_DIR/tests/test_audit_slides.py"
python3 "$ROOT_DIR/tests/test_audit_results.py"
python3 "$ROOT_DIR/tests/test_audit_h1.py"
python3 "$ROOT_DIR/tests/test_audit_footer.py"
python3 "$ROOT_DIR/tests/test_audit_header.py"
python3 "$ROOT_DIR/tests/test_audit_links.py"
python3 "$ROOT_DIR/tests/test_audit_actions.py"
python3 "$ROOT_DIR/tests/test_audit_search.py"
python3 "$ROOT_DIR/tests/test_audit_charts.py"
python3 "$ROOT_DIR/tests/test_sweep_apps.py"
python3 "$ROOT_DIR/tests/test_audit_dependencies.py"
python3 "$ROOT_DIR/tests/test_check_advisories.py"
# Outside code must be on the approved list, which another repo keeps.
if [[ -f "$ROOT_DIR/../marin-digital-standards/security/approved-dependencies.json" ]]; then
  python3 "$ROOT_DIR/scripts/audit-dependencies.py" "$ROOT_DIR" --name marin-app-shell --fail
else
  printf 'SKIP: marin-digital-standards is not next to this repo; outside code was not checked against the approved list.\n' >&2
fi
python3 "$ROOT_DIR/tests/test_build_home.py"
# Words: the shell's word list follows Marin UI's text.schema.json, its pages match it, and nothing new is typed in.
python3 "$ROOT_DIR/tests/test_build_text.py"
python3 "$ROOT_DIR/tests/test_audit_text.py"
python3 "$ROOT_DIR/scripts/build-text.py" "$ROOT_DIR" --check
python3 "$ROOT_DIR/scripts/audit-text.py" "$ROOT_DIR" --fail
python3 "$ROOT_DIR/tests/test_audit_descriptions.py"
python3 "$ROOT_DIR/tests/test_audit_pr_text.py"
python3 "$ROOT_DIR/tests/test_rewrite_pr_text.py"
python3 "$ROOT_DIR/scripts/audit-descriptions.py" "$ROOT_DIR" --fail
# No chart library: the shell draws every chart itself.
python3 "$ROOT_DIR/scripts/audit-charts.py" "$ROOT_DIR" --fail
# Release notes live in CHANGELOG.md only; a version list in the README drifts.
if grep -q "^## Version " "$ROOT_DIR/README.md"; then printf 'ERROR: README.md has a "## Version" section; release notes belong in CHANGELOG.md\n' >&2; exit 1; fi
python3 "$ROOT_DIR/tests/test_audit_cards.py"
python3 "$ROOT_DIR/tests/test_audit_a11y.py"
python3 "$ROOT_DIR/tests/test_check_apps.py"
python3 "$ROOT_DIR/tests/test_contrast_tokens.py"
if [[ "$BROWSER" == 1 ]]; then
  python3 "$ROOT_DIR/tests/browser_smoke.py" ${FONT_ARGS[@]+"${FONT_ARGS[@]}"}
  python3 "$ROOT_DIR/tests/browser_icon_strokes.py"
  python3 "$ROOT_DIR/tests/browser_filter_panel.py"
  python3 "$ROOT_DIR/tests/browser_filter_column.py"
  python3 "$ROOT_DIR/tests/browser_shared_helpers.py"
  python3 "$ROOT_DIR/tests/browser_search_text.py"
  python3 "$ROOT_DIR/tests/browser_sites.py"
  python3 "$ROOT_DIR/tests/browser_search.py"
  python3 "$ROOT_DIR/tests/browser_button_patterns.py"
  python3 "$ROOT_DIR/tests/browser_steps.py"
  python3 "$ROOT_DIR/tests/browser_slides.py"
  python3 "$ROOT_DIR/tests/browser_text.py"
  python3 "$ROOT_DIR/tests/browser_link_context.py"
  python3 "$ROOT_DIR/tests/browser_actions.py"
  python3 "$ROOT_DIR/tests/browser_sort.py"
  python3 "$ROOT_DIR/tests/browser_cards.py"
  python3 "$ROOT_DIR/tests/browser_charts.py"
  python3 "$ROOT_DIR/tests/browser_header_menu.py"
  python3 "$ROOT_DIR/tests/browser_first_paint.py"
  python3 "$ROOT_DIR/tests/browser_pwa.py" ${FONT_ARGS[@]+"${FONT_ARGS[@]}"}
  python3 "$ROOT_DIR/scripts/scan-a11y.py" "$ROOT_DIR" --fail
else
  printf 'SKIP: Browser/font rendering not requested; add --browser for fixture checks.\n'
fi
if [[ "$APPS" == 1 ]]; then
  printf 'Checking that every app next to this repo is on shell %s...\n' "$(tr -d '[:space:]' < "$ROOT_DIR/SHELL_VERSION")"
  python3 "$ROOT_DIR/scripts/check-apps.py"
  python3 "$ROOT_DIR/scripts/sweep-apps.py" --fail
else
  printf 'SKIP: App versions not requested; add --apps to fail when an app is behind this shell.\n'
fi
printf 'Requested checks passed.\n'
