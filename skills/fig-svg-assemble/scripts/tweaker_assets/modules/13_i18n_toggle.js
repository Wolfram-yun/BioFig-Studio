// =========================================================================
// 17. Built-in EN / ZH Internationalization Toggle (Zero-Regression Overlay)
// =========================================================================
(() => {
  const ZH_TO_EN = {
    // Mode badges & topbar status
    "离线": "Offline",
    "原生": "Native",
    "未绑定": "Unbound",
    "已同步": "Synced",
    "未同步": "Unsynced",
    "草稿就绪": "Draft ready",
    "未选中": "None selected",
    "对比模式": "Compare mode",
    "Alt 透视全部手柄": "Alt: reveal all handles",
    "保存": "Save",
    "重渲染": "Rebuild",
    "刷新": "Refresh",
    "复制": "Copy",
    "主题": "Theme",
    "库": "Lib",
    "关闭": "Close",
    "取消": "Cancel",
    "知道了": "Got it",

    // Dropdowns & topbar tooltips
    "返回 BioFig Studio 项目总台": "Back to BioFig Studio Hub",
    "切换机制图或打开本地 SVG": "Switch figure or open local SVG",
    "展开/收起左侧细胞母版库与图元": "Toggle Left Cell Library & Primitives",
    "当前固定保存目标": "Active save target file",
    "查看与 Agent 的交接状态、回执与修订版本": "Agent handoff status, replies & revision",
    "Agent 协同状态": "Agent Sync Status",
    "最近交接": "Last handoff",
    "尚未交接": "Not yet",
    "待办批注": "Open pins",
    "Agent 回执": "Agent replies",
    "暂无": "None",
    "保存并交接给 Agent": "Save & Handoff to Agent",
    "复制 Agent 读取指令": "Copy Agent Read Command",
    "立即刷新 Agent 回执": "Refresh Agent Replies",
    "+ 打开任意本地 SVG...": "+ Open Local SVG...",
    "查看细胞母版图鉴": "Open Cell Master Gallery",
    "选择 / 框选 · V": "Select / Marquee · V",
    "平移画布 · H / 按住 Space": "Pan Canvas · H / Hold Space",
    "标尺测距 · M": "Measure Distance · M",
    "点击画布插批注图钉 · N": "Drop Annotation Pin · N",
    "撤销 · Ctrl+Z": "Undo · Ctrl+Z",
    "重做 · Ctrl+Y": "Redo · Ctrl+Y",
    "缩放适配窗口 · 0 / F": "Fit to Viewport · 0 / F",
    "当前缩放比例（点击适配窗口）": "Zoom level (click to fit)",
    "前后对比：当前 / 原版 / 残影 · \\": "Compare: Current / Baseline / Ghost · \\",
    "显示/隐藏 50pt 坐标网格 · G": "Toggle 50pt Grid · G",
    "常驻显示全部箭头与血管手柄（按住 Alt 临时透视）": "Show all handles (hold Alt to peek)",
    "覆盖保存到当前工作文件（不打扰 Agent）· Ctrl+S": "Save overrides to working file · Ctrl+S",
    "保存并写入 Agent 交接单（复制读取指令）· Ctrl+Shift+H": "Save & write Agent handoff · Ctrl+Shift+H",
    "覆盖保存 + 运行重渲染脚本热刷新画布并更新交接单": "Save + run rebuild script & hot-reload",
    "导入 JSON 或切换历史快照 / 重渲染回滚": "Import JSON or switch snapshots",
    "导入本地 JSON 文件...": "Import Overrides JSON...",
    "离线模式下请点击上方导入": "Use Import above in offline mode",
    "另存为 / 导出 SVG·PNG·HTML / 主题 / 快捷键 / 重置": "Save As / Export SVG·PNG·HTML / Theme / Help / Reset",
    "另存为新版本快照...": "Save As Snapshot...",
    "导出洁净矢量 SVG": "Export Clean Vector SVG",
    "一键 3x 预览 PNG（免弹窗）": "Quick 3x Preview PNG",
    "另存高倍 PNG 预览...": "Export High-DPI PNG...",
    "导出纯离线单文件 HTML": "Export Standalone Offline HTML",
    "复制 Overrides JSON": "Copy Overrides JSON",
    "普通下载 JSON": "Download Overrides JSON",
    "切换为浅色主题": "Switch to Light Theme",
    "切换为深色主题": "Switch to Dark Theme",
    "快捷键与操作指南": "Shortcuts & Guide",
    "重置为基准初始态": "Reset to Baseline",
    "展开/收起右侧属性、图层与质检栏": "Toggle Right Inspector, Layers & QA",

    // Banners
    "检测到本地暂存的未保存草稿。": "Unsaved local draft detected.",
    "恢复草稿": "Restore Draft",
    "忽略并清除": "Dismiss",
    "检测到 Agent 已更新当前机制图文件。": "External update detected from Agent.",
    "查看差异": "Inspect Diff",
    "先另存再刷新": "Save As & Reload",
    "一键热刷新": "Hot Reload",
    "稍后": "Later",

    // Left drawer
    "细胞母版": "Cell Library",
    "图元与视图": "Primitives & View",
    "搜索细胞名或文件名 (mac / t_cell)...": "Search cells by name or stem (mac / t_cell)...",
    "放置图层": "Target layer",
    "拖入画布或点击放置；悬停可收藏常用细胞。": "Drag onto canvas or click to place; hover to star favorites.",
    "新增矢量图元": "Add Vector Primitives",
    "+ 新增机制箭头（弧/直）": "+ Add Mechanism Arrow",
    "+ 新增文字标签": "+ Add Text Label",
    "+ 新增底层分支血管": "+ Add Base Capillary",
    "+ 新增肿瘤侵入血管": "+ Add Invading Capillary",
    "画布辅助叠加": "Canvas Overlays",
    "网格 50pt (G)": "50pt Grid (G)",
    "智能吸附 (S)": "Smart Snap (S)",
    "血管手柄": "Vessel Handles",
    "箭头手柄": "Arrow Handles",
    "质检高亮": "QA Overlay",
    "网格吸附步长": "Grid snap step",
    "仅对象智能参考线": "Smart guides only",
    "1 pt 网格吸附": "1 pt grid snap",
    "5 pt 网格吸附": "5 pt grid snap",
    "特殊群组快捷操作": "Special Group Actions",
    "选中整个肿瘤巢（整体移/缩）": "Select Entire Tumour Nest",
    "显示底部跨面板漏斗": "Show cross-panel bridge",
    "手柄色标速览": "Handle Color Legend",

    // Right sidebar tabs & inspector
    "属性": "Inspector",
    "图层": "Layers",
    "批注/质检": "Pins / QA",
    "未选择对象": "No Selection",
    "点击画布元素编辑属性，或使用下方快捷入口：": "Click any canvas object to edit, or use quick actions:",
    "插入细胞": "Insert Cell",
    "新增箭头": "Add Arrow",
    "新增文字": "Add Label",
    "科研质检": "Run QA",
    "保存本地": "Save local",
    "插批注图钉": "Drop pin",
    "切换网格": "Toggle grid",
    "临时透视手柄": "Peek handles",
    "对齐（Align）": "Align",
    "左对齐": "Left",
    "水平居中": "Center H",
    "右对齐": "Right",
    "顶对齐": "Top",
    "垂直居中": "Center V",
    "底对齐": "Bottom",
    "等距分布（≥3个）": "Distribute (>=3)",
    "水平等距分布": "Distribute H",
    "垂直等距分布": "Distribute V",
    "批量水平翻转": "Flip H (Bulk)",
    "批量克隆": "Duplicate (Bulk)",
    "批量移层": "Move layer",
    "批量删除选中 (Del)": "Delete Selected (Del)",
    "当前选中对象": "Selected Object",
    "类型": "Kind",
    "比例缩放": "Scale",
    "旋转 (Δ°)": "Rotate (deg)",
    "水平翻转 (X)": "Flip H (X)",
    "克隆 (Ctrl+D)": "Duplicate (Ctrl+D)",
    "选整个肿瘤巢": "Select Nest",
    "归位此细胞": "Reset Cell",
    "切回单颗编辑": "Edit Single",
    "归位全部肿瘤": "Reset Nest",
    "删除此对象 (Del)": "Delete Object (Del)",
    "文字内容（画布双击快速编辑）": "Text Content (double-click on canvas)",
    "输入文字，回车换行": "Type label text (Enter for newline)",
    "字号 (pt)": "Font size (pt)",
    "对齐": "Anchor",
    "左对齐 (start)": "Left (start)",
    "居中 (middle)": "Center (middle)",
    "右对齐 (end)": "Right (end)",
    "样式": "Style",
    "加粗": "Bold",
    "斜体": "Italic",
    "颜色": "Color",
    "删除此文字": "Delete Label",
    "起端粗细 w0": "Start width w0",
    "末端粗细 w1": "End width w1",
    "置于肿瘤之上（侵入）": "Above tumour (invading)",
    "删除此分支血管": "Delete Capillary",
    "主干半宽 (pt)": "Trunk half-width (pt)",
    "上支 HEV 半宽": "Upper branch half-width",
    "下支肿瘤血管半宽": "Lower branch half-width",
    "HEV 内皮厚度": "Endothelium thickness",
    "形态": "Shape",
    "直线 ↔ 弧线": "Straight / Curve",
    "虚线（待证/推测）": "Dashed (proposed)",
    "证据级别": "Evidence tier",
    "未标注": "Unset",
    "已证实（实线）": "Established (solid)",
    "推测/待证（虚线）": "Proposed (dashed)",
    "相关性（虚线）": "Correlative (dashed)",
    "线宽 (pt)": "Stroke (pt)",
    "箭头大小": "Head size",
    "删除此箭头": "Delete Arrow",
    "图层叠放顺序（[ / ]）": "Z-Order ([ / ])",
    "置顶": "Top",
    "上移": "Up",
    "下移": "Down",
    "置底": "Bottom",
    "所属图层": "Layer",
    "给此对象插批注图钉": "Pin Annotation to Object",
    "区域底色透明度": "Zone Wash Opacity",

    // Layers & QA & Annotations
    "按对象 ID 筛选图层内元素...": "Filter layer objects by ID...",
    "控制图层显隐与锁定，点击子项可直接选中定位。": "Toggle layer visibility/lock; click an item to select.",
    "实时科研质检": "Live Scientific QA",
    "立即体检": "Run Check",
    "投稿预设": "Journal preset",
    "宽幅机制图 (600×320)": "Wide Mechanism (600x320)",
    "Nature 双栏 (510 pt)": "Nature Double-Col (510 pt)",
    "Nature 单栏 (250 pt)": "Nature Single-Col (250 pt)",
    "严格投稿自查": "Strict Submission Audit",
    "全部": "All",
    "常用": "Starred",
    "高危": "Errors",
    "警告": "Warnings",
    "当前对象": "Selected",
    "高危错误": "Errors",
    "警告提醒": "Warnings",
    "通过项": "Passed",
    "点击「立即体检」扫描字号底线、文字遮挡、血管净腔宽与越界对象。": "Click 'Run Check' to audit font-size floors, label collisions, vessel clearance, and canvas bounds.",
    "修改批注清单": "Review Pin Annotations",
    "复制摘要": "Copy Summary",
    "切到顶部「批注」图标（N）后点击画布任意位置即可插钉留言。": "Switch to Pin tool (N) and click anywhere on the canvas to leave a note for your AI agent.",
    "当前批注": "Active Pin",
    "关联对象": "Target ID",
    "元素 ID": "Element ID",
    "写明修改要求...": "Describe the requested edit...",
    "已完成": "Done",
    "已驳回": "Rejected",
    "确认回执并删除此批注": "Acknowledge & Resolve Pin",
    "删除此批注": "Delete Pin",

    // Modals
    "另存为新版本快照 JSON": "Save As Snapshot JSON",
    "当前常规保存（Ctrl+S）会直接覆盖固定文件；只有执行「另存为」时才会在同目录新建快照文件。": "Ctrl+S overwrites the active working file; Save As creates a versioned snapshot in the same folder.",
    "新文件名": "Filename",
    "设为新的固定保存目标": "Set as active save target",
    "确认另存为": "Save Snapshot",
    "导出高倍 PNG 预览图": "Export High-DPI PNG",
    "分辨率倍率": "Resolution scale",
    "2x（组会/预览轻量）": "2x (Slides / Preview)",
    "3x（标准投稿验收清晰度）": "3x (Publication Review)",
    "4x（超高清大图）": "4x (Ultra High-DPI)",
    "背景填充": "Background",
    "纯白背景 (#FFFFFF)": "White (#FFFFFF)",
    "透明背景（适合贴 PPT）": "Transparent",
    "输出尺寸将按当前画布比例计算，自动去除网格、手柄与批注图钉。": "Exported cleanly without grids, handles, or annotation pins.",
    "生成并下载 PNG": "Render & Download PNG",
    "框选 / Shift+点": "Drag / Shift+Click",
    "多选多个细胞/文字，批量移动、对齐、等距分布、删改": "Multi-select objects to move, align, distribute, or delete",
    "滚轮 / Space+拖": "Wheel / Space+Drag",
    "以光标为中心缩放 / 抓手平移画布（中键也可平移）": "Zoom at cursor / Pan canvas (middle mouse also pans)",
    "一键缩放适配当前窗口": "Fit canvas to viewport",
    "切换选择 / 平移 / 标尺测距 / 批注图钉工具": "Switch Select / Pan / Ruler / Annotation Pin tools",
    "Alt (按住)": "Hold Alt",
    "临时透视画布全部箭头与血管控制手柄": "Temporarily reveal all arrow & vessel control handles",
    "\\ (反斜杠)": "\\ (Backslash)",
    "循环切换「当前态 / 原版基准 / 半透明残影对比」": "Cycle Current / Baseline / Ghost overlay compare",
    "方向键 / Shift+": "Arrows / Shift+",
    "0.5 pt / 5 pt 精准微移（支持多选）": "Nudge 0.5 pt / 5 pt (multi-select supported)",
    "保存本地固定文件 / 另存为新版本快照": "Save working file / Save As snapshot",
    "保存并交接给 Agent（写出 handoff 并复制读取指令）": "Save & write .biofig/handoff.json for AI agent",
    "撤销 / 重做": "Undo / Redo",
    "复制 / 粘贴 / 原位克隆": "Copy / Paste / Duplicate in place",
    "图层内下移 / 上移（加 Shift 置底 / 置顶）": "Send backward / Bring forward (+Shift for back/front)",
    "水平翻转 / 旋转 ±15°": "Flip horizontal / Rotate +/-15 deg",
    "开关 50 pt 坐标网 / 开关智能对齐参考线": "Toggle 50 pt grid / Toggle smart snap guides",

    // Layer labels & Cell categories & Cell names
    "01 背景间质层": "01 Background Stroma",
    "02 血管与底层分支层": "02 Vessels & Capillaries",
    "03 解剖图标层": "03 Anatomy Icons",
    "04 组织微环境与肿瘤巢层": "04 Tissue Zones & Tumour Nest",
    "05 前景细胞层": "05 Foreground Cells",
    "06 箭头与刺激图标层": "06 Mechanism Arrows",
    "07 最顶文字标签层": "07 Typography Labels",
    "巨噬细胞": "Macrophages",
    "单核细胞": "Monocytes",
    "肿瘤细胞": "Tumour Cells",
    "免疫细胞": "Lymphocytes & DCs",
    "基质血管": "Stroma & Vessels",
    "解剖与毛细": "Anatomy",
    "其他母版": "Other Masters",
    "组织驻留巨噬 (TRM)": "TRM Macrophage",
    "单核来源巨噬 (MDM)": "MDM Macrophage",
    "M1 促炎巨噬": "M1 Macrophage",
    "M2 促瘤巨噬": "M2 Macrophage",
    "中性稳态巨噬": "Macrophage",
    "胞葬巨噬细胞": "Efferocytic Mac",
    "循环单核细胞": "Monocyte",
    "活肿瘤细胞": "Viable Tumour",
    "凋亡肿瘤细胞": "Apoptotic Tumour",
    "T 细胞 (玫瑰粉)": "Cytotoxic T Cell",
    "T 细胞 (石板灰)": "T Cell (Slate)",
    "B 细胞": "B Lymphocyte",
    "浆细胞": "Plasma Cell",
    "成熟树突细胞 (DC)": "Dendritic Cell",
    "滤泡树突细胞 (FDC)": "FDC",
    "髓系抑制细胞 (MDSC)": "MDSC",
    "成纤维细胞 (CAF)": "Fibroblast (CAF)",
    "扁平内皮细胞": "Endothelial Cell",
    "HEV 高内皮细胞": "HEV Endothelial",
    "周细胞 (Pericyte)": "Pericyte",
    "红细胞 (RBC)": "Red Blood Cell",
  };

  const REGEX_TO_EN = [
    [/^批注\s*\((\d+)\)$/, "Pins ($1)"],
    [/^已选中\s+(\d+)\s+个对象$/, "$1 objects selected"],
    [/^(\d+)\s*条$/, "$1"],
    [/^共\s*(\d+)\s*项$/, "$1 items"],
    [/^已添加\s+(.+)$/, "Added $1"],
    [/^已保存\s+(.+)$/, "Saved $1"],
    [/^已导出\s+(.+)$/, "Exported $1"],
    [/^已复制(.+)$/, "Copied$1"],
    [/^当前共\s*(\d+)\s*个母版$/, "$1 master cells"],
  ];

  const ORIG_TEXT = new WeakMap();
  const ORIG_ATTRS = new WeakMap();
  const TRANSLATABLE_ATTRS = ["placeholder", "data-tip", "aria-label", "title"];
  let currentLang = "zh";
  let observer = null;
  let rafScheduled = false;

  function translateString(raw) {
    if (!raw || typeof raw !== "string") return raw;
    const trimmed = raw.trim();
    if (!trimmed) return raw;
    if (Object.prototype.hasOwnProperty.call(ZH_TO_EN, trimmed)) {
      return raw.replace(trimmed, ZH_TO_EN[trimmed]);
    }
    for (const [rx, rep] of REGEX_TO_EN) {
      if (rx.test(trimmed)) {
        return raw.replace(trimmed, trimmed.replace(rx, rep));
      }
    }
    return raw;
  }

  function isSkippedNode(node) {
    let el = node.nodeType === 1 ? node : node.parentElement;
    while (el) {
      const id = el.id || "";
      const tag = el.tagName ? el.tagName.toUpperCase() : "";
      if (
        id === "svgHost" ||
        id === "compareBaselineHost" ||
        id === "sceneSvg" ||
        id === "btnLangToggle" ||
        tag === "SVG" ||
        tag === "SCRIPT" ||
        tag === "STYLE"
      ) {
        return true;
      }
      el = el.parentElement;
    }
    return false;
  }

  function applyLangToSubtree(root, lang) {
    if (!root) return;
    // Translate text nodes
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    let node;
    while ((node = walker.nextNode())) {
      if (isSkippedNode(node)) continue;
      const cur = node.nodeValue || "";
      if (!cur.trim()) continue;
      if (lang === "en") {
        const orig = ORIG_TEXT.has(node) ? ORIG_TEXT.get(node) : cur;
        const en = translateString(orig);
        if (en !== orig) {
          if (!ORIG_TEXT.has(node)) ORIG_TEXT.set(node, orig);
          if (cur !== en) node.nodeValue = en;
        }
      } else if (ORIG_TEXT.has(node)) {
        const orig = ORIG_TEXT.get(node);
        if (cur !== orig) node.nodeValue = orig;
      }
    }
    // Translate attributes
    const els = root.querySelectorAll ? root.querySelectorAll("*") : [];
    for (const el of els) {
      if (isSkippedNode(el)) continue;
      let saved = ORIG_ATTRS.get(el);
      for (const attr of TRANSLATABLE_ATTRS) {
        if (!el.hasAttribute(attr)) continue;
        const val = el.getAttribute(attr) || "";
        if (!val.trim()) continue;
        if (lang === "en") {
          const orig = saved && Object.prototype.hasOwnProperty.call(saved, attr) ? saved[attr] : val;
          const en = translateString(orig);
          if (en !== orig) {
            if (!saved) { saved = {}; ORIG_ATTRS.set(el, saved); }
            if (!Object.prototype.hasOwnProperty.call(saved, attr)) saved[attr] = orig;
            if (val !== en) el.setAttribute(attr, en);
          }
        } else if (saved && Object.prototype.hasOwnProperty.call(saved, attr)) {
          if (val !== saved[attr]) el.setAttribute(attr, saved[attr]);
        }
      }
    }
  }

  function updateLangButton() {
    const btn = document.getElementById("btnLangToggle");
    if (!btn) return;
    btn.textContent = currentLang === "en" ? "中文" : "EN";
    btn.setAttribute(
      "data-tip",
      currentLang === "en" ? "Switch UI to Chinese (切换中文界面)" : "Switch UI to English (切换英文界面)"
    );
  }

  function setLanguage(lang, persist = false) {
    currentLang = lang === "en" ? "en" : "zh";
    document.documentElement.setAttribute("lang", currentLang === "en" ? "en" : "zh-CN");
    applyLangToSubtree(document.body, currentLang);
    updateLangButton();
    if (persist) {
      try { localStorage.setItem("biofig_lang", currentLang); } catch {}
      if (IS_NATIVE && window.pywebview?.api?.set_lang) {
        try { window.pywebview.api.set_lang(currentLang); } catch {}
      }
    }
  }

  function ensureLangButton() {
    if (document.getElementById("btnLangToggle")) return;
    const toggleRight = document.getElementById("btnToggleRight");
    if (!toggleRight || !toggleRight.parentElement) return;
    const btn = document.createElement("button");
    btn.id = "btnLangToggle";
    btn.type = "button";
    btn.className = "btn sm tip-right";
    btn.style.minWidth = "38px";
    btn.style.fontWeight = "600";
    btn.style.padding = "0 8px";
    btn.addEventListener("click", () => {
      setLanguage(currentLang === "en" ? "zh" : "en", true);
    });
    toggleRight.parentElement.insertBefore(btn, toggleRight);
  }

  function bootI18n() {
    ensureLangButton();
    let initLang = (BOOT.defaultLang === "en" || BOOT.defaultLang === "zh") ? BOOT.defaultLang : "zh";
    try {
      const saved = localStorage.getItem("biofig_lang");
      if (saved === "en" || saved === "zh") initLang = saved;
    } catch {}
    currentLang = initLang;
    updateLangButton();
    if (currentLang === "en") {
      applyLangToSubtree(document.body, "en");
      document.documentElement.setAttribute("lang", "en");
    }
    if (!observer) {
      observer = new MutationObserver(() => {
        if (currentLang !== "en" || rafScheduled) return;
        rafScheduled = true;
        requestAnimationFrame(() => {
          rafScheduled = false;
          if (currentLang === "en") applyLangToSubtree(document.body, "en");
        });
      });
      observer.observe(document.body, { childList: true, subtree: true, characterData: true });
    }
  }

  window.biofigSetLanguage = setLanguage;
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => setTimeout(bootI18n, 0));
  } else {
    setTimeout(bootI18n, 0);
  }
})();
