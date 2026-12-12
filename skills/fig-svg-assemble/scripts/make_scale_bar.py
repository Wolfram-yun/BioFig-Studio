#!/usr/bin/env python3
"""Generate a 1:1 tight-body cell scale bar preview before M4 assembly (Gate 1)."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from svg_assembler_kit import SvgCanvas, compute_tight_svg_bbox

EDGE_CANDIDATES = (
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
)


def _find_edge() -> str:
    for p in EDGE_CANDIDATES:
        if Path(p).exists():
            return p
    found = shutil.which("msedge")
    if found:
        return found
    raise FileNotFoundError("msedge.exe not found")


def _render_svg(svg_path: Path, png_out: Path, scale_px: int = 3) -> None:
    svg_text = svg_path.read_text(encoding="utf-8")
    root = ET.parse(svg_path).getroot()
    vb = [float(x) for x in re.split(r"[\s,]+", root.attrib["viewBox"].strip()) if x]
    px_w = int(round(vb[2] * scale_px))
    px_h = int(round(vb[3] * scale_px))

    svg_inline = re.sub(r"<\?xml[^>]+\?>\s*", "", svg_text, count=1)
    svg_inline = re.sub(
        r"<svg\b([^>]*)>",
        lambda m: (
            "<svg "
            + re.sub(r'\s(?:width|height)="[^"]*"', "", m.group(1)).strip()
            + f' width="{px_w}px" height="{px_h}px" style="display:block;">'
        ),
        svg_inline,
        count=1,
    )

    edge_exe = _find_edge()
    png_out.parent.mkdir(parents=True, exist_ok=True)
    temp_dir = Path(tempfile.mkdtemp(prefix="edge_scale_bar_"))
    user_data_dir = temp_dir / "profile"
    html_file = temp_dir / "scale.html"
    try:
        html_doc = (
            "<!DOCTYPE html><html><head><meta charset='utf-8'>"
            "<style>html,body{margin:0;padding:0;background:#FFFFFF;overflow:hidden;}</style>"
            f"</head><body>{svg_inline}</body></html>"
        )
        html_file.write_text(html_doc, encoding="utf-8")
        cmd = [
            edge_exe,
            "--headless",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            "--hide-scrollbars",
            f"--user-data-dir={user_data_dir}",
            f"--window-size={px_w},{px_h}",
            f"--screenshot={png_out}",
            html_file.resolve().as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0 or not png_out.exists() or png_out.stat().st_size == 0:
            raise RuntimeError(f"Edge render failed (rc={res.returncode}): {res.stderr.strip()}")
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def build_scale_bar(
    manifest_path: Path,
    png_out: Path,
    svg_out: Path | None = None,
    ref_stem: str = "03_tumour_viable",
) -> dict[str, Any]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    master_dir = Path(manifest["master_svg_dir"])
    footprints: dict[str, float] = manifest["cell_footprints_pt"]
    target_stroke = float(manifest.get("canvas", {}).get("target_cell_stroke_pt", 0.95))

    entries: list[dict[str, Any]] = []
    for stem, target_w in footprints.items():
        svg_file = master_dir / f"{stem}.svg"
        if not svg_file.exists():
            entries.append({"stem": stem, "status": "MISSING", "target_w": float(target_w)})
            continue
        root = ET.parse(svg_file).getroot()
        vb = [float(x) for x in re.split(r"[\s,]+", root.attrib["viewBox"].strip()) if x]
        tight = compute_tight_svg_bbox(root) or (vb[0], vb[1], vb[0] + vb[2], vb[1] + vb[3])
        tw = max(1e-3, tight[2] - tight[0])
        th = max(1e-3, tight[3] - tight[1])
        body_h = float(target_w) * (th / tw)
        entries.append(
            {
                "stem": stem,
                "status": "OK",
                "target_body_w_pt": round(float(target_w), 2),
                "body_h_pt": round(body_h, 2),
                "viewbox_w": round(vb[2], 2),
                "tight_w": round(tw, 2),
            }
        )

    ref_w = next(
        (e["target_body_w_pt"] for e in entries if e["stem"] == ref_stem and e["status"] == "OK"),
        next((e["target_body_w_pt"] for e in entries if e["status"] == "OK"), 26.0),
    )
    for e in entries:
        if e["status"] == "OK":
            e["ratio_vs_ref"] = round(e["target_body_w_pt"] / ref_w, 2)

    ok_entries = [e for e in entries if e["status"] == "OK"]
    cols = min(6, max(1, len(ok_entries)))
    rows = max(1, (len(ok_entries) + cols - 1) // cols)
    cell_slot_w = 96.0
    row_h = 84.0
    canvas_w = max(580.0, 36.0 + cols * cell_slot_w)
    canvas_h = 62.0 + rows * row_h + 24.0

    canvas = SvgCanvas(width=canvas_w, height=canvas_h, bg="#FFFFFF", master_dir=master_dir)
    canvas.add_label(
        "layer_07_labels",
        18,
        22,
        [[f"Gate 1: 1:1 Tight-Body Cell Scale Bar (ref {ref_stem} = {ref_w:.1f} pt)"]],
        preset="title",
        anchor="start",
        label_id="scale_title",
    )

    # 10 pt & 25 pt reference ruler bars at top-right
    rx0 = canvas_w - 130.0
    for r_idx, (r_len, r_txt) in enumerate([(10.0, "10 pt"), (25.0, "25 pt")]):
        ry = 14.0 + r_idx * 14.0
        canvas.add_raw_el(
            "layer_06_arrows",
            "path",
            {
                "id": f"ruler_{r_idx}",
                "d": f"M {rx0:.2f},{ry:.2f} L {rx0 + r_len:.2f},{ry:.2f} M {rx0:.2f},{ry - 3:.2f} L {rx0:.2f},{ry + 3:.2f} M {rx0 + r_len:.2f},{ry - 3:.2f} L {rx0 + r_len:.2f},{ry + 3:.2f}",
                "fill": "none",
                "stroke": "#3B4754",
                "stroke-width": "1.0",
            },
        )
        canvas.add_label(
            "layer_07_labels",
            rx0 + r_len + 6.0,
            ry + 2.2,
            [r_txt],
            preset="caption_gene",
            anchor="start",
            label_id=f"ruler_lbl_{r_idx}",
        )

    for idx, e in enumerate(ok_entries):
        col = idx % cols
        row = idx // cols
        cx = 18.0 + col * cell_slot_w + cell_slot_w * 0.5
        cy = 68.0 + row * row_h

        canvas.add_raw_el(
            "layer_01_bg_stroma",
            "rect",
            {
                "id": f"slot_bg_{idx}",
                "x": f"{cx - cell_slot_w * 0.44:.2f}",
                "y": f"{cy - 28.0:.2f}",
                "width": f"{cell_slot_w * 0.88:.2f}",
                "height": "72.0",
                "rx": "6",
                "fill": "#F8FAFC",
                "stroke": "#E2E8F0",
                "stroke-width": "0.6",
            },
        )
        canvas.place_master_cell(
            e["stem"],
            cx=cx,
            cy=cy,
            target_w=e["target_body_w_pt"],
            scale_by="tight_body",
            instance_id=f"sb_{e['stem']}",
            target_stroke_pt=target_stroke,
        )
        canvas.add_label(
            "layer_07_labels",
            cx,
            cy + 27.0,
            [
                (e["stem"], False, True),
                f"{e['target_body_w_pt']:.1f} pt ({e['ratio_vs_ref']:.2f}x)",
            ],
            preset="caption_gene",
            anchor="middle",
            label_id=f"sb_lbl_{idx}",
        )

    eff_svg_out = svg_out or png_out.with_suffix(".svg")
    canvas.save(eff_svg_out)
    _render_svg(eff_svg_out, png_out, scale_px=3)

    report = {
        "manifest": str(manifest_path),
        "ref_stem": ref_stem,
        "ref_body_w_pt": ref_w,
        "svg_out": str(eff_svg_out),
        "png_out": str(png_out),
        "cells": entries,
    }
    report_path = png_out.parent / f"{png_out.stem}_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Scale bar PNG: {png_out}")
    print(f"Scale bar report: {report_path}")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate 1:1 tight-body cell scale bar preview.")
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--svg-out", type=Path, default=None)
    parser.add_argument("--ref-stem", default="03_tumour_viable")
    args = parser.parse_args()
    build_scale_bar(args.manifest, args.output, args.svg_out, args.ref_stem)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
