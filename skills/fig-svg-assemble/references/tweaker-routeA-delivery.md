# 交互微调工作台、Route A 曲线血管与离线定稿交付实操手册

> 本文档为 `fig-svg-assemble` 阶段 5–6 的人机协同微调与定稿打包子手册，沉淀自 Figure 1 Demo Panel v2 实战验证。

---

## 一、 通用交互微调工作台与 BioFig Studio 原生零端口小软件（v2.1）双向闭环

1. **标准数据流（跨图通用，禁止再复制写死 3000 行单图脚本）**：
   - 生成/构建脚本：`build_<fig>_skeleton.py` / `build_vessel_routeA.py` 生成洁净 `.svg` + `layout_config.json` + `vessel_skeleton_spec.json`。
   - **三层形态统一引擎**（共享前端资产位于 `scripts/tweaker_assets/`，默认深色画室风 + 一键浅色切换）：
     - **BioFig Studio 原生桌面小软件（日常精修首选，彻底零端口免代理拦截）**：实体位于 `<agent_hub>\apps\bio-fig-studio\`（`pywebview` + Windows 自带 Edge WebView2 内核，`file:///` 直载 + 原生 `js_api` 进程通信，无黑框、无浏览器地址栏、不开 `127.0.0.1` 端口）；打开即见统一「项目卡片库」与「34 个细胞母版图鉴」，支持一键切换多面板、打开任意 `.svg`、新建标准 7 图层空白画布、`Ctrl+S` 原子覆写固定单文件、「保存并重渲染」热刷新，以及原生系统框导出洁净 SVG / 高倍 PNG / 离线单文件 HTML。
     - **纯离线单文件模式**（归档/发给导师或同门免装查看）：运行 `build_workbench.py --svg <svg> --config <cfg.json> --output <out.html>`（或在 BioFig Studio 中一键「导出离线 HTML」）打包零依赖单文件 HTML（含全套 `demo_cells_cc0` 细胞母版抽屉、深浅主题、多选对齐分布、智能吸附、图层显隐锁定、标尺测距、实时科研质检、3× PNG 导出与前后对比）。
     - **本地 HTTP 备用直连模式**：`scripts/workbench_server.py` 保留作命令行/跨浏览器备用（注意若本机开启系统代理或 TUN 拦截 `127.0.0.1`，应直接使用 BioFig Studio 原生零端口版）。
2. **工作台可操作矢量铁律**：
   - 切换为 Route A 曲线血管后，**严禁将血管降级为不可编辑的静态路径组**；工作台必须持续暴露主干/支路的三次贝塞尔控制柄、分支首尾管径 `w0/w1` 与可增删毛细血管树（`custom_cap`），并在无血管的图件上自动隐藏相关控件。
3. **固定工作文件 + 显式快照存档 + 跨面板软开关**：
   - 日常高频微调默认单文件覆盖 `layout_overrides_working.json`（辅以浏览器 `localStorage` 草稿防丢）；里程碑节点用「另存为」固化只读历史快照（如 `layout_overrides_r2.json`、`layout_overrides_final.json`），严禁覆写既有里程碑快照。
   - 跨面板或跨图衔接件（例如通往 Panel B 的底部大漏斗箭头 `show_bottom_funnel` + 对应标签 `deleted`）一律通过配置布尔开关软隐藏，待关联面板完成后一键恢复重编译，禁止删代码。

---

## 二、 Route A 曲线共形血管与腔内净空比准则

1. **首选路线**：涉及弯曲血管壁与多态内皮铺排时，优先采用程序化 **Frenet `(s, v)` 曲线共形模块化内皮拼装（Route A）**，而非 AI 位图重绘（Route B）。
2. **真实净腔宽校准公式（防细胞重叠压壁）**：
   - 不可直接按血管外径摆放腔内细胞，必须按扣除管壁描边与内皮细胞厚度后的**真实内腔净宽**校准：
     `净腔宽 = 2 × half_w − 2 × (wall_t + endothelial_thick)`
   - 循环细胞视觉直径须严格小于净腔宽并保留双侧呼吸间隙。
   - **Demo Panel v2 实证基准**（可作后续同比例图参考）：
     - 管径（含内皮渐变 `half_w×2`）：主干 `15.2 → 14.2 pt`、上支 HEV `13.6 → 11.8 pt`、下支肿瘤血管 `14.2 → 12.6 pt`（`wall_t = 1.75`、`flat_thick = 2.0`、`hev_thick = 3.9`）。
     - 腔内与跨壁细胞尺寸：循环单核 `12.4 pt`、RBC `9.8 pt`、早期贴壁单核 `15.0 pt`、穿壁单核 `16.5 pt`。
