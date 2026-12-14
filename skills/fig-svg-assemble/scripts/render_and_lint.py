#!/usr/bin/env python3
"""Headless Edge SVG renderer, detail tile slicer, and 0-token mechanical linter."""

from __future__ import annotations

import argparse
import datetime
import hashlib
import html
import json
import os
import re
import shutil
import statistics
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any
from PIL import Image

EDGE_CANDIDATES = (
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
)

US_SPELLING_PATTERNS = (
    (r"\btumors?\b", "tumour(s)"),
    (r"\bpolarizations?\b", "polarisation(s)"),
    (r"\bsignaling\b", "signalling"),
    (r"\breprogram(?!me)\b", "reprogramme"),
    (r"\bantitumor\b", "antitumour"),
    (r"\bprotumor\b", "protumour"),
)

DEFAULT_TILES = (
    ("tile_1_TL.png", (0.00, 0.00, 0.55, 0.55)),
    ("tile_2_BL.png", (0.00, 0.45, 0.62, 1.00)),
    ("tile_3_TR.png", (0.45, 0.00, 1.00, 0.58)),
    ("tile_4_BR.png", (0.45, 0.45, 1.00, 1.00)),
)


def _strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def find_edge() -> str:
    for p in EDGE_CANDIDATES:
        if os.path.exists(p):
            return p
    found = shutil.which("msedge")
    if found:
        return found
    raise FileNotFoundError("msedge.exe not found in standard Windows locations")


