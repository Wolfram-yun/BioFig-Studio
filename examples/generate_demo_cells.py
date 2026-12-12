# -*- coding: utf-8 -*-
"""Original CC0 vector cell master generator & textbook TME demo figure builder for BioFig-Studio.

100% original mathematical Bezier artwork (CC0 1.0 Public Domain) — zero borrowed or
unpublished manuscript assets.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Sequence


def _closed_catmull_rom_path(pts: Sequence[tuple[float, float]], tension: float = 1.0) -> str:
    """Convert closed ring of (x, y) control points into a smooth Illustrator-safe cubic Bezier SVG path."""
    n = len(pts)
    if n < 3:
        return ""
    segs = [f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"]
    t = tension / 6.0
    for i in range(n):
        p0 = pts[(i - 1) % n]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n]
        c1x = p1[0] + (p2[0] - p0[0]) * t
        c1y = p1[1] + (p2[1] - p0[1]) * t
        c2x = p2[0] - (p3[0] - p1[0]) * t
        c2y = p2[1] - (p3[1] - p1[1]) * t
        segs.append(f"C {c1x:.2f} {c1y:.2f}, {c2x:.2f} {c2y:.2f}, {p2[0]:.2f} {p2[1]:.2f}")
    segs.append("Z")
    return " ".join(segs)


def _harmonic_ring(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    harmonics: Sequence[tuple[int, float, float]],
    n: int = 28,
) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for i in range(n):
        ang = 2.0 * math.pi * i / n
        mod = 1.0
        for k, amp, phase in harmonics:
            mod += amp * math.cos(k * ang + phase)
        pts.append((cx + rx * mod * math.cos(ang), cy + ry * mod * math.sin(ang)))
    return pts


def _kidney_nucleus_path(cx: float, cy: float, rx: float, ry: float, rot_deg: float = -18.0) -> str:
    """Smooth reniform / bean-shaped nucleus centered near (cx, cy)."""
    raw = [
        (0.0, -0.95), (0.62, -0.88), (0.98, -0.40), (0.95, 0.25),
        (0.60, 0.80), (0.05, 0.96), (-0.52, 0.82), (-0.88, 0.35),
        (-0.55, 0.02), (-0.36, -0.18), (-0.72, -0.56), (-0.42, -0.88),
    ]
    rad = math.radians(rot_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = []
    for x, y in raw:
        sx, sy = x * rx, y * ry
        pts.append((cx + sx * ca - sy * sa, cy + sx * sa + sy * ca))
    return _closed_catmull_rom_path(pts, tension=0.92)


def _svg_wrap(paths_xml: list[str], vb: str = "0 0 100 100") -> str:
    inner = "\n    ".join(paths_xml)
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="100pt" height="100pt" viewBox="{vb}">\n'
        '  <g id="cell_vector">\n'
        f"    {inner}\n"
        "  </g>\n"
        "</svg>\n"
    )


def generate_cc0_cells(out_dir: Path) -> list[Path]:
    """Generate 10 original CC0 flat-pastel publication-style vector master cells."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    sw = "1.65"

    # 1. 01_mac_m1 — 7-lobe smooth amoeboid M1 macrophage (mint-teal pastel)
    m1_body = _closed_catmull_rom_path(
        _harmonic_ring(50, 50, 35, 33, [(7, 0.14, 0.3), (3, 0.08, 1.1), (2, 0.05, 0.2)], n=35)
    )
    m1_nuc = _kidney_nucleus_path(47, 51, 14.5, 11.5, rot_deg=-22)
    p = out_dir / "01_mac_m1.svg"
    p.write_text(
        _svg_wrap([
            f'<path d="{m1_body}" fill="#A8DFC6" stroke="#3E7561" stroke-width="{sw}" stroke-linejoin="round"/>',
            f'<path d="{m1_nuc}" fill="#62AE92" stroke="#2F5E4D" stroke-width="{sw}" stroke-linejoin="round"/>',
        ]),
        encoding="utf-8",
    )
    written.append(p)

    # 2. 01_mac_m2 — Elongated 6-lobe M2 repair macrophage (soft lavender)
    m2_body = _closed_catmull_rom_path(
        _harmonic_ring(50, 50, 39, 28, [(6, 0.13, 0.6), (2, 0.10, 0.0), (3, 0.05, 2.0)], n=32)
    )
    m2_nuc = _closed_catmull_rom_path(_harmonic_ring(48, 50, 14.5, 10.0, [(2, 0.04, 0.3)], n=16))
    p = out_dir / "01_mac_m2.svg"
    p.write_text(
        _svg_wrap([
            f'<path d="{m2_body}" fill="#D8CCF0" stroke="#65558A" stroke-width="{sw}" stroke-linejoin="round"/>',
            f'<path d="{m2_nuc}" fill="#9D89C6" stroke="#4D3E6E" stroke-width="{sw}" stroke-linejoin="round"/>',
        ]),
        encoding="utf-8",
    )
    written.append(p)

    # 3. 02_mono_circulating — Compact circulating monocyte with horseshoe nucleus (soft cornflower)
    mono_body = _closed_catmull_rom_path(
        _harmonic_ring(50, 50, 34, 33, [(5, 0.04, 0.4), (2, 0.03, 0.9)], n=24)
    )
    mono_nuc = _kidney_nucleus_path(51, 50, 18.0, 15.0, rot_deg=15)
    p = out_dir / "02_mono_circulating.svg"
    p.write_text(
        _svg_wrap([
            f'<path d="{mono_body}" fill="#C2DCF2" stroke="#426D96" stroke-width="{sw}" stroke-linejoin="round"/>',
            f'<path d="{mono_nuc}" fill="#76A6D6" stroke="#315478" stroke-width="{sw}" stroke-linejoin="round"/>',
        ]),
        encoding="utf-8",
    )
    written.append(p)

    # 4. 03_tumour_viable — Plump polygonal-organic viable tumour cell + nucleolus (soft peach)
    tum_body = _closed_catmull_rom_path(
        _harmonic_ring(50, 50, 36, 34, [(5, 0.07, 0.8), (3, 0.06, 2.1), (2, 0.05, 0.4)], n=26)
    )
    tum_nuc = _closed_catmull_rom_path(
        _harmonic_ring(52, 48, 17.0, 14.5, [(3, 0.06, 0.5), (4, 0.04, 1.3)], n=20)
    )
    p = out_dir / "03_tumour_viable.svg"
    p.write_text(
        _svg_wrap([
            f'<path d="{tum_body}" fill="#F7D6BE" stroke="#9F603B" stroke-width="{sw}" stroke-linejoin="round"/>',
            f'<path d="{tum_nuc}" fill="#E4A47C" stroke="#854B2B" stroke-width="{sw}" stroke-linejoin="round"/>',
            '<circle cx="55.5" cy="46.0" r="4.0" fill="#8C4E2C"/>',
        ]),
        encoding="utf-8",
    )
    written.append(p)

    # 5. 03_tumour_apoptotic — Blebbing apoptotic tumour cell with condensed chromatin bodies (dusty rose)
    apo_body = _closed_catmull_rom_path(
        _harmonic_ring(50, 50, 32, 30, [(8, 0.16, 0.2), (3, 0.07, 1.5)], n=36)
    )
    frag1 = _closed_catmull_rom_path(_harmonic_ring(42, 44, 7.5, 6.2, [(3, 0.08, 0.2)], n=14))
    frag2 = _closed_catmull_rom_path(_harmonic_ring(58, 53, 8.2, 6.5, [(2, 0.10, 0.8)], n=14))
    frag3 = _closed_catmull_rom_path(_harmonic_ring(45, 60, 5.4, 4.8, [(3, 0.06, 1.0)], n=12))
    p = out_dir / "03_tumour_apoptotic.svg"
    p.write_text(
        _svg_wrap([
            f'<path d="{apo_body}" fill="#F0C9D2" stroke="#994B5F" stroke-width="{sw}" stroke-linejoin="round"/>',
            f'<path d="{frag1}" fill="#B9687D" stroke="#7E394B" stroke-width="{sw}" stroke-linejoin="round"/>',
            f'<path d="{frag2}" fill="#B9687D" stroke="#7E394B" stroke-width="{sw}" stroke-linejoin="round"/>',
            f'<path d="{frag3}" fill="#B9687D" stroke="#7E394B" stroke-width="{sw}" stroke-linejoin="round"/>',
        ]),
        encoding="utf-8",
    )
    written.append(p)

    # 6. 04_t_cell_rose — Crisp round cytotoxic T cell with high N/C ratio (rose-pink pastel)
    p = out_dir / "04_t_cell_rose.svg"
    p.write_text(
        _svg_wrap([
            f'<circle cx="50" cy="50" r="35" fill="#F6C8CF" stroke="#A64D5B" stroke-width="{sw}"/>',
            f'<circle cx="51.5" cy="49.5" r="24.5" fill="#DC8795" stroke="#8A3B48" stroke-width="{sw}"/>',
        ]),
        encoding="utf-8",
    )
    written.append(p)

    # 7. 05_b_cell — Crisp round B lymphocyte (periwinkle-blue pastel)
    p = out_dir / "05_b_cell.svg"
    p.write_text(
        _svg_wrap([
            f'<circle cx="50" cy="50" r="35" fill="#CBD8F6" stroke="#4B6399" stroke-width="{sw}"/>',
            f'<circle cx="48.0" cy="51.0" r="23.0" fill="#89A3DC" stroke="#394E7D" stroke-width="{sw}"/>',
        ]),
        encoding="utf-8",
    )
    written.append(p)

    # 8. 06_dc_mature — Stellate dendritic cell with 6 smooth rounded arms (warm amber-cream)
    dc_body = _closed_catmull_rom_path(
        _harmonic_ring(50, 50, 31, 30, [(6, 0.34, 0.25), (3, 0.06, 1.1)], n=42),
        tension=0.88,
    )
    dc_nuc = _kidney_nucleus_path(50, 50, 12.5, 9.5, rot_deg=10)
    p = out_dir / "06_dc_mature.svg"
    p.write_text(
        _svg_wrap([
            f'<path d="{dc_body}" fill="#F6E2B8" stroke="#9C7430" stroke-width="{sw}" stroke-linejoin="round"/>',
            f'<path d="{dc_nuc}" fill="#D6AD5C" stroke="#7E5B22" stroke-width="{sw}" stroke-linejoin="round"/>',
        ]),
        encoding="utf-8",
    )
    written.append(p)

    # 9. 08_fibroblast — Elongated spindle stromal fibroblast (warm sage-beige)
    fib_pts = [
        (8, 50), (24, 41), (42, 34), (58, 34), (76, 41), (92, 50),
        (76, 59), (58, 66), (42, 66), (24, 59),
    ]
    fib_body = _closed_catmull_rom_path(fib_pts, tension=0.95)
    fib_nuc = _closed_catmull_rom_path(
        [(33, 50), (42, 44.5), (58, 44.5), (67, 50), (58, 55.5), (42, 55.5)],
        tension=0.95,
    )
    p = out_dir / "08_fibroblast.svg"
    p.write_text(
        _svg_wrap([
            f'<path d="{fib_body}" fill="#E1E1CE" stroke="#6E6E52" stroke-width="{sw}" stroke-linejoin="round"/>',
            f'<path d="{fib_nuc}" fill="#AEAE8E" stroke="#55553E" stroke-width="{sw}" stroke-linejoin="round"/>',
        ]),
        encoding="utf-8",
    )
    written.append(p)

    # 10. 09_endothelial — Flattened vessel-lining endothelial tile (muted coral-blush)
    endo_pts = [
        (8, 54), (22, 45), (40, 41), (60, 41), (78, 45), (92, 54),
        (78, 60), (50, 62), (22, 60),
    ]
    endo_body = _closed_catmull_rom_path(endo_pts, tension=0.90)
    endo_nuc = _closed_catmull_rom_path(
        [(35, 51.5), (43, 47.5), (57, 47.5), (65, 51.5), (57, 55.5), (43, 55.5)],
        tension=0.95,
    )
    p = out_dir / "09_endothelial.svg"
    p.write_text(
        _svg_wrap([
            f'<path d="{endo_body}" fill="#F3CBC3" stroke="#9E594E" stroke-width="{sw}" stroke-linejoin="round"/>',
            f'<path d="{endo_nuc}" fill="#D68E82" stroke="#7E4239" stroke-width="{sw}" stroke-linejoin="round"/>',
        ]),
        encoding="utf-8",
    )
    written.append(p)

    return written


