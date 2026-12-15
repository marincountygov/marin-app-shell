#!/usr/bin/env python3
"""Unit test of scripts/audit-charts.py: it lists any chart library an app carries or loads, and lets the shell's charts through."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("audit_charts", Path(__file__).resolve().parents[1] / "scripts/audit-charts.py")
audit_charts = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit_charts)


class AuditChartsTests(unittest.TestCase):
    def audit(self, files: dict) -> list:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name, text in files.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text)
            return audit_charts.scan(root)

    def test_the_shared_charts_pass(self):
        self.assertEqual(self.audit({
            "index.html": '<div data-chart data-inline="spec" data-chart-title="By type" data-kind="columns"></div>'
                          '<script src="vendor/marinos/marinos.js"></script><script src="assets/chart.js" defer></script>',
            # An app's own adapter over marinChart may be called chart.js.
            "assets/chart.js": "const C = require('./chart.js'); await marinChart(el, { kind: 'bars' });",
            "vendor/marinos/marincharts.js": "window.marinCharts = {};",
            # The shell's own files and the app's tests and docs are not read.
            "vendor/marinos/marinos.js": "if (box.dataset.chartLib) new Chart(canvas);",
            "tests/old.test.js": "window.Chart = {};",
            "docs/history.md": "We used Chart.js.",
            "THIRD_PARTY_NOTICES.md": "Lucide icons, ISC License.\n",
            "package.json": json.dumps({"devDependencies": {"playwright": "1.0.0"}}),
        }), [])

    def test_a_library_file_and_its_license_are_listed(self):
        found = self.audit({"vendor/chart.min.js": "x", "vendor/CHART_LICENSE.md": "MIT", "libs/d3.v7.min.js": "x",
                            "vendor/chart.js": "x", "assets/echarts.min.js": "x", "assets/plotly-2.35.2.min.js": "x"})
        self.assertEqual(len(found), 6)

    def test_loading_a_library_is_listed(self):
        self.assertEqual(len(self.audit({"index.html": '<script src="https://cdn.jsdelivr.net/npm/chart.js@4.5.1/dist/chart.umd.min.js"></script>'})), 1)
        self.assertEqual(len(self.audit({"index.html": '<script src="vendor/chart.min.js" defer></script>'})), 1)
        self.assertEqual(len(self.audit({"index.html": '<script src="https://www.gstatic.com/charts/loader.js"></script>'})), 1)
        self.assertEqual(len(self.audit({"app.js": 'import * as d3 from "d3";\nconst h = require("highcharts");\nconst e = await import("echarts/core");'})), 3)

    def test_chart_js_code_and_data_chart_lib_are_listed(self):
        self.assertEqual(len(self.audit({"index.html": '<div data-chart data-chart-lib="vendor/chart.min.js" data-chart-title="A"></div>'})), 1)
        self.assertEqual(len(self.audit({"app.js": "window.Chart.defaults.color = 'red';\nnew Chart(canvas, {});"})), 2)

    def test_a_package_and_a_notice_are_listed(self):
        found = self.audit({"package.json": json.dumps({"dependencies": {"chart.js": "4.5.1", "d3-scale": "4.0.0", "@nivo/bar": "0.1.0"}}),
                            "THIRD_PARTY_NOTICES.md": "- Chart.js 4.5.1, MIT License\n"})
        self.assertEqual(len(found), 4)

    def test_an_allowed_line_passes(self):
        self.assertEqual(self.audit({"app.js": "// audit-charts: allow (tells an old page to remove it)\nif (box.dataset.chartLib) warn('data-chart-lib');"}), [])


if __name__ == "__main__":
    unittest.main()