def render_svg_via_edge(
    svg_path: Path,
    out_dir: Path,
    manifest: dict[str, Any],
    scale_px: int = 3,
) -> tuple[Path, list[Path], float, float]:
    out_dir.mkdir(parents=True, exist_ok=True)
    svg_text = svg_path.read_text(encoding="utf-8")
    tree = ET.parse(svg_path)
    root = tree.getroot()
    vb = root.attrib.get("viewBox", "0 0 600 340")
    vb_parts = [float(x) for x in re.split(r"[\s,]+", vb.strip()) if x]
    w_pt, h_pt = vb_parts[2], vb_parts[3]
    px_w = int(round(w_pt * scale_px))
    px_h = int(round(h_pt * scale_px))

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

    edge_exe = find_edge()
    full_png = out_dir / f"{svg_path.stem}_full.png"
    temp_dir = Path(tempfile.mkdtemp(prefix="edge_svg_render_"))
    user_data_dir = temp_dir / "profile"
    html_file = temp_dir / "render.html"

    try:
        html_doc = (
            "<!DOCTYPE html><html><head><meta charset='utf-8'>"
            "<style>html,body{margin:0;padding:0;background:#FFFFFF;overflow:hidden;}</style>"
            f"</head><body>{svg_inline}</body></html>"
        )
        html_file.write_text(html_doc, encoding="utf-8")
        file_url = html_file.resolve().as_uri()
        cmd = [
            edge_exe,
            "--headless",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            "--hide-scrollbars",
            f"--user-data-dir={user_data_dir}",
            f"--window-size={px_w},{px_h}",
            f"--screenshot={full_png}",
            file_url,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if res.returncode != 0 or not full_png.exists() or full_png.stat().st_size == 0:
            raise RuntimeError(
                f"Headless Edge failed (rc={res.returncode}): {res.stderr.strip()}"
            )
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

    im = Image.open(full_png)
    iw, ih = im.size
    custom_tiles = manifest.get("lint_tiles")
    if custom_tiles:
        tiles_spec = [(t["name"], tuple(t["box"])) for t in custom_tiles]
    else:
        tiles_spec = list(DEFAULT_TILES)

    tile_paths: list[Path] = []
    for fname, (x0f, y0f, x1f, y1f) in tiles_spec:
        box = (
            int(round(iw * x0f)),
            int(round(ih * y0f)),
            int(round(iw * x1f)),
            int(round(ih * y1f)),
        )
        tp = out_dir / fname
        im.crop(box).save(tp, format="PNG")
        tile_paths.append(tp)

    return full_png, tile_paths, w_pt, h_pt


def _collect_text_bboxes(root: ET.Element) -> list[dict[str, Any]]:
    boxes: list[dict[str, Any]] = []
    for el in root.iter():
        if _strip_ns(el.tag) != "text":
            continue
        x = float(el.attrib.get("x", "0"))
        y = float(el.attrib.get("y", "0"))
        base_fs = float(el.attrib.get("font-size", "7.0"))
        anchor = el.attrib.get("text-anchor", "start")

        tspans = [c for c in el if _strip_ns(c.tag) == "tspan"]
        lines: list[tuple[str, float]] = []
        if tspans:
            cur_line: list[str] = []
            cur_fs = base_fs
            for sp in tspans:
                if "x" in sp.attrib and cur_line:
                    lines.append(("".join(cur_line), cur_fs))
                    cur_line = []
                sp_fs = float(sp.attrib.get("font-size", str(base_fs)))
                cur_fs = sp_fs
                if sp.text:
                    cur_line.append(sp.text)
            if cur_line:
                lines.append(("".join(cur_line), cur_fs))
        elif el.text:
            lines.append((el.text, base_fs))

        if not lines:
            continue

        max_w = max(len(txt) * fs * 0.54 for txt, fs in lines)
        total_h = sum(fs * 1.22 for _, fs in lines)
        top_y = y - lines[0][1] * 0.85
        bot_y = top_y + total_h

        if anchor == "middle":
            x0, x1 = x - max_w / 2.0, x + max_w / 2.0
        elif anchor == "end":
            x0, x1 = x - max_w, x
        else:
            x0, x1 = x, x + max_w

        boxes.append(
            {
                "id": el.attrib.get("id", ""),
                "text": " | ".join(t for t, _ in lines),
                "x0": round(x0, 2),
                "y0": round(top_y, 2),
                "x1": round(x1, 2),
                "y1": round(bot_y, 2),
            }
        )
    return boxes


def lint_svg(
    svg_path: Path,
    manifest: dict[str, Any],
    w_pt: float,
    h_pt: float,
    starter_mode: bool = False,
) -> dict[str, Any]:
    raw_text = svg_path.read_text(encoding="utf-8")
    tree = ET.parse(svg_path)
    root = tree.getroot()
    min_font_pt = float(manifest.get("canvas", {}).get("min_font_pt", 5.9))
    enforce_british = "british" in str(manifest.get("spelling", "British English")).lower()

    errors: list[str] = []
    warnings: list[str] = []

    bad_tags = [
        marker
        for marker in ("<!DOCTYPE", "<clipPath", "<style", "<image")
        if marker.lower() in raw_text.lower()
    ]
    if bad_tags:
        errors.append(f"illustrator_safety: forbidden constructs found: {bad_tags}")

    id_counts: dict[str, int] = {}
    for el in root.iter():
        eid = el.attrib.get("id")
        if eid:
            id_counts[eid] = id_counts.get(eid, 0) + 1
    dup_ids = [k for k, v in id_counts.items() if v > 1]
    if dup_ids:
        errors.append(f"duplicate_ids: {dup_ids[:10]}")

    small_fonts: list[str] = []
    bad_families: list[str] = []
    us_hits: list[str] = []
    all_text_chunks: list[str] = []

    def walk_text(node: ET.Element, parent_fs: float = 7.0, parent_ff: str = "") -> None:
        tag = _strip_ns(node.tag)
        cur_fs = float(node.attrib.get("font-size", str(parent_fs))) if tag in ("text", "tspan") else parent_fs
        cur_ff = node.attrib.get("font-family", parent_ff) if tag in ("text", "tspan") else parent_ff
        if tag in ("text", "tspan"):
            txt = (node.text or "").strip()
            if txt:
                all_text_chunks.append(txt)
                if cur_fs < min_font_pt - 1e-6:
                    small_fonts.append(f"{node.attrib.get('id', tag)}({cur_fs}pt): {txt[:30]}")
                if cur_ff and not any(
                    k in cur_ff.lower()
                    for k in ("helvetica neue", "helvetica", "arial", "myriad", "sans-serif")
                ):
                    bad_families.append(f"{cur_ff} in {txt[:20]}")
                if enforce_british:
                    for pat, rec in US_SPELLING_PATTERNS:
                        if re.search(pat, txt, flags=re.IGNORECASE):
                            us_hits.append(f"'{txt}' -> use '{rec}'")
        for ch in node:
            walk_text(ch, cur_fs, cur_ff)

    walk_text(root)
    if small_fonts:
        errors.append(f"font_size_below_{min_font_pt}pt: {small_fonts}")
    if bad_families:
        errors.append(f"non_sans_serif_font: {bad_families}")
    if us_hits:
        errors.append(f"american_spelling: {us_hits}")

    boxes = _collect_text_bboxes(root)
    margin_issues: list[str] = []
    overlaps: list[str] = []
    for b in boxes:
        if b["x0"] < 3.0 or b["y0"] < 3.0 or b["x1"] > w_pt - 3.0 or b["y1"] > h_pt - 3.0:
            margin_issues.append(f"{b['id']}({b['text'][:24]}) bbox=({b['x0']},{b['y0']},{b['x1']},{b['y1']})")
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            ow = min(a["x1"], b["x1"]) - max(a["x0"], b["x0"])
            oh = min(a["y1"], b["y1"]) - max(a["y0"], b["y0"])
            if ow > 2.0 and oh > 2.0:
                overlaps.append(
                    f"{a['id']}('{a['text'][:20]}') vs {b['id']}('{b['text'][:20]}') ow={ow:.1f},oh={oh:.1f}"
                )
    if margin_issues:
        warnings.append(f"margin_lt_3pt: {margin_issues}")
    if overlaps:
        errors.append(f"text_bbox_overlap: {overlaps}")

    eff_strokes: list[float] = []
    used_cells: set[str] = set()
    cell_counts: dict[str, int] = {}
    body_widths_by_stem: dict[str, list[float]] = {}

    for el in root.iter():
        if _strip_ns(el.tag) == "g" and "data-cell" in el.attrib:
            cstem = el.attrib["data-cell"]
            used_cells.add(cstem)
            cell_counts[cstem] = cell_counts.get(cstem, 0) + 1
            if "data-body-w" in el.attrib:
                body_widths_by_stem.setdefault(cstem, []).append(float(el.attrib["data-body-w"]))
            scale = float(el.attrib.get("data-scale", "1.0"))
            for child in el.iter():
                if _strip_ns(child.tag) in ("path", "circle", "ellipse", "polygon", "rect"):
                    st = child.attrib.get("stroke", "none")
                    if st and st.lower() != "none":
                        sw = float(child.attrib.get("stroke-width", "1.0"))
                        eff_strokes.append(sw * scale)

    stroke_stats: dict[str, Any] = {"count": len(eff_strokes), "cv_pct": 0.0}
    if eff_strokes:
        mean_sw = statistics.mean(eff_strokes)
        stdev_sw = statistics.pstdev(eff_strokes) if len(eff_strokes) > 1 else 0.0
        cv_pct = (stdev_sw / mean_sw * 100.0) if mean_sw > 0 else 0.0
        stroke_stats = {
            "count": len(eff_strokes),
            "min_pt": round(min(eff_strokes), 4),
            "max_pt": round(max(eff_strokes), 4),
            "mean_pt": round(mean_sw, 4),
            "cv_pct": round(cv_pct, 2),
        }
        if cv_pct > 5.0:
            errors.append(f"cell_stroke_uniformity: CV={cv_pct:.2f}% > 5% ({stroke_stats})")

    density_report: dict[str, Any] = {}
    ratio_report: dict[str, Any] = {}

    if not starter_mode:
        missing_labels: list[str] = []
        missing_cells: list[str] = []
        full_norm = re.sub(r"\s+", " ", html.unescape(" ".join(all_text_chunks))).lower()
        for req in manifest.get("required_labels", []):
            req_norm = re.sub(r"\s+", " ", req).strip().lower()
            if req_norm not in full_norm:
                missing_labels.append(req)
        for req_c in manifest.get("required_master_cells", []):
            if not any(u == req_c or u.startswith(req_c + "_") for u in used_cells):
                missing_cells.append(req_c)
        if missing_labels:
            errors.append(f"missing_required_labels: {missing_labels}")
        if missing_cells:
            errors.append(f"missing_required_master_cells: {missing_cells}")

        for stem_prefix, min_count in manifest.get("density_targets", {}).items():
            matched_cnt = sum(
                cnt
                for s, cnt in cell_counts.items()
                if s == stem_prefix or s.startswith(stem_prefix + "_")
            )
            density_report[stem_prefix] = {"actual": matched_cnt, "min_required": min_count}
            if matched_cnt < int(min_count):
                errors.append(
                    f"density_below_target: '{stem_prefix}' count={matched_cnt} < min {min_count}"
                )

        for rkey, rc in manifest.get("ratio_checks", {}).items():
            num_pref = rc["num"]
            den_pref = rc["den"]
            num_vals = [
                w
                for s, ws in body_widths_by_stem.items()
                if s == num_pref or s.startswith(num_pref + "_")
                for w in ws
            ]
            den_vals = [
                w
                for s, ws in body_widths_by_stem.items()
                if s == den_pref or s.startswith(den_pref + "_")
                for w in ws
            ]
            if num_vals and den_vals:
                ratio = statistics.mean(num_vals) / statistics.mean(den_vals)
                ratio_report[rkey] = {
                    "ratio": round(ratio, 3),
                    "min": rc["min"],
                    "max": rc["max"],
                }
                if ratio < float(rc["min"]) or ratio > float(rc["max"]):
                    errors.append(
                        f"ratio_out_of_range: {rkey}={ratio:.2f} (expected [{rc['min']}, {rc['max']}])"
                    )

    return {
        "status": "PASS" if not errors else "FAIL",
        "starter_mode": starter_mode,
        "canvas_pt": [w_pt, h_pt],
        "illustrator_safety": "PASS" if not bad_tags else "FAIL",
        "duplicate_ids_count": len(dup_ids),
        "text_elements_count": len(boxes),
        "used_master_cells": sorted(used_cells),
        "cell_counts": cell_counts,
        "density_report": density_report,
        "ratio_report": ratio_report,
        "stroke_stats": stroke_stats,
        "errors": errors,
        "warnings": warnings,
    }


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="Render SVG with headless Edge and lint.")
    parser.add_argument("--svg", required=True, type=Path)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--out-dir", type=Path, default=None)
    parser.add_argument("--scale", type=int, default=3)
    parser.add_argument("--starter-mode", action="store_true")
    args = parser.parse_args()

    out_dir = args.out_dir or (args.svg.parent / "renders")
    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    full_png, tiles, w_pt, h_pt = render_svg_via_edge(
        args.svg, out_dir, manifest=manifest, scale_px=args.scale
    )
    report = lint_svg(args.svg, manifest, w_pt, h_pt, starter_mode=args.starter_mode)
    report["svg_path"] = str(args.svg.resolve())
    report["svg_sha256"] = _sha256_file(args.svg)
    report["manifest_path"] = str(args.manifest.resolve())
    report["manifest_sha256"] = _sha256_file(args.manifest)
    report["tool_sha256"] = _sha256_file(Path(__file__).resolve())
    report["generated_at"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    report["full_png"] = str(full_png)
    report["tiles"] = [str(t) for t in tiles]

    report_path = out_dir / "lint_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Status: {report['status']} | Illustrator safety: {report['illustrator_safety']}")
    print(f"Duplicate IDs: {report['duplicate_ids_count']} | Stroke stats: {report['stroke_stats']}")
    if report["density_report"]:
        print(f"Density: {report['density_report']}")
    if report["ratio_report"]:
        print(f"Ratios: {report['ratio_report']}")
    print(f"Full PNG: {full_png}")
    if report["errors"]:
        print("ERRORS:")
        for e in report["errors"]:
            print("  -", e)
    if report["warnings"]:
        print("WARNINGS:")
        for w in report["warnings"]:
            print("  -", w)
    print(f"Report written: {report_path}")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
