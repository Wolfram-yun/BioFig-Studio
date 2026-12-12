#!/usr/bin/env python3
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