BUILD_DEMO_FIGURE_PY = r'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Textbook Tumor Microenvironment (TME) Immune Chemotaxis Demo Builder.

Demonstrates BioFig Studio's full 7-layer vector assembly + overrides + live rebuild loop:
  python build_demo_figure.py
  python build_demo_figure.py --overrides layout_overrides_working.json --commit-spec
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent
KIT_DIR = REPO_ROOT / "skills" / "fig-svg-assemble" / "scripts"
if str(KIT_DIR) not in sys.path:
    sys.path.insert(0, str(KIT_DIR))

from svg_assembler_kit import SvgCanvas, apply_overrides_core  # noqa: E402

FIG_ID = "demo_tme_chemotaxis"
DEFAULT_MASTER_DIR = REPO_ROOT / "examples" / "demo_cells_cc0"

DEFAULT_CONFIG: dict[str, Any] = {
    "fig_id": FIG_ID,
    "canvas": {"width_pt": 600.0, "height_pt": 320.0, "bg": "#FFFFFF"},
    "workbench_meta": {
        "wash_map": {
            "lymphoid_niche": {"svgId": "lymphoid_niche_wash", "label": "Lymphoid Priming Niche"},
            "tumour_nest": {"svgId": "tumour_nest_wash", "label": "Tumour Nest Stroma"},
        },
    },
    "cells": [
        # Vessel-lining endothelial cells (left vertical blood vessel)
        {"id": "endo_l_01", "stem": "09_endothelial", "cx": 42.0, "cy": 82.0, "target_w": 22.0, "rotate_deg": 90.0, "flip_x": False, "layer": "layer_02_vessel_hev"},
        {"id": "endo_l_02", "stem": "09_endothelial", "cx": 42.0, "cy": 146.0, "target_w": 22.0, "rotate_deg": 90.0, "flip_x": False, "layer": "layer_02_vessel_hev"},
        {"id": "endo_l_03", "stem": "09_endothelial", "cx": 42.0, "cy": 212.0, "target_w": 22.0, "rotate_deg": 90.0, "flip_x": False, "layer": "layer_02_vessel_hev"},
        {"id": "endo_l_04", "stem": "09_endothelial", "cx": 42.0, "cy": 274.0, "target_w": 22.0, "rotate_deg": 90.0, "flip_x": False, "layer": "layer_02_vessel_hev"},
        {"id": "endo_r_01", "stem": "09_endothelial", "cx": 96.0, "cy": 82.0, "target_w": 22.0, "rotate_deg": -90.0, "flip_x": False, "layer": "layer_02_vessel_hev"},
        {"id": "endo_r_02", "stem": "09_endothelial", "cx": 96.0, "cy": 218.0, "target_w": 22.0, "rotate_deg": -90.0, "flip_x": False, "layer": "layer_02_vessel_hev"},
        {"id": "endo_r_03", "stem": "09_endothelial", "cx": 96.0, "cy": 274.0, "target_w": 22.0, "rotate_deg": -90.0, "flip_x": False, "layer": "layer_02_vessel_hev"},

        # Circulating & extravasating monocytes
        {"id": "mono_01", "stem": "02_mono_circulating", "cx": 69.0, "cy": 102.0, "target_w": 16.5, "rotate_deg": 10.0, "flip_x": False, "layer": "layer_05_cells"},
        {"id": "mono_02", "stem": "02_mono_circulating", "cx": 69.0, "cy": 182.0, "target_w": 16.5, "rotate_deg": -15.0, "flip_x": False, "layer": "layer_05_cells"},
        {"id": "mono_extrav", "stem": "02_mono_circulating", "cx": 118.0, "cy": 152.0, "target_w": 17.0, "rotate_deg": 6.0, "flip_x": False, "layer": "layer_05_cells"},

        # Polarized macrophages & stromal fibroblasts in central TME stroma
        {"id": "mac_m1_01", "stem": "01_mac_m1", "cx": 225.0, "cy": 122.0, "target_w": 30.0, "rotate_deg": -8.0, "flip_x": False, "layer": "layer_05_cells"},
        {"id": "mac_m2_01", "stem": "01_mac_m2", "cx": 228.0, "cy": 224.0, "target_w": 30.0, "rotate_deg": 12.0, "flip_x": False, "layer": "layer_05_cells"},
        {"id": "caf_01", "stem": "08_fibroblast", "cx": 168.0, "cy": 266.0, "target_w": 32.0, "rotate_deg": -12.0, "flip_x": False, "layer": "layer_05_cells"},
        {"id": "caf_02", "stem": "08_fibroblast", "cx": 292.0, "cy": 274.0, "target_w": 32.0, "rotate_deg": 10.0, "flip_x": True, "layer": "layer_05_cells"},

        # Upper lymphoid antigen-priming niche (DC + T + B lymphocytes)
        {"id": "dc_01", "stem": "06_dc_mature", "cx": 338.0, "cy": 102.0, "target_w": 27.0, "rotate_deg": 8.0, "flip_x": False, "layer": "layer_05_cells"},
        {"id": "t_prime_01", "stem": "04_t_cell_rose", "cx": 372.0, "cy": 84.0, "target_w": 13.0, "rotate_deg": 0.0, "flip_x": False, "layer": "layer_05_cells"},
        {"id": "t_prime_02", "stem": "04_t_cell_rose", "cx": 378.0, "cy": 114.0, "target_w": 13.0, "rotate_deg": 0.0, "flip_x": False, "layer": "layer_05_cells"},
        {"id": "b_cell_01", "stem": "05_b_cell", "cx": 304.0, "cy": 78.0, "target_w": 13.0, "rotate_deg": 0.0, "flip_x": False, "layer": "layer_05_cells"},
        {"id": "b_cell_02", "stem": "05_b_cell", "cx": 326.0, "cy": 68.0, "target_w": 13.0, "rotate_deg": 0.0, "flip_x": False, "layer": "layer_05_cells"},

        # Right tumour nest (viable + apoptotic tumour cells + infiltrating CTLs)
        {"id": "tum_01", "stem": "03_tumour_viable", "cx": 484.0, "cy": 122.0, "target_w": 27.0, "rotate_deg": -10.0, "flip_x": False, "layer": "layer_05_cells"},
        {"id": "tum_02", "stem": "03_tumour_viable", "cx": 524.0, "cy": 116.0, "target_w": 26.5, "rotate_deg": 18.0, "flip_x": True, "layer": "layer_05_cells"},
        {"id": "tum_03", "stem": "03_tumour_viable", "cx": 556.0, "cy": 146.0, "target_w": 27.0, "rotate_deg": -22.0, "flip_x": False, "layer": "layer_05_cells"},
        {"id": "tum_04", "stem": "03_tumour_viable", "cx": 506.0, "cy": 162.0, "target_w": 27.5, "rotate_deg": 8.0, "flip_x": False, "layer": "layer_05_cells"},
        {"id": "tum_05", "stem": "03_tumour_viable", "cx": 544.0, "cy": 196.0, "target_w": 26.5, "rotate_deg": 24.0, "flip_x": True, "layer": "layer_05_cells"},
        {"id": "tum_06", "stem": "03_tumour_viable", "cx": 496.0, "cy": 214.0, "target_w": 27.0, "rotate_deg": -14.0, "flip_x": False, "layer": "layer_05_cells"},
        {"id": "tum_apo_01", "stem": "03_tumour_apoptotic", "cx": 456.0, "cy": 168.0, "target_w": 25.0, "rotate_deg": 12.0, "flip_x": False, "layer": "layer_05_cells"},
        {"id": "tum_apo_02", "stem": "03_tumour_apoptotic", "cx": 460.0, "cy": 228.0, "target_w": 24.5, "rotate_deg": -18.0, "flip_x": True, "layer": "layer_05_cells"},
        {"id": "ctl_01", "stem": "04_t_cell_rose", "cx": 430.0, "cy": 148.0, "target_w": 13.0, "rotate_deg": 0.0, "flip_x": False, "layer": "layer_05_cells"},
        {"id": "ctl_02", "stem": "04_t_cell_rose", "cx": 432.0, "cy": 200.0, "target_w": 13.0, "rotate_deg": 0.0, "flip_x": False, "layer": "layer_05_cells"},
    ],
    "added_cells": [],
    "deleted_cells": [],
    "arrows": [
        # Extravasation & monocyte recruitment (established solid)
        {"id": "arr_extrav", "pts": [[82.0, 152.0], [96.0, 152.0], [105.0, 152.0]], "color": "#416B94", "stroke_width": 1.05, "dashed": False},
        # Differentiation into M1 & M2
        {"id": "arr_to_m1", "pts": [[136.0, 146.0], [168.0, 128.0], [202.0, 124.0]], "color": "#3E7561", "stroke_width": 1.0, "dashed": False},
        {"id": "arr_to_m2", "pts": [[136.0, 162.0], [168.0, 200.0], [202.0, 218.0]], "color": "#65558A", "stroke_width": 1.0, "dashed": False},
        # Context-dependent M1 <-> M2 plasticity (proposed dashed)
        {"id": "arr_plasticity", "pts": [[226.0, 146.0], [216.0, 173.0], [226.0, 200.0]], "color": "#64748B", "stroke_width": 0.95, "dashed": True},
        # M1 cytokine priming -> DC / T niche
        {"id": "arr_m1_dc", "pts": [[248.0, 114.0], [282.0, 102.0], [316.0, 102.0]], "color": "#3E7561", "stroke_width": 1.0, "dashed": False},
        # Primed CTL migration -> tumour nest
        {"id": "arr_ctl_mig", "pts": [[388.0, 118.0], [412.0, 128.0], [424.0, 139.0]], "color": "#A64D5B", "stroke_width": 1.05, "dashed": False},
        # CTL killing -> apoptotic tumour cell
        {"id": "arr_ctl_kill", "pts": [[439.0, 156.0], [444.0, 160.0], [447.0, 163.0]], "color": "#A64D5B", "stroke_width": 1.0, "dashed": False},
        # M2/CAF stromal immunosuppression (dashed proposed crosstalk)
        {"id": "arr_m2_supp", "pts": [[252.0, 224.0], [336.0, 222.0], [418.0, 204.0]], "color": "#65558A", "stroke_width": 1.0, "dashed": True},
    ],
    "labels": {
        "panel_title": {"x": 18.0, "y": 22.0, "anchor": "start", "preset": "title", "lines": ["a  Tumour microenvironment immune chemotaxis & crosstalk (Demo)"]},
        "hdr_vessel": {"x": 69.0, "y": 46.0, "anchor": "middle", "preset": "zone_header", "lines": ["Vascular lumen"]},
        "hdr_stroma": {"x": 224.0, "y": 46.0, "anchor": "middle", "preset": "zone_header", "lines": ["Stromal recruitment zone"]},
        "hdr_lymph": {"x": 344.0, "y": 46.0, "anchor": "middle", "preset": "zone_header", "lines": ["Antigen priming"]},
        "hdr_tumour": {"x": 512.0, "y": 46.0, "anchor": "middle", "preset": "zone_header", "lines": ["Tumour nest"]},
        "lbl_mono": {"x": 69.0, "y": 124.0, "anchor": "middle", "preset": "body", "lines": ["Circulating", "monocyte"]},
        "lbl_extrav": {"x": 124.0, "y": 176.0, "anchor": "middle", "preset": "caption_gene", "lines": ["CCL2 / CCR2", "extravasation"]},
        "lbl_m1": {"x": 225.0, "y": 95.0, "anchor": "middle", "preset": "body", "lines": ["M1 macrophage"]},
        "lbl_m1_sig": {"x": 270.0, "y": 95.0, "anchor": "middle", "preset": "caption_gene", "lines": ["IL-12 / CXCL9"]},
        "lbl_m2": {"x": 228.0, "y": 250.0, "anchor": "middle", "preset": "body", "lines": ["M2 macrophage"]},
        "lbl_plasticity": {"x": 208.0, "y": 173.0, "anchor": "end", "preset": "caption_gene", "lines": ["Plasticity", "(proposed)"]},
        "lbl_dc": {"x": 340.0, "y": 130.0, "anchor": "middle", "preset": "body", "lines": ["Mature DC"]},
        "lbl_tb": {"x": 388.0, "y": 62.0, "anchor": "middle", "preset": "caption_gene", "lines": ["T / B cells"]},
        "lbl_caf": {"x": 230.0, "y": 289.0, "anchor": "middle", "preset": "caption_gene", "lines": ["Stromal fibroblasts (CAF)"]},
        "lbl_supp": {"x": 336.0, "y": 236.0, "anchor": "middle", "preset": "caption_gene", "lines": ["TGF-beta / IL-10 (context-dependent)"]},
        "lbl_ctl": {"x": 420.0, "y": 175.0, "anchor": "end", "preset": "body", "lines": ["Cytotoxic", "T cell"]},
        "lbl_tumour_viable": {"x": 524.0, "y": 90.0, "anchor": "middle", "preset": "body", "lines": ["Viable tumour cells"]},
        "lbl_tumour_apo": {"x": 456.0, "y": 254.0, "anchor": "middle", "preset": "body", "lines": ["Apoptotic", "tumour cell"]},
        "legend_line": {"x": 18.0, "y": 308.0, "anchor": "start", "preset": "caption_gene", "lines": ["Solid arrows: established pathways   |   Dashed arrows: proposed / context-dependent interactions   |   Scale: tight_body calibrated"]},
    },
    "custom_labels": [],
    "annotations": [],
}