3. **平滑接缝、切口与呼吸密度**：
   - 分叉汇合口与毛细血管 `custom_cap` 连接处平滑匹配首尾管径 `w0/w1`，避免阶梯突变；
   - 穿壁单核位点沿 Frenet 切线精准切开 `~5.5 pt` 裂隙并按切线法向校正旋转角（如 `rotate_deg ≈ -87.2°`），使细胞顺缝穿向目标箭头；
   - 密集细胞群（如滤泡 B 细胞）数量服从构图呼吸感，用户嫌满时及时减密避免塞死视觉重心。

---

## 三、 单图定稿打包与离线单文件交付总览 HTML

1. **`final_export/` 统一输出清单**：
   - `<Fig>_final.ai`（Illustrator 2024 原生源文件）
   - `<Fig>_final.svg`（纯净无工作台残留矢量 SVG）
   - `<Fig>_final_3x.png`（Edge 3× 验收图）与 `<Fig>_final_ai_preview.png`（AI 导入重绘预览）
   - `<Fig>_layout_overrides_final.json`、`<Fig>_layout_config_final.json`、`<Fig>_vessel_spec_final.json`
   - `<Fig>_tweaker.html`（已同步至定稿状态的交互微调工作台）
   - `<Fig>_交付总览.html`（零外部 CDN 的单文件离线交付总览页）
2. **离线总览页设计关键点**：
   - 使用 **纯 JS CRC32 + Store 模式 ZIP 打包器** 直接复用页面已内联的 Base64/UTF-8 载荷生成完整 `.zip`，实现零体积膨胀的一键单文件与整包下载；
   - 提供平移/缩放、50 pt 坐标网开关、Edge vs Illustrator 卷帘对比、放大细节检查与 JSON 检索复制下载，并给出同目录相对链接直达 `<Fig>_tweaker.html`。

---

## 四、 门禁校验与已实证工程排坑清单

1. **Manifest 母版名逐字核对**：`layout_manifest.json` 填写 `master_cells` 时必须先核对 `demo_cells_cc0/` 实际文件词干（例如胚胎是 `11_embryo_silhouette` 而非 `12_embryo`，成熟 DC 是 `06_dc_mature`），避免 `render_and_lint.py` 误报缺失。
2. **叠加坐标网 CSS 特异性陷阱**：交付页 SVG 画布容器若写了 `.stage-inner svg { display: block; background: #FFFFFF; }`，优先级 `(0,1,1)` 会压过 `.grid-overlay { display: none; }` `(0,1,0)`，导致白底网格直接遮死主图！必须将主图规则限定为 **`#svgStageHost > svg`**，并显式设置 `.grid-overlay { background: transparent; }`。
3. **Python 生成 HTML 含 Windows 路径**：在 `.py` 脚本中拼装内联命令或正则是用原始三引号 **`r"""..."""`**，防止 `\v`、`\b` 等 Windows 路径字符被转义。
4. **交付 HTML 必跑双校验**：每次生成或修改 `tweaker.html` / `交付总览.html` / 图集页后，必须执行：
   - 抽取 `<script>` 运行 `<user_home>\.local\bin\node.exe --check <tmp.js>`（退出码 `0`）；
   - 用 `msedge --headless --user-data-dir=<tempfile.mkdtemp()> --no-first-run --no-default-browser-check --screenshot=...` 实渲截屏并 `read_file` 目检，确认无阻塞遮挡或破图后清理全部 `_tmp_*` 文件。

---

## 五、 归档与双库同步

- **全项目图集 & Obsidian 科研专库**：定稿后更新 `scripts/prompt_registry.json`（编号顺延不撞号），当前窗口 0-Token 直接运行 `sync_prompt_obsidian.py --scan` 同步 `output/prompt_gallery.html` 与 `<figures_obsidian_vault>`（严禁写个人档案库）。
- **文献配图库（若项目使用 `图集.html`）**：按工作区 `AGENTS.md` 契约将自包含文件拷入 `assets_final/<FigName>/` 并写入 `DATA4`（「定稿图」页签）。
