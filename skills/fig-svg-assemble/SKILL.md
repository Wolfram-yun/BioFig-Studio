---
name: fig-svg-assemble
description: >-
  Assemble publication-ready, Illustrator-compatible scientific mechanism SVGs by combining
  Gemini 4 scientific blueprints (layout_manifest.json), Nano Banana 2 gridded reference drafts,
  canonical master cell SVGs (via fig-bio-vectorize), and Codex CLI / BioFig Studio code assembly
  (default gpt-6.2-sol; --arch gpt-6.3-astra; IDE Agent fallback) with Gate 0 missing-asset/code-primitive
  approval, Gate 1 1:1 tight-body cell scale bar preview, headless Edge 2x-tile visual self-checking,
  and cross-family Step 6 scientific audit (Codex fig-audit fast gate + Gemini 4 Mode C final sign-off).
  Triggers: "SVG拼装", "矢量拼装", "机制图拼装", "M4拼装", "fig-svg-assemble",
  "IDE Agent拼装", "svg assemble".
  Not for statistical plots (use nature-figure) or bitmap-to-vector tracing of single cells
  (use fig-bio-vectorize).
---

# fig-svg-assemble — 机制图蓝图装配与多模态自检流水线

> 本技能负责把**上游科学蓝图 + 定型草图 + 标准化母版细胞/解剖 SVG**，严格经过 **Gate 0 全项审批** 与 **Gate 1 1:1 比例尺预审** 后，默认交 **Codex CLI（`codex_fig_dispatch.py handoff`，`gpt-6.2-sol` 2 轮止损 + BioFig Studio 交接；复杂骨架可 `--arch` 升 `gpt-6.3-astra`；保留 IDE Agent 备选）** 拼装成可直接进 Adobe Illustrator 2024 精修的矢量总图，再经 **Step 6 跨家族科学+视觉终审（默认 `codex_fig_dispatch.py audit` 前置快检，`--arch` 骨架或投稿定稿前由 Gemini 4 模式 C 跨家族终审）**。

---

## 一、 6 阶段跨模型协同架构（含两道强制停手审批门禁）

| 阶段 | 主责 | 交付物 / 工具 | 核心门禁与原则 |
|---|---|---|---|
| **1. 科学拆解与蓝图** | **Gemini 4**（模式 A） | 无字提示词 `.md` + `layout_manifest.json` | 提示词正文严禁数字与 `#` 色号；全部 Hex、真实胞体尺寸（`tight_body`）、密度与比例目标、实/虚线规则写入 `layout_manifest.json`（见 [references/manifest-schema.md](./references/manifest-schema.md)） |
| **2. 草图定型与坐标网** | **Nano Banana 2** + `make_draft_grid.py` | 定型草图 + `draft_grid.png` | 宏观构图满意后跑 `make_draft_grid.py` 叠 `50 pt` 坐标网 |
| **3. Gate 0 全项审批（硬停手）** | **协调者汇报 → 用户拍板** | 缺失元素表 + 代码直绘清单 | **严禁绕过用户擅自用代码造缺失解剖件或重复单态硬拼**：必须暂停拼装，列出全部缺失元素/多变体需求（走 Nano Banana 2 → `fig-bio-vectorize` 入库），**并把所有计划代码直绘的原始元素（血管管壁、箭头、虚线框、刹车闸门、简单分子符号、间质底块）一并报用户审批** |
| **4. Gate 1 比例尺预审（硬停手）** | `make_scale_bar.py` → **用户拍板** | `scale_bar_preview.png` | 按真实胞体紧致宽（`tight_body`）1:1 并排渲染全部拟用母版（参考基准：巨噬 `28–30 pt` vs 肿瘤 `25–27 pt` ≈ `1.1:1`，单核 `16–17 pt`，T/B `11–12 pt`），交用户 5 秒确认比例后方准开工 |
| **5. 拼装与 2 轮自检闭环** | **Codex CLI（默认 `gpt-6.2-sol`；`--arch` 升 `gpt-6.3-astra`）** + **BioFig Studio**（IDE Agent 备选） | `build_<fig>.py` + `<fig>.svg` + `.biofig/handoff_reply.json` | 经 `codex_fig_dispatch.py handoff` 施工（写半径锁在 `<fig_dir>`），跑 `render_and_lint.py` 最多自检 **2 轮**达 **85%–90%** 停手；人机精修走「BioFig Studio ↔ `biofig_handoff.py` ↔ `layout_overrides_rN.json` ↔ Route A 曲线血管」闭环（见 [tweaker-routeA-delivery.md](./references/tweaker-routeA-delivery.md)） |
| **6. 跨家族终审、AI 实测与离线交付** | **Codex `fig-audit`（前置快检）** + **Gemini 4（模式 C，终版/`--arch` 必走）** + `verify_illustrator_import.py` | 终审报告 + `.ai` 实测 + `final_export/` | 先跑 `codex_fig_dispatch.py audit`（`gpt-6.3-astra` 只读 5 图快检并强校验 `lint_report.json` 哈希防过期）；若该图用 `--arch` 构建骨架或进入最终投稿定稿前，改由 Gemini 4 模式 C 跨家族终审；通过后跑 Illustrator 2024 导入导出与 `final_export/` 打包 |

