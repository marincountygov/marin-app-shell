#!/usr/bin/env python3
"""Install, offline use and updates in a real browser: a small app installed with install.py, once per offline mode,
tested by the shared test that ships in dist/ (scripts/browser-pwa.py)."""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from install import install  # noqa: E402

SPEC = importlib.util.spec_from_file_location("browser_pwa", ROOT / "scripts/browser-pwa.py")
shared = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(shared)

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; img-src 'self' data:; style-src 'self'">
<title>{title} - Test App</title>
<link rel="stylesheet" href="vendor/marinos/marinos.css">
<link rel="stylesheet" href="assets/app.css">
{gate}<script src="vendor/marinos/marinos.js" defer></script>
<script src="assets/app.js" defer></script>
</head>
<body>
<marin-app-header app-name="Test App"></marin-app-header>
<main id="main">
<section id="start" data-tab-section="start">
<h1>{title}</h1>
<p id="count">Loading Test App…</p>
</section>
</main>
<marin-app-footer app-name="Test App"></marin-app-footer>
</body>
</html>
"""


def make_app(area: Path, mode: str, font_source: Path | None) -> Path:
    app = area / f"test-app-{mode}"
    app.mkdir()
    version = (ROOT / "SHELL_VERSION").read_text(encoding="utf-8").strip()
    (app / "marin.yml").write_text(
        "schema: 1\nproject:\n  name: Test App\n  description: Try install and offline use\n"
        f"  repo: test-app-{mode}\n  audience: public\nplatform:\n  shell: {version}\npwa:\n  offline: {mode}\n", encoding="utf-8")
    # offline: full has a password screen, like Marin Emergency: the page stays hidden until it is opened in this tab.
    gate = '<script src="assets/gate.js"></script>\n' if mode == "full" else ""
    (app / "index.html").write_text(PAGE.format(title="Test App", gate=gate), encoding="utf-8")
    (app / "about.html").write_text(PAGE.format(title="About", gate=gate), encoding="utf-8")
    (app / "assets").mkdir()
    if gate:
        (app / "assets/gate.js").write_text(
            'if (sessionStorage.getItem("test-app-unlocked") !== "1") document.documentElement.hidden = true;\n', encoding="utf-8")
        (app / "unlock.js").write_text('sessionStorage.setItem("test-app-unlocked", "1");\n', encoding="utf-8")
    (app / "assets/app.css").write_text("#count { font-weight: 600; }\n", encoding="utf-8")
    (app / "assets/app.js").write_text(
        'fetch("data/items.json").then((r) => r.json()).then((items) => { document.getElementById("count").textContent = `${items.length} items`; })\n'
        '  .catch(() => { document.getElementById("count").textContent = "Items need a connection."; });\n', encoding="utf-8")
    (app / "data").mkdir()
    (app / "data/items.json").write_text(json.dumps(["a", "b"]), encoding="utf-8")
    shutil.copy2(ROOT / "demo/catalog-entry.json", app / "catalog-entry.json")
    with contextlib.redirect_stdout(io.StringIO()):
        install(app, font_source)
    return app


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font-source", type=Path)
    parser.add_argument("--mode", action="append", choices=("full", "shell", "none"))
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="marinos-pwa-") as temp:
        for mode in args.mode or ("full", "shell", "none"):
            app = make_app(Path(temp), mode, args.font_source)
            unlock = app / "unlock.js"
            shared.run(app, ROOT / "tests/vendor/axe-core/axe.min.js", unlock if unlock.is_file() else None)


if __name__ == "__main__":
    main()
