#!/usr/bin/env python3
"""Verify non-destructive Adobe Illustrator 2024 SVG import, .ai save, and PNG export."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

RUNNER_JSX = Path(r"<skills_dir>\fig-bio-vectorize\scripts\run_illustrator_jsx.py")

JSX_TEMPLATE = r"""// Auto-generated ES3 verification script for Adobe Illustrator 2024.
(function () {
    var svgPath = __SVG_PATH__;
    var aiOutPath = __AI_OUT__;
    var pngOutPath = __PNG_OUT__;
    var reportPath = __REPORT_OUT__;

    function escJson(s) {
        return String(s)
            .replace(/\\/g, "\\\\")
            .replace(/"/g, '\\"')
            .replace(/\r/g, "\\r")
            .replace(/\n/g, "\\n");
    }

    var prevAlerts = app.userInteractionLevel;
    var doc = null;
    var status = "OK";
    var errMsg = "";
    var widthPt = 0;
    var heightPt = 0;
    var layerCount = 0;
    var groupCount = 0;
    var pathCount = 0;
    var textCount = 0;
    var topGroupNames = [];

    try {
        app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
        var svgFile = new File(svgPath);
        if (!svgFile.exists) {
            throw new Error("Input SVG not found: " + svgPath);
        }

        doc = app.open(svgFile);
        widthPt = Math.round(doc.width * 100) / 100;
        heightPt = Math.round(doc.height * 100) / 100;
        layerCount = doc.layers.length;
        groupCount = doc.groupItems.length;
        pathCount = doc.pathItems.length;
        textCount = doc.textFrames.length;

        var i;
        if (doc.layers.length > 0) {
            var topLyr = doc.layers[0];
            for (i = 0; i < topLyr.groupItems.length; i++) {
                topGroupNames.push('"' + escJson(topLyr.groupItems[i].name || ("group_" + i)) + '"');
            }
        }

        var saveOpts = new IllustratorSaveOptions();
        saveOpts.compatibility = Compatibility.ILLUSTRATOR24;
        saveOpts.pdfCompatible = true;
        saveOpts.embedICCProfile = false;
        doc.saveAs(new File(aiOutPath), saveOpts);

        var pngOpts = new ExportOptionsPNG24();
        pngOpts.antiAliasing = true;
        pngOpts.transparency = false;
        pngOpts.artBoardClipping = true;
        pngOpts.horizontalScale = 200;
        pngOpts.verticalScale = 200;
        doc.exportFile(new File(pngOutPath), ExportType.PNG24, pngOpts);
    } catch (e) {
        status = "ERROR";
        errMsg = e && e.message ? e.message : String(e);
    } finally {
        if (doc !== null) {
            try {
                doc.close(SaveOptions.DONOTSAVECHANGES);
            } catch (closeErr) {}
        }
        app.userInteractionLevel = prevAlerts;
    }

    var jsonText = "{\n"
        + '  "status": "' + escJson(status) + '",\n'
        + '  "error": "' + escJson(errMsg) + '",\n'
        + '  "width_pt": ' + widthPt + ',\n'
        + '  "height_pt": ' + heightPt + ',\n'
        + '  "layers": ' + layerCount + ',\n'
        + '  "groupItems": ' + groupCount + ',\n'
        + '  "pathItems": ' + pathCount + ',\n'
        + '  "textFrames": ' + textCount + ',\n'
        + '  "top_groups": [' + topGroupNames.join(", ") + '],\n'
        + '  "ai_out": "' + escJson(aiOutPath) + '",\n'
        + '  "png_out": "' + escJson(pngOutPath) + '"\n'
        + "}\n";

    var rFile = new File(reportPath);
    rFile.encoding = "UTF-8";
    rFile.open("w");
    rFile.write(jsonText);
    rFile.close();
})();
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify SVG import in Adobe Illustrator 2024.")
    parser.add_argument("--svg", required=True, type=Path, help="Input SVG file")
    parser.add_argument("--out-dir", type=Path, default=None, help="Output verification directory")
    parser.add_argument("--timeout", type=int, default=90, help="Hard timeout in seconds")
    parser.add_argument(
        "--auto-quit",
        default="if-launched",
        choices=("if-launched", "always-if-empty", "never"),
    )
    args = parser.parse_args()

    svg_abs = args.svg.resolve()
    if not svg_abs.exists():
        print(f"SVG not found: {svg_abs}", file=sys.stderr)
        return 1
    if not RUNNER_JSX.exists():
        print(f"Missing runner script: {RUNNER_JSX}", file=sys.stderr)
        return 1

    out_dir = (args.out_dir or (svg_abs.parent / "_ai_verify")).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = svg_abs.stem
    jsx_path = out_dir / "verify_import.jsx"
    ai_out = out_dir / f"{stem}_verified.ai"
    png_out = out_dir / f"{stem}_ai_preview.png"
    report_out = out_dir / "ai_verify_report.json"

    jsx_text = (
        JSX_TEMPLATE
        .replace("__SVG_PATH__", json.dumps(svg_abs.as_posix()))
        .replace("__AI_OUT__", json.dumps(ai_out.as_posix()))
        .replace("__PNG_OUT__", json.dumps(png_out.as_posix()))
        .replace("__REPORT_OUT__", json.dumps(report_out.as_posix()))
    )
    jsx_path.write_text(jsx_text, encoding="utf-8")

    cmd = [
        sys.executable,
        str(RUNNER_JSX),
        "--jsx",
        str(jsx_path),
        "--timeout",
        str(args.timeout),
        "--auto-quit",
        args.auto_quit,
    ]
    res = subprocess.run(cmd, text=True)
    if res.returncode != 0:
        return res.returncode

    if not report_out.exists():
        print(f"Verification report missing: {report_out}", file=sys.stderr)
        return 1

    report = json.loads(report_out.read_text(encoding="utf-8"))
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report.get("status") == "OK" else 1


if __name__ == "__main__":
    raise SystemExit(main())