---

## 二、 7 条不可妥协的工程红线

1. **Gate 0 零擅自造件**：任何母版库缺失的解剖结构或形态变体（如胚胎、股骨、多形态肿瘤、动态穿壁单核）严禁由模型/代码擅自生成并直接拼装；包括血管管壁、箭头、虚线框、刹车闸门与分子符号在内的所有代码直绘项，开工前也必须一并列单获批。
2. **Gate 1 按真实胞体（`tight_body`）锁比例**：禁止按带白边的 `viewBox` 盲目填宽度；一律使用 `scale_by="tight_body"` 与 `make_scale_bar.py` 预审，并在 `layout_manifest.json` 配好 `ratio_checks` 与 `density_targets` 机检。
3. **顶刊紧凑组织切片密度 + 多变体循环**：肿瘤集落、B 细胞滤泡、T 细胞区严禁“稀疏摆样子”（如单圈 10 颗 B 细胞或稀疏方格）；必须调用 `place_dense_tumour_mass`（25–35 颗紧凑咬合）、`place_dense_follicle`（20–26 颗双层交错）与 `place_dense_zone`（16–22 颗），并在肿瘤细胞与穿壁单核等密集/多点位元件上轮换多套形态母版。
4. **严禁手抄细胞路径 XML & 禁止漂浮内皮**：所有母版细胞一律经 `place_master_cell()` 加载（自动加实例前缀与等宽描边锁 `CV=0.0%`）；扁平血管一律经 `draw_natrev_y_vessel()` 紧贴放置 `09_endothelial` / `09_hev_endothelial`。
5. **期刊箭头、四级字体与 Illustrator 安全子集**：默认使用 `add_arrow(..., head_style="notched")`（纤细 `1.0 pt` `#52606D` 柔灰微弧燕尾箭）与 `TYPOGRAPHY_PRESETS` 四级字号（`Helvetica Neue, Helvetica, Arial, sans-serif`，双栏印刷底线 `≥ 5.9 pt`）；输出零 `<!DOCTYPE`、`<clipPath`、`<style`、`<image`。
6. **止损停手边界（不做 `< 2 pt` 末段微调）**：Step 5 工人最多迭代 **2 轮**，一旦 `render_and_lint.py` 返回 `Status: PASS` 且目检达 85%–90% 完成度，立即停手进入 Step 6 跨家族终审与 Illustrator 收尾。
7. **Route A 腔内净空比、可操作血管与跨面板软开关**：血管腔内细胞尺寸须按扣除管壁与内皮厚后的真实净腔宽校准，严禁细胞重叠压壁；工作台血管必须维持可操作矢量并按轮次留档 `layout_overrides_rN.json`；跨面板衔接件（如 Demo Panel→B 汇总箭头）以配置布尔开关软隐藏，留待合图一键恢复（详见 [references/tweaker-routeA-delivery.md](./references/tweaker-routeA-delivery.md)）。

---

## 三、 10 个通用 CLI 脚本与模板（统一用 `python`）

