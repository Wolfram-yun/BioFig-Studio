# -*- coding: utf-8 -*-
"""Offline smoke tests for BioFig Studio (zero network, zero GUI window required)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "skills" / "fig-svg-assemble" / "scripts"
DEMO_DIR = REPO_ROOT / "examples" / "demo_tme_chemotaxis"
CELLS_DIR = REPO_ROOT / "examples" / "demo_cells_cc0"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_workbench as BW  # noqa: E402
import svg_assembler_kit as KIT  # noqa: E402


class TestBioFigStudioSmoke(unittest.TestCase):
    def test_01_cc0_cells_tight_bbox(self) -> None:
        svgs = sorted(CELLS_DIR.glob("*.svg"))
        self.assertGreaterEqual(len(svgs), 8)
        catalog = BW.scan_master_cell_library(CELLS_DIR)
        self.assertEqual(len(catalog), len(svgs))
        for item in catalog:
            x0, y0, x1, y1 = item["tight_bbox"]
            self.assertGreater(x1 - x0, 20.0, item["stem"])
            self.assertGreater(y1 - y0, 10.0, item["stem"])

    def test_02_demo_builder_and_overrides_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_dir = Path(td)
            res = subprocess.run(
                [
                    sys.executable, "-X", "utf8",
                    str(DEMO_DIR / "build_demo_figure.py"),
                    "--output-dir", str(out_dir),
                    "--master-dir", str(CELLS_DIR),
                    "--overrides", str(DEMO_DIR / "layout_overrides_working.json"),
                    "--commit-spec",
                ],
                capture_output=True, text=True, encoding="utf-8", timeout=30,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            svg_file = out_dir / "demo_tme_chemotaxis.svg"
            self.assertTrue(svg_file.is_file())
            txt = svg_file.read_text(encoding="utf-8")
            self.assertIn("layer_05_cells", txt)
            self.assertNotIn("<!DOCTYPE", txt)
            self.assertNotIn("<clipPath", txt)

    def test_03_offline_workbench_html_generation(self) -> None:
        html = BW.render_workbench_html(
            svg_path=DEMO_DIR / "demo_tme_chemotaxis.svg",
            config_path=DEMO_DIR / "demo_tme_chemotaxis_layout_config.json",
            master_dir=CELLS_DIR,
            mode="offline",
            default_lang="en",
        )
        self.assertIn("workbenchBootstrap", html)
        self.assertIn('"defaultLang": "en"', html)
        self.assertIn("btnLangToggle", html)
        self.assertIn("01_mac_m1", html)

    def test_04_handoff_cli_read(self) -> None:
        res = subprocess.run(
            [sys.executable, "-X", "utf8", str(SCRIPTS_DIR / "biofig_handoff.py"), "read", str(DEMO_DIR)],
            capture_output=True, text=True, encoding="utf-8", timeout=20,
        )
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("pin_demo_01", res.stdout)


if __name__ == "__main__":
    unittest.main()
