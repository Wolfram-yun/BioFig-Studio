#!/usr/bin/env python3
"""
codex_fig_dispatch.py — BioFig Studio -> Codex CLI dispatcher for scientific figure pipeline

Two core modes:
  1) audit   <fig_dir> : Step 6 multimodal visual + scientific audit via `gpt-6.3-astra`
                         (read-only sandbox + `-i` full PNG & 4x 2x-tiles + manifest/lint JSON)
  2) handoff <fig_dir> : Step 5 SVG build / BioFig Studio annotation handoff via `gpt-6.2-sol`
                         (workspace-write sandbox, 2-round stop-loss, mandatory `biofig_handoff.py reply`)
                         Pass `--arch` to escalate to `gpt-6.3-astra` (`fig-arch`) for complex
                         first-draft geometry / hard debugging.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
PYTHON_EXE = Path(sys.executable)
CODEX_WORKER = Path(os.environ.get("CODEX_WORKER_PATH", str(SCRIPT_DIR / "codex_worker.py")))
BIOFIG_HANDOFF = SCRIPT_DIR / "biofig_handoff.py"
RENDER_AND_LINT = SCRIPT_DIR / "render_and_lint.py"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _find_single(fig_dir: Path, patterns: List[str]) -> Optional[Path]:
    for pat in patterns:
        hits = sorted(fig_dir.glob(pat))
        if hits:
            return hits[0]
    return None


def _resolve_audit_assets(
    fig_dir: Path, explicit_svg: Optional[str] = None
) -> Tuple[Optional[Path], Optional[Path], Path, List[Path], Optional[Dict]]:
    """Resolve svg, manifest, lint_report.json, and images with ambiguity & freshness checks."""
    lint_json = fig_dir / "_lint" / "lint_report.json"
    lint_data: Optional[Dict] = None
    if lint_json.is_file():
        try:
            lint_data = json.loads(lint_json.read_text(encoding="utf-8"))
        except Exception as exc:
            raise ValueError(f"E_LINT_JSON_INVALID | 无法解析 {lint_json}: {exc}")

    # 1) Resolve target SVG
    svg_file: Optional[Path] = None
    if explicit_svg:
        cand = Path(explicit_svg).resolve()
        if not cand.is_file():
            raise ValueError(f"E_SVG_MISSING | 指定 SVG 不存在: {cand}")
        svg_file = cand
    elif lint_data and lint_data.get("svg_path") and Path(str(lint_data["svg_path"])).is_file():
        svg_file = Path(str(lint_data["svg_path"])).resolve()
    else:
        svgs = sorted(fig_dir.glob("*.svg"))
        if len(svgs) > 1:
            raise ValueError(
                f"E_AMBIGUOUS_SVG | {fig_dir} 内存在多份 SVG ({', '.join(p.name for p in svgs)})，请显式传 --svg 或先重跑 render_and_lint.py"
            )
        svg_file = svgs[0] if svgs else None

    # 2) Resolve manifest
    manifest: Optional[Path] = None
    if lint_data and lint_data.get("manifest_path") and Path(str(lint_data["manifest_path"])).is_file():
        manifest = Path(str(lint_data["manifest_path"])).resolve()
    else:
        manifest = _find_single(fig_dir, ["layout_manifest.json", "*manifest*.json"])

    # 3) Freshness check against lint_report.json hashes
    if lint_data is not None:
        bound_svg_sha = str(lint_data.get("svg_sha256") or "").strip()
        if bound_svg_sha:
            if svg_file and svg_file.is_file():
                cur_svg_sha = _sha256_file(svg_file)
                if cur_svg_sha != bound_svg_sha:
                    raise ValueError(
                        f"E_STALE_LINT_REPORT | {svg_file.name} 自上次机检后已修改 "
                        f"(lint_report generated_at={lint_data.get('generated_at', '?')})；"
                        f"请先重新运行 render_and_lint.py 再执行 Step 6 审图。"
                    )
            bound_mf_sha = str(lint_data.get("manifest_sha256") or "").strip()
            if bound_mf_sha and manifest and manifest.is_file():
                if _sha256_file(manifest) != bound_mf_sha:
                    raise ValueError(
                        f"E_STALE_LINT_REPORT | {manifest.name} 自上次机检后已修改；"
                        f"请先重新运行 render_and_lint.py 再执行 Step 6 审图。"
                    )
            bound_tool_sha = str(lint_data.get("tool_sha256") or "").strip()
            if bound_tool_sha and RENDER_AND_LINT.is_file():
                if _sha256_file(RENDER_AND_LINT) != bound_tool_sha:
                    print(
                        "WARN_LINT_TOOL_CHANGED | render_and_lint.py 哈希与生成 lint_report.json 时不同，建议重跑机检。",
                        file=sys.stderr,
                    )
        else:
            print(
                "WARN_LEGACY_LINT_REPORT | lint_report.json 为旧版（缺少 svg_sha256），建议重跑 render_and_lint.py 以绑定新鲜度。",
                file=sys.stderr,
            )

    # 4) Collect rendered PNGs (prefer exact paths recorded in lint_report.json)
    imgs: List[Path] = []
    if lint_data and lint_data.get("full_png"):
        fp = Path(str(lint_data["full_png"]))
        if fp.is_file():
            imgs.append(fp)
        for tp_str in lint_data.get("tiles") or []:
            tp = Path(str(tp_str))
            if tp.is_file():
                imgs.append(tp)
    if not imgs:
        imgs = _collect_lint_images(fig_dir)

    return svg_file, manifest, lint_json, imgs, lint_data


def _collect_lint_images(fig_dir: Path) -> List[Path]:
    lint_dir = fig_dir / "_lint"
    if not lint_dir.is_dir():
        return []
    full_imgs = sorted(lint_dir.glob("*_full.png"))
    if len(full_imgs) > 1:
        raise ValueError(
            f"E_AMBIGUOUS_FULL_PNG | {lint_dir} 内存在多张 *_full.png ({', '.join(p.name for p in full_imgs)})，"
            f"请清理旧图或重跑 render_and_lint.py 生成带路径绑定的 lint_report.json。"
        )
    tiles = [
        lint_dir / name
        for name in ("tile_1_TL.png", "tile_2_BL.png", "tile_3_TR.png", "tile_4_BR.png")
        if (lint_dir / name).is_file()
    ]
    imgs: List[Path] = []
    if full_imgs:
        imgs.append(full_imgs[0])
    imgs.extend(tiles)
    return imgs


def cmd_audit(args: argparse.Namespace) -> int:
    fig_dir = Path(args.fig_dir).resolve()
    if not fig_dir.is_dir():
        print(f"E_FIG_DIR_MISSING | {fig_dir}", file=sys.stderr)
        return 2

    # Guard against same-family self-audit when geometry was built by Codex fig-arch (gpt-6.3-astra)
    arch_marker = fig_dir / ".biofig" / "arch_marker.json"
    if arch_marker.is_file() and not args.allow_same_family:
        try:
            am = json.loads(arch_marker.read_text(encoding="utf-8"))
        except Exception:
            am = {"requires_cross_family_audit": True}
        if am.get("requires_cross_family_audit", True):
            print(
                f"E_SAME_FAMILY_AUDIT | 该图由 Codex fig-arch ({am.get('model', 'gpt-6.3-astra')}) 构建骨架；"
                f"为保持跨家族异源盲审，Step 6 应交由 Gemini 4 模式 C 终审。"
                f"若确需用 Codex 复核，请显式传 --allow-same-family。",
                file=sys.stderr,
            )
            return 2

    try:
        svg_file, manifest, lint_json, imgs, _lint_data = _resolve_audit_assets(fig_dir, explicit_svg=args.svg)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if not imgs:
        print(
            f"E_LINT_IMAGES_MISSING | No *_full.png / tile_*.png found in {fig_dir / '_lint'}. "
            f"Run render_and_lint.py first.",
            file=sys.stderr,
        )
        return 2

    cfg_file = _find_single(fig_dir, ["*_layout_config.json", "layout_config.json"])

    out_path = Path(args.out).resolve() if args.out else (fig_dir / "_lint" / "CODEX_FIG_AUDIT.md")

    prompt_lines = [
        "# 配图第 6 步 · 异源科学+视觉终审（Codex 只读模式）",
        "",
        "你是一名面向 *Nature Reviews Immunology* / *Nature Immunology* 标准的独立科研机制图审图专家。",
        "当前处于 `read-only` 沙盒：请**不要尝试修改任何文件**，直接将完整终审报告作为你的最终回复输出。",
        "",
        "## 本次审查素材",
        f"- 图目录：`{fig_dir}`",
        f"- 已附带视觉渲染图（共 {len(imgs)} 张，按顺序为全图 + 4 张 2× 局部切片）："
        + ", ".join(p.name for p in imgs),
        f"- 蓝图清单：`{manifest}`" if manifest else "- 蓝图清单：（未找到）",
        f"- 机检报告：`{lint_json}`" if lint_json.is_file() else "- 机检报告：（未找到）",
        f"- 配置文件：`{cfg_file}`" if cfg_file else "- 配置文件：（未找到）",
        f"- 矢量源图：`{svg_file}`" if svg_file else "- 矢量源图：（未找到）",
        "",
        "请先读取上述 `layout_manifest.json` 与 `lint_report.json`（无需通读大段 SVG XML，除非查定位异常），结合附带的 5 张渲染图逐项核查：",
        "1. **生物学因果与机制准确度**：箭头方向、实线/虚线含义、受体/配体/细胞亚群归属与分区定位是否与蓝图一致，有无科学硬错。",
        "2. **顶刊尺度与密度比例**：参考基准（巨噬 `28–30 pt` vs 肿瘤 `25–27 pt` ≈ 1.1:1，单核 `16–17 pt`，T/B `11–12 pt`），核查是否存在细胞比例倒挂、血管腔内细胞压壁、组织区过稀或异常重叠。",
        "3. **视觉排布与可读性**：文字标签压线/压细胞/被遮挡/裁边、双栏字号可读性、箭头穿细胞、配色对比度、图注与画面元素是否一一对应。",
        "4. **严格区分严重程度（避免吹毛求疵）**：将问题明确分为阻断修补项与可选微调项。",
        "",
        "## 输出格式硬要求",
        "- 第 1 行必须严格为：`FIG_VERDICT: PASS` 或 `FIG_VERDICT: NEEDS_FIX`（不加 Markdown 修饰或前导空格）。",
        "- 随后固定分三节：",
        "  - `## 一、阻断级硬错（科学因果 / 比例失真 / 明显遮挡或错位）`（逐条写：切片位置[TL/BL/TR/BR/Full]｜元素ID或名称｜问题事实｜最小改动建议；无则写 `无`）",
        "  - `## 二、视觉与排版中度建议（显著提升顶刊观感）`",
        "  - `## 三、机检与蓝图核对摘要（<=8 行）`",
    ]
    if args.extra_note:
        prompt_lines.extend(["", "## 附加关注点", args.extra_note.strip()])

    prompt_txt = "\n".join(prompt_lines)
    cmd = [
        str(PYTHON_EXE),
        "-X",
        "utf8",
        str(CODEX_WORKER),
        "run",
        "--profile",
        "fig-audit",
        "--cwd",
        str(fig_dir),
        "--out",
        str(out_path),
        "--prompt",
        prompt_txt,
    ]
    if args.model:
        cmd.extend(["--model", args.model])
    if args.effort:
        cmd.extend(["--effort", args.effort])
    if args.timeout:
        cmd.extend(["--timeout", str(args.timeout)])
    for img in imgs:
        cmd.extend(["-i", str(img)])
    if args.dry_run_cmd:
        cmd.append("--dry-run-cmd")

    return subprocess.run(cmd).returncode


def cmd_handoff(args: argparse.Namespace) -> int:
    fig_dir = Path(args.fig_dir).resolve()
    if not fig_dir.is_dir():
        print(f"E_FIG_DIR_MISSING | {fig_dir}", file=sys.stderr)
        return 2

    # Step 1: 0-Token read of BioFig Studio handoff summary (if present)
    handoff_summary = "（未检测到 .biofig 交接单，按附加任务指令执行）"
    if BIOFIG_HANDOFF.is_file():
        cp = subprocess.run(
            [str(PYTHON_EXE), "-X", "utf8", str(BIOFIG_HANDOFF), "read", str(fig_dir)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
        )
        if cp.returncode == 0 and cp.stdout.strip():
            handoff_summary = cp.stdout.strip()
        elif not args.task:
            print(f"E_NO_HANDOFF_OR_TASK | biofig_handoff read returned rc={cp.returncode} and no --task given", file=sys.stderr)
            if cp.stderr.strip():
                print(cp.stderr.strip(), file=sys.stderr)
            return 2

    profile = "fig-arch" if args.arch else "fig-build"
    out_path = Path(args.out).resolve() if args.out else (fig_dir / ".biofig" / "codex_build_summary.md")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    manifest = _find_single(fig_dir, ["layout_manifest.json", "*manifest*.json"])
    build_py = _find_single(fig_dir, ["build_*.py", "assemble_*.py"])

    prompt_lines = [
        f"# 配图第 5 步 · Codex SVG 装配与 BioFig 交接施工（profile={profile}）",
        "",
        "你由总指挥派发，负责在当前图目录内按规范修改装配脚本/配置并跑机检。",
        "",
        "## 必须遵守的硬红线",
        f"1. 统一使用 `{PYTHON_EXE} -X utf8` 运行脚本。",
        "2. 严禁手写细胞/解剖件 SVG `<path>` XML；所有母版细胞必经 `place_master_cell(..., scale_by='tight_body')`。",
        "3. 严禁绕过 Gate 0/1 擅自造缺失资产；若发现确实缺母版，停手报告并标为 `rejected`。",
        "4. **2 轮止损铁律**：修改脚本 → 重渲染 → 跑 `render_and_lint.py` 最多自检 **2 轮**即强制停手（达 85%–90% 停手，禁止 `<2 pt` 死循环）。",
        f"5. 若存在 BioFig 批注 `[uid]`，每处理完一条必须执行：`{PYTHON_EXE} -X utf8 \"{BIOFIG_HANDOFF}\" reply \"{fig_dir}\" --uid <uid> --status done|rejected --reason \"...\"`。",
        "",
        "## 当前图目录上下文",
        f"- 图目录：`{fig_dir}`",
        f"- 装配脚本：`{build_py}`" if build_py else "- 装配脚本：（请按目录内已有脚本定位）",
        f"- 蓝图清单：`{manifest}`" if manifest else "- 蓝图清单：（未找到）",
        f"- 机检脚本：`{RENDER_AND_LINT}`",
        "",
        "## BioFig Studio 交接摘要",
        "```text",
        handoff_summary,
        "```",
    ]
    if args.task:
        prompt_lines.extend(["", "## 总指挥附加施工指令", args.task.strip()])
    prompt_lines.extend([
        "",
        "## 交卷格式",
        "完成后直接输出 **<=10 行**极简中文摘要：包含修改的文件、重渲染与 `render_and_lint.py` 状态、各批注 uid 回执结果、以及仍需人工或第 6 步终审确认的风险点。",
    ])

    cmd = [
        str(PYTHON_EXE),
        "-X",
        "utf8",
        str(CODEX_WORKER),
        "run",
        "--profile",
        profile,
        "--cwd",
        str(fig_dir),
        "--out",
        str(out_path),
        "--prompt",
        "\n".join(prompt_lines),
    ]
    if args.model:
        cmd.extend(["--model", args.model])
    if args.effort:
        cmd.extend(["--effort", args.effort])
    if args.timeout:
        cmd.extend(["--timeout", str(args.timeout)])
    if args.dry_run_cmd:
        cmd.append("--dry-run-cmd")

    rc = subprocess.run(cmd).returncode
    if rc == 0 and args.arch and not args.dry_run_cmd:
        marker_path = fig_dir / ".biofig" / "arch_marker.json"
        marker_path.parent.mkdir(parents=True, exist_ok=True)
        marker_path.write_text(
            json.dumps(
                {
                    "profile": profile,
                    "model": args.model or "gpt-6.3-astra",
                    "recorded_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "requires_cross_family_audit": True,
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
    return rc


def main() -> int:
    p = argparse.ArgumentParser(description="BioFig Studio -> Codex CLI dispatcher for fig-svg-assemble")
    sub = p.add_subparsers(dest="cmd", required=True)

    pa = sub.add_parser("audit", help="Step 6 multimodal visual+scientific audit (gpt-6.3-astra, read-only)")
    pa.add_argument("fig_dir", help="Figure working directory containing _lint/*_full.png & tile_*.png")
    pa.add_argument("--svg", help="Explicit target SVG path (required if multiple .svg exist without lint_report binding)")
    pa.add_argument("--out", help="Output markdown report path (default: <fig_dir>/_lint/CODEX_FIG_AUDIT.md)")
    pa.add_argument("--extra-note", help="Extra focus points for the auditor")
    pa.add_argument("--allow-same-family", action="store_true", help="Allow Codex audit even if built with --arch (gpt-6.3-astra)")
    pa.add_argument("--model", help="Override model (default: gpt-6.3-astra)")
    pa.add_argument("--effort", choices=["low", "medium", "high", "xhigh", "max"], help="Override effort (default: high)")
    pa.add_argument("--timeout", type=int, help="Override hard timeout seconds (default: 300)")
    pa.add_argument("--dry-run-cmd", action="store_true", help="Print resolved codex command without running")

    ph = sub.add_parser("handoff", help="Step 5 SVG build / BioFig handoff edits (gpt-6.2-sol, workspace-write)")
    ph.add_argument("fig_dir", help="Figure working directory")
    ph.add_argument("--task", help="Explicit build/edit instruction (optional if .biofig handoff exists)")
    ph.add_argument("--arch", action="store_true", help="Use fig-arch profile (gpt-6.3-astra high) for complex geometry")
    ph.add_argument("--out", help="Output summary path (default: <fig_dir>/.biofig/codex_build_summary.md)")
    ph.add_argument("--model", help="Override model")
    ph.add_argument("--effort", choices=["low", "medium", "high", "xhigh"], help="Override effort")
    ph.add_argument("--timeout", type=int, help="Override hard timeout seconds")
    ph.add_argument("--dry-run-cmd", action="store_true", help="Print resolved codex command without running")

    args = p.parse_args()
    if args.cmd == "audit":
        return cmd_audit(args)
    return cmd_handoff(args)


if __name__ == "__main__":
    sys.exit(main())