def _atomic_write_json(target: Path, obj: dict[str, Any]) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".cfg_", suffix=".json", dir=str(target.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(obj, fh, ensure_ascii=False, indent=2)
        os.replace(tmp_name, target)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def load_base_config(cfg_path: Path) -> dict[str, Any]:
    if cfg_path.exists():
        return json.loads(cfg_path.read_text(encoding="utf-8"))
    return json.loads(json.dumps(DEFAULT_CONFIG))


def render_figure(cfg: dict[str, Any], svg_out: Path, master_dir: Path) -> Path:
    cv_spec = cfg.get("canvas") or {}
    w = float(cv_spec.get("width_pt", 600.0))
    h = float(cv_spec.get("height_pt", 320.0))
    canvas = SvgCanvas(width=w, height=h, bg=str(cv_spec.get("bg", "#FFFFFF")), master_dir=master_dir)

    # Layer 1: Subtle background tissue compartments
    l1 = canvas.layers["layer_01_bg_stroma"]
    ET.SubElement(l1, "rect", {"id": "stroma_bg_panel", "x": "110", "y": "34", "width": "476", "height": "262", "rx": "12", "fill": "#FAFBFD", "stroke": "#E6ECF2", "stroke-width": "0.9"})

    # Layer 2: Blood vessel lumen & walls
    l2 = canvas.layers["layer_02_vessel_hev"]
    ET.SubElement(l2, "rect", {"id": "vessel_lumen_fill", "x": "42", "y": "54", "width": "54", "height": "240", "rx": "8", "fill": "#FDF0EE"})
    ET.SubElement(l2, "line", {"id": "vessel_wall_left", "x1": "42", "y1": "54", "x2": "42", "y2": "294", "stroke": "#C9857A", "stroke-width": "1.6", "stroke-linecap": "round"})
    ET.SubElement(l2, "line", {"id": "vessel_wall_right_top", "x1": "96", "y1": "54", "x2": "96", "y2": "126", "stroke": "#C9857A", "stroke-width": "1.6", "stroke-linecap": "round"})
    ET.SubElement(l2, "line", {"id": "vessel_wall_right_bot", "x1": "96", "y1": "178", "x2": "96", "y2": "294", "stroke": "#C9857A", "stroke-width": "1.6", "stroke-linecap": "round"})

    # Layer 4: Soft zone washes (lymphoid priming niche & tumour nest)
    l4 = canvas.layers["layer_04_tls_tumour_bg"]
    ET.SubElement(
        l4,
        "ellipse",
        {
            "id": "lymphoid_niche_wash",
            "cx": "344",
            "cy": "98",
            "rx": "62",
            "ry": "44",
            "fill": "#DCE7FA",
            "fill-opacity": "0.35",
            "stroke": "#9FB7E3",
            "stroke-width": "0.85",
            "stroke-dasharray": "3,2.5",
        },
    )
    ET.SubElement(
        l4,
        "ellipse",
        {
            "id": "tumour_nest_wash",
            "cx": "508",
            "cy": "174",
            "rx": "74",
            "ry": "86",
            "fill": "#FCE3D2",
            "fill-opacity": "0.38",
            "stroke": "#E0B396",
            "stroke-width": "0.85",
        },
    )

    deleted = {str(x) for x in (cfg.get("deleted_cells") or [])}
    all_cells = list(cfg.get("cells") or []) + list(cfg.get("added_cells") or [])
    for c in all_cells:
        if not isinstance(c, dict):
            continue
        cid = str(c.get("id") or "")
        if cid in deleted:
            continue
        stem = str(c.get("stem") or "")
        if not stem:
            continue
        canvas.place_master_cell(
            cell_stem=stem,
            cx=float(c.get("cx", 100.0)),
            cy=float(c.get("cy", 100.0)),
            target_w=float(c.get("target_w", 24.0)),
            rotate_deg=float(c.get("rotate_deg", 0.0)),
            flip_x=bool(c.get("flip_x", False)),
            flip_y=bool(c.get("flip_y", False)),
            scale_by="tight_body",
            instance_id=cid or None,
            layer=str(c.get("layer") or "layer_05_cells"),
        )

    for arr in (cfg.get("arrows") or []):
        if not isinstance(arr, dict):
            continue
        pts = [(float(p[0]), float(p[1])) for p in (arr.get("pts") or []) if len(p) >= 2]
        if len(pts) < 2:
            continue
        canvas.add_arrow(
            "layer_06_arrows",
            pts,
            color=str(arr.get("color", "#52606D")),
            stroke_width=float(arr.get("stroke_width", 1.0)),
            dashed=bool(arr.get("dashed", False)),
            head_style="notched",
            arrow_id=str(arr.get("id") or "") or None,
        )

    def _draw_label(lid: str, spec: dict[str, Any]) -> None:
        if spec.get("deleted"):
            return
        lines = spec.get("lines") or []
        if not lines:
            return
        weight = "bold" if spec.get("bold") else None
        canvas.add_label(
            "layer_07_labels",
            x=float(spec.get("x", 0.0)),
            y=float(spec.get("y", 0.0)),
            lines=list(lines),
            font_size=spec.get("font_size"),
            fill=spec.get("fill"),
            weight=weight,
            italic=bool(spec.get("italic", False)),
            anchor=str(spec.get("anchor", "middle")),
            preset=spec.get("preset"),
            label_id=lid,
        )

    labels_cfg = cfg.get("labels") or {}
    if isinstance(labels_cfg, dict):
        for lid, lspec in labels_cfg.items():
            if isinstance(lspec, dict):
                _draw_label(str(lid), lspec)
    for cl in (cfg.get("custom_labels") or []):
        if isinstance(cl, dict) and cl.get("id"):
            _draw_label(str(cl["id"]), cl)

    return canvas.save(svg_out)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build BioFig Studio TME demo figure SVG.")
    parser.add_argument("--overrides", type=Path, default=None, help="Optional Studio overrides JSON to merge")
    parser.add_argument("--commit-spec", action="store_true", help="Write merged config back to JSON")
    parser.add_argument("--output-dir", type=Path, default=HERE, help="Output directory")
    parser.add_argument("--master-dir", type=Path, default=DEFAULT_MASTER_DIR, help="Master cell SVG directory")
    args = parser.parse_args()

    out_dir = args.output_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    cfg_path = out_dir / f"{FIG_ID}_layout_config.json"
    svg_path = out_dir / f"{FIG_ID}.svg"

    cfg = load_base_config(cfg_path)
    if args.overrides and args.overrides.exists():
        ov = json.loads(args.overrides.read_text(encoding="utf-8"))
        cfg, unhandled = apply_overrides_core(cfg, ov)
        if isinstance(ov.get("arrows"), list):
            cfg["arrows"] = ov["arrows"]
            unhandled = [k for k in unhandled if k != "arrows"]
        if unhandled:
            print(f"NOTE: unhandled keys: {', '.join(unhandled)}")

    if args.commit_spec or not cfg_path.exists():
        _atomic_write_json(cfg_path, cfg)

    render_figure(cfg, svg_path, args.master_dir)
    print(f"BUILT_SVG {svg_path}")
    print(f"CONFIG    {cfg_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''


def seed_demo_handoff(demo_dir: Path) -> None:
    """Create sample working overrides + .biofig handoff & reply showcasing the Human <-> AI pin protocol."""
    sample_pins = [
        {
            "id": 1,
            "uid": "pin_demo_01",
            "x": 225.0,
            "y": 106.0,
            "target": "mac_m1_01",
            "note": "Keep M1 macrophage dashed plasticity arrow subtle so established vs proposed evidence stays clear.",
            "resolved": False,
        },
        {
            "id": 2,
            "uid": "pin_demo_02",
            "x": 456.0,
            "y": 152.0,
            "target": "tum_apo_01",
            "note": "Try dragging this cell or dropping a new cell from the left Library drawer, then click Live QA!",
            "resolved": False,
        },
    ]
    working = {
        "schema_version": "biofig_overrides_v2",
        "fig_id": "demo_tme_chemotaxis",
        "annotations": sample_pins,
    }
    (demo_dir / "layout_overrides_working.json").write_text(
        json.dumps(working, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    biofig_dir = demo_dir / ".biofig"
    biofig_dir.mkdir(parents=True, exist_ok=True)
    handoff = {
        "schema": "biofig_handoff_v1",
        "fig_id": "demo_tme_chemotaxis",
        "updated_at": "2026-12-13T00:00:00Z",
        "annotations": sample_pins,
        "changed_since_rebuild": ["mac_m1_01", "arr_plasticity"],
        "qa_summary": {"errors": 0, "warnings": 0, "passed": 5},
    }
    (biofig_dir / "handoff.json").write_text(
        json.dumps(handoff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (biofig_dir / "HANDOFF.md").write_text(
        "# BioFig Handoff — demo_tme_chemotaxis\n\n"
        "- QA Summary: `0` errors, `0` warnings, `5` passed\n"
        "- Open Pins:\n"
        "  - `[pin_demo_01]` (`mac_m1_01`): Keep M1 macrophage dashed plasticity arrow subtle so established vs proposed evidence stays clear.\n"
        "  - `[pin_demo_02]` (`tum_apo_01`): Try dragging this cell or dropping a new cell from the left Library drawer, then click Live QA!\n",
        encoding="utf-8",
    )
    reply = {
        "schema": "biofig_handoff_reply_v1",
        "updated_at": "2026-12-13T00:01:00Z",
        "replies": [
            {
                "uid": "pin_demo_01",
                "status": "done",
                "reason": "Calibrated arr_plasticity to 0.95 pt dashed slate (#64748B) to distinguish proposed plasticity from solid established pathways.",
                "changed": ["arr_plasticity"],
            }
        ],
    }
    (biofig_dir / "handoff_reply.json").write_text(
        json.dumps(reply, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
