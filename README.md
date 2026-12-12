# BioFig Studio

**Interactive Biomedical Vector Figure Workbench & Human-in-the-Loop AI Agent Handoff Studio**

[![Live Interactive Demo](https://img.shields.io/badge/Live_Demo-Try_in_Browser_(Zero_Install)-2563EB?style=for-the-badge)](https://wolfram-yun.github.io/BioFig-Studio/)
[![License: MIT](https://img.shields.io/badge/License-MIT-10B981?style=for-the-badge)](./LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge)](#quickstart)
[![Illustrator Safe](https://img.shields.io/badge/Output-Illustrator_Native_SVG-F97316?style=for-the-badge)](#architecture)

[English](#english) | [简体中文](#简体中文)

---

<a id="english"></a>
## English

### Why BioFig Studio?

Scientific mechanism figures usually get stuck between two extremes:
- **Drag-and-drop web tools (e.g., BioRender)**: paid subscriptions, locked proprietary assets, and impossible for AI coding agents to co-edit reproducibly.
- **Pure code / AI raster generators**: AI rasters cannot be edited cleanly in Adobe Illustrator, while tweaking cell coordinates by `< 2 pt` through pure text prompts wastes tokens and patience.

**BioFig Studio** bridges both worlds with a **3-mode, zero-npm, zero-port architecture**:
1. **AI builds the 85% reproducible 7-layer vector figure** using the 0-dependency Python `svg_assembler_kit.py` with real **`tight_body` biological scaling** (ignoring SVG whitespace margins) and publication-safe Illustrator SVG output (no `<clipPath>`, `<style>`, or `<image>`).
2. **You fine-tune visually in BioFig Studio** — drag/align cells, drop master cells from the library drawer, tweak curved mechanism arrows (solid = established, dashed = proposed), run real-time **Scientific QA** (font-size floor, label collisions, canvas bounds), and press `N` to drop **review pin annotations**.
3. **Human ↔ AI Handoff Loop (`.biofig/`)**: Press `Ctrl+Shift+H` to write a compact `.biofig/handoff.json`. Your AI agent reads a `<= 30`-line summary via `biofig_handoff.py read`, updates the Python builder, writes per-pin receipts (`done` / `rejected`), and BioFig Studio hot-reloads the updated SVG and turns resolved pins green.

> **Try it right now without installing anything**:
> **[Launch Interactive Browser Demo (GitHub Pages)](https://wolfram-yun.github.io/BioFig-Studio/)**
> *(Drag cells, open the left Cell Library drawer, click **Run Check** in Pins/QA, toggle **Dark/Light** theme, or click **`中文`/`EN`** in the top bar.)*

### Showcase

| Interactive Workbench (Dark Studio Theme, EN) | Light Theme & Built-in EN/ZH Toggle |
|---|---|
| ![Workbench Dark](docs/screenshots/workbench_dark_en.png) | ![Workbench Light](docs/screenshots/workbench_light_en.png) |

| Unified Project Hub & 10 CC0 Vector Cell Gallery |
|---|
| ![Hub Gallery](docs/screenshots/hub_gallery_en.png) |

### Platform & Maintenance Scope

- **Windows 10 / 11 (Primary — Native Zero-Port Desktop App)**: Runs via `pywebview` + native Edge WebView2 using `file:///` direct loading and in-process `js_api` IPC (**zero HTTP server, zero localhost ports** — immune to corporate VPN / proxy interception).
- **macOS / Linux (Browser Offline & Local Mode)**: Generate standalone single-file HTML workbenches with `build_workbench.py --mode offline` or serve locally with `workbench_server.py` (works in any modern browser with zero frontend build tools).

### Quickstart

```bash
git clone https://github.com/Wolfram-yun/BioFig-Studio.git
cd BioFig-Studio
pip install -r requirements.txt

# 1. Launch the native desktop studio (opens the pre-bundled TME demo & 10 CC0 cells)
python biofig_studio.py

# 2. Or jump directly into the included textbook TME demo figure
python biofig_studio.py --project examples/demo_tme_chemotaxis

# 3. Cross-platform zero-dependency offline HTML export (macOS / Linux / sharing)
python skills/fig-svg-assemble/scripts/build_workbench.py   --svg examples/demo_tme_chemotaxis/demo_tme_chemotaxis.svg   --config examples/demo_tme_chemotaxis/demo_tme_chemotaxis_layout_config.json   --master-dir examples/demo_cells_cc0   --output demo_workbench.html --mode offline --lang en
```

### Architecture & Key Capabilities

```text
AI Agent (fig-svg-assemble skill)
   │  1. Builds 7-layer SVG via svg_assembler_kit.py (tight_body scaling + CC0/custom masters)
   ▼
BioFig Studio (Native Zero-Port Desktop / Standalone Offline HTML)
   │  2. Human drags cells, aligns labels, runs Live Scientific QA, drops review pins (N)
   │  3. Saves layout_overrides_working.json + .biofig/handoff.json (Ctrl+S / Ctrl+Shift+H)
   ▼
biofig_handoff.py read / reply
   │  4. Agent reads <=30-line summary, rebuilds SVG (--overrides --commit-spec), writes receipts
   ▼
Hot-Reload + Illustrator-Safe .svg / 3x .png Export
```

- **Zero frontend build chain**: Pure Python + Vanilla JS/CSS/HTML (`14` ordered JS modules bundled cleanly without npm/Webpack).
- **Built-in EN / 中文 UI toggle**: English default for international collaboration with one-click instant switching to Chinese.
- **10 Original CC0 Vector Master Cells**: Mathematically generated smooth Bezier pastel cells (`examples/demo_cells_cc0/`) calibrated by `tight_body` width with uniform `1.65 pt` strokes.
- **Agent-Ready Skill**: Mount this repository directly into Antigravity (`plugin.json`) or copy `skills/fig-svg-assemble/` into Claude Code / Codex / Open-Standard agents.
- **Related Suite**: Looking for AI prompt design, Google Flow batching, Obsidian galleries, or bitmap-to-uniform-stroke SVG vectorization? See [**biomed-figure-skills**](https://github.com/Wolfram-yun/biomed-figure-skills).

### Running Offline Tests

```bash
python -m unittest discover -s tests -p "test_*.py"
```

---

<a id="简体中文"></a>
## 简体中文

### 为什么做 BioFig Studio？

科研机制图长期卡在两个极端之间：
- **拖拽类在线工具（如 BioRender）**：付费订阅、素材封闭、无法与 AI 编程 Agent 联动复用代码；
- **纯 AI 生图或纯代码写 SVG**：AI 位图没法进 Illustrator 精修，而靠纯文字让 AI 微调 `< 2 pt` 坐标既费额度又磨人。

**BioFig Studio** 用一套**零 npm 构建、零本地端口占用**的三模架构把两端打通：
1. **AI 负责拼出 85% 可复现的 7 图层矢量图**：通过 0 外部依赖的 `svg_assembler_kit.py`，按扣除白边后的真实胞体宽（`tight_body`）锁定生物相对比例，直接输出 Illustrator 安全子集 SVG。
2. **你在桌面工作台里做可视化精调**：拖拽对齐、从左侧抽屉拖放母版细胞、调节实线（已证实）/虚线（推测）机制箭头、一键跑**实时科研质检**（字号底线、遮挡与越界），按 `N` 直接在画布上**插图钉写批注**。
3. **人机交接闭环（`.biofig/`）**：按 `Ctrl+Shift+H` 写出精简交接单，AI 运行 `biofig_handoff.py read` 只读 ≤30 行摘要即可改脚本重渲染并写回每条批注的 `done/rejected` 回执，工作台 2 秒内弹出热刷新提示并把已完成图钉标绿。

> **免安装在线试玩（GitHub Pages）**：
> **[点击在浏览器直接体验 BioFig Studio](https://wolfram-yun.github.io/BioFig-Studio/)**
> *（支持直接拖细胞、展开左侧细胞母版库、点击右侧「科研质检」、切换深浅色主题，以及右上角 **`EN / 中文`** 一键切换界面语言。）*

### 平台定位与快速开始

- **Windows 10 / 11（主力原生桌面版）**：基于 `pywebview` + 系统自带 Edge WebView2，`file:///` 直载 + 进程内 IPC，**零 HTTP 端口**（完全不怕校园 VPN 或本地代理拦截）。
- **macOS / Linux（浏览器离线/本地模式）**：通过 `build_workbench.py --mode offline` 导出单文件离线 HTML，在任意现代浏览器打开即可完整交互。

```bash
git clone https://github.com/Wolfram-yun/BioFig-Studio.git
cd BioFig-Studio
pip install -r requirements.txt

# 启动原生桌面总台（内置 10 个原创 CC0 细胞母版 + 通用肿瘤微环境示例图）
python biofig_studio.py
```

### 配套仓库
- 若需要上游机制图提示词工程、Obsidian 看片台归档或位图转 `1.65 pt` 均宽矢量管线，请搭配使用 [**biomed-figure-skills**](https://github.com/Wolfram-yun/biomed-figure-skills)。
- 详见 [`.biofig/` 人机交接协议规范](./docs/HANDOFF_PROTOCOL.md)。

## License

Code is released under the [MIT License](./LICENSE). Example cell vector SVGs in `examples/demo_cells_cc0/` are dedicated to the public domain (CC0 1.0).
