#!/usr/bin/env python3
"""Overlay a coordinate grid (in pt) on an approved raster reference draft."""

from __future__ import annotations

import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def build_grid(
    src_img: Path,
    out_img: Path,
    width_pt: int = 600,
    height_pt: int = 340,
    scale: int = 2,
    step_pt: int = 50,
) -> None:
    out_w = width_pt * scale
    out_h = height_pt * scale
    out_img.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(src_img).convert("RGBA").resize((out_w, out_h), Image.Resampling.LANCZOS)
    overlay = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", max(12, 8 * scale))
    except OSError:
        font = ImageFont.load_default()

    grid_rgba = (0, 136, 170, 115)
    label_bg = (255, 255, 255, 210)
    label_fg = (0, 110, 140, 255)

    for x_pt in range(0, width_pt + 1, step_pt):
        px = min(x_pt * scale, out_w - 1)
        draw.line([(px, 0), (px, out_h)], fill=grid_rgba, width=2 if x_pt % (step_pt * 2) == 0 else 1)
        if 0 < x_pt < width_pt:
            txt = str(x_pt)
            bbox = draw.textbbox((0, 0), txt, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            draw.rectangle([px + 2, 2, px + tw + 8, th + 6], fill=label_bg)
            draw.text((px + 5, 3), txt, fill=label_fg, font=font)

    for y_pt in range(0, height_pt + 1, step_pt):
        py = min(y_pt * scale, out_h - 1)
        draw.line([(0, py), (out_w, py)], fill=grid_rgba, width=2 if y_pt % (step_pt * 2) == 0 else 1)
        if 0 < y_pt < height_pt:
            txt = str(y_pt)
            bbox = draw.textbbox((0, 0), txt, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
            draw.rectangle([2, py + 2, tw + 8, py + th + 6], fill=label_bg)
            draw.text((5, py + 3), txt, fill=label_fg, font=font)

    draw.rectangle([2, 2, 46, 22], fill=label_bg)
    draw.text((5, 3), "0,0pt", fill=label_fg, font=font)

    out = Image.alpha_composite(img, overlay).convert("RGB")
    out.save(out_img, format="PNG")
    print(f"Saved {out_img} ({out.size[0]}x{out.size[1]})")


def main() -> int:
    parser = argparse.ArgumentParser(description="Overlay a pt coordinate grid on a draft image.")
    parser.add_argument("--input", required=True, type=Path, help="Input raster draft image")
    parser.add_argument("--output", required=True, type=Path, help="Output gridded PNG path")
    parser.add_argument("--width-pt", type=int, default=600)
    parser.add_argument("--height-pt", type=int, default=340)
    parser.add_argument("--scale", type=int, default=2)
    parser.add_argument("--step-pt", type=int, default=50)
    args = parser.parse_args()
    build_grid(args.input, args.output, args.width_pt, args.height_pt, args.scale, args.step_pt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
