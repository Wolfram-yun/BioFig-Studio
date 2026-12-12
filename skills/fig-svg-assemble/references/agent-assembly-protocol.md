# IDE Agent（Code Assembly Agent）拼装与 2× 切片自检操作手册

## 一、 开工前两道硬门禁（未获用户确认严禁启动 M4 拼装）

1. **Gate 0 全项审批（缺失素材 + 代码直绘清单）**：
   - 检查 `layout_manifest.json` 需要的全部生物元件与变体，对照母版库找出缺失项；**严禁绕过用户用代码硬画胚胎/股骨/器官，也严禁单套轮廓硬凑多形态**。
   - **同时列出所有拟由代码直绘的原语清单**（含血管管壁、燕尾箭头、虚线问号框、刹车闸门、简单分子符号、间质/滤泡底色），一并报用户确认后才继续。
   - 缺失的复杂元素与多形态变体先走 `fig-design-workflow`（模式 B）→ `fig-gflow-prompt` → `fig-bio-vectorize` 入库后，再进入 Gate 1。
2. **Gate 1 真实胞体 1:1 比例尺预审**：
   - 运行 `python <skills_dir>\fig-svg-assemble\scripts\make_scale_bar.py --manifest <work_dir>\layout_manifest.json --output <work_dir>\scale_bar_preview.png`。
   - 将 `scale_bar_preview.png` 呈交用户确认各细胞相对大小合理后，再派 IDE Agent M4 动手。

---

## 二、 给 IDE Agent（Code Assembly Agent）的复用指令模板

```text
请先阅读 <work_dir>\AGENT_ASSEMBLY_BRIEF.md、<work_dir>\layout_manifest.json、svg_assembler_kit.py，并查看参考坐标图 <work_dir>\draft_grid.png 与已核准的比例尺图 <work_dir>\scale_bar_preview.png。
编写 <work_dir>\assemble_<fig>.py 生成 <fig>_m4.svg（使用 python 运行）：
1) 严禁调用已废弃的手绘解剖函数，全部细胞与解剖母版统一用 place_master_cell()（默认 scale_by="tight_body"）加载并轮换多变体；
2) 肿瘤团、B 滤泡、T 细胞区必须使用 place_dense_tumour_mass / place_dense_follicle / place_dense_zone 保证顶刊紧凑密度；
3) 箭头使用默认纤细微弧燕尾箭（head_style="notched", #52606D, 1.0pt），字体使用 TYPOGRAPHY_PRESETS 四级预设（Helvetica Neue, Helvetica, Arial, sans-serif）。
然后运行 render_and_lint.py 产出整图与 4 张 2x 局部切片，亲自查看 full + 4 张切片自检迭代 2–3 轮，直到 Status: PASS 且整体达到 85%–90% 完成度后立即停手汇报（不要做 <2pt 末段微调，也不要修改 <work_dir> 之外的任何文件）。
```

---

## 三、 停手与交接标准

- **2–3 轮上限**：M4 强制开启深度思考，严禁在第 3 轮后继续拉锯微调 1–2 pt 字距。
- **交回 Gemini 4 终审**：M4 停手后，切回 Antigravity（Gemini 4）执行 `fig-design-workflow` 模式 C，**必须亲自用 `read_file` 查看 `full.png` 与全部 4 张 `tile_*.png`**，核查逻辑、密度、比例、箭头与字体。
- **Illustrator 2024 导入验证**：终审通过后，运行：
  ```powershell
  & 'python' '<skills_dir>\fig-svg-assemble\scripts\verify_illustrator_import.py' --svg '<work_dir>\<fig>_m4.svg' --out-dir '<work_dir>\_ai_verify'
  ```
  确认输出 `.ai` 与 `ai_verify_report.json`（`status: "OK"`）并目检 `_ai_verify\<fig>_m4_ai_preview.png` 无误，即可进 Illustrator 5 分钟完成末段精调。