| 脚本 | 用途 | 关键参数 |
|---|---|---|
| [scripts/svg_assembler_kit.py](./scripts/svg_assembler_kit.py) | 0 外部依赖矢量装配库 | `SvgCanvas`、`place_master_cell(scale_by="tight_body")`、`place_dense_*`、`draw_natrev_y_vessel`、`add_brake_gate`、`apply_overrides_core(cfg, ov)`、燕尾箭与四级字体 |
| [scripts/templates/build_fig_template.py](./scripts/templates/build_fig_template.py) | 新图通用拼装脚本模板（Panel B/C/D、Fig 2–4 直接复用） | 内置 `apply_overrides_core` 与 `--overrides --commit-spec`，产物可被 BioFig Studio 自动识别为可重渲染项目 |
| [scripts/make_draft_grid.py](./scripts/make_draft_grid.py) | 给草图叠加 `50 pt` 坐标网 | `--input <img_path> --output <grid_png> --width-pt 600 --height-pt 340` |
| [scripts/make_scale_bar.py](./scripts/make_scale_bar.py) | **Gate 1** 1:1 真实胞体比例尺预审条 | `--manifest <json> --output <scale_bar.png> --ref-stem 03_tumour_viable` |
| [scripts/render_and_lint.py](./scripts/render_and_lint.py) | 无头 Edge 3× 渲染 + 4 块 2× 切片 + 密度/比例/描边/字号体检 | `--svg <svg> --manifest <json> [--out-dir <dir>] [--starter-mode]` |
| [scripts/verify_illustrator_import.py](./scripts/verify_illustrator_import.py) | Illustrator 2024 无损导入、另存 `.ai` 与导出 PNG 验证 | `--svg <svg> --out-dir <dir> [--timeout 90] [--auto-quit if-launched]` |
| [scripts/build_workbench.py](./scripts/build_workbench.py) | 通用双模交互微调工作台打包器（支持任意画布/图层/34 种母版细胞抽屉/多选对齐/科研质检/深浅主题切换） | `--svg <svg> --config <cfg.json> --output <out.html> [--master-dir <dir>] [--fixed-file layout_overrides_working.json]` |
| [scripts/workbench_server.py](./scripts/workbench_server.py) | 本地 HTTP 备用直连服务（若走零端口桌面体验，优先使用 `<agent_hub>\apps\bio-fig-studio\biofig_studio.py` 原生 `pywebview` 总台小软件） | `--dir <work_dir> --svg <svg> --config <cfg.json> --fixed-file <file.json> [--rebuild-script <py>]` |
| [scripts/biofig_handoff.py](./scripts/biofig_handoff.py) | BioFig Studio 0-Token 人机交接 CLI（读摘要 / 写批注回执 / 无黑框打开指定图） | `read <fig_dir>` / `reply <fig_dir> --uid <uid> --status done\|rejected [--reason ...] [--changed id1,id2]` / `open <fig_dir>` |
| [scripts/codex_fig_dispatch.py](./scripts/codex_fig_dispatch.py) | **Orchestrator → Codex CLI 配图工人调度器**（经同目录 `scripts/codex_worker.py`） | `handoff <fig_dir> [--task ...] [--arch]`（默认 `gpt-6.2-sol`/`medium`/`workspace-write`，写权限锁死 `<fig_dir>`，2 轮止损；复杂骨架加 `--arch` 升 `gpt-6.3-astra` 并写 `.biofig/arch_marker.json`）<br>`audit <fig_dir> [--svg <svg>] [--effort high\|xhigh] [--allow-same-family]`（`gpt-6.3-astra`/`read-only` + `-i` 5 图快检，自动校验 `lint_report.json` 哈希防过期，遇 `--arch` 默认拦截改走 Gemini 4 模式 C 跨家族终审） |

---

## 四、 BioFig Studio 交接协议（人机微调闭环）

当用户在 BioFig Studio 中微调元素、插批注并按 `Ctrl+S` 后，工作台会在 `<图目录>/.biofig/` 自动写入 `handoff.json` 与 `HANDOFF.md`。当用户发出「读 `<面板/图名>` 交接」等指令时，Agent 按以下固定闭环执行：

1. **读交接单（0-Token 摘要）**：先运行 `biofig_handoff.py read <图目录>`（输出 `<= 30` 行，涵盖全部批注 `[uid]`、距上次重渲染的变动对象、JS 质检 err/warn 与最新预览图路径），**不要**直接通读十几 KB 的 `layout_overrides_working.json`。
2. **改脚本或配置并重渲染**：结合批注与变动（必要时 `--overrides layout_overrides_working.json --commit-spec`）修改对应 build 脚本或 `layout_config.json`，跑脚本重新生成 SVG 与配置。
3. **逐条写回执**：对每条处理过的批注调用 `biofig_handoff.py reply <图目录> --uid <uid> --status done|rejected --reason "..." --changed id1,id2`，写入 `.biofig/handoff_reply.json`。Studio 每 2 秒自动轮询文件时间：检测到 SVG/config 更新即弹提示条供用户一键热刷新；检测到回执更新即自动把对应批注图钉标绿（`done`）或标灰（`rejected`）并展示理由，由用户确认后删除。
4. **若需预览或交用户复核**：需要时可运行 `biofig_handoff.py open <图目录>` 直接唤起工作台（已打开时通过单实例互斥 + `runtime/inbox/` 零端口切图前置，不重复开窗）；用户亦可在 Studio 顶栏「导出 ▾ → 一键预览 PNG（免对话框）」将 3× PNG 写入 `.biofig/previews/` 并自动记入交接单。
5. **新图快速接入（Panel B/C/D、Fig 2–4）**：复制 `scripts/templates/build_fig_template.py` 到新图目录并调用 `apply_overrides_core(cfg, ov)`，即可直接支持通用 Overrides 子集（`cells`、`added_cells`、`deleted_cells`、`labels`、`custom_labels`、`annotations`）与 BioFig Studio 自动发现和重渲染。
