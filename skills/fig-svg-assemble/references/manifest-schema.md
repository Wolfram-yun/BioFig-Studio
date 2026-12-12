# `layout_manifest.json` 规范与双文件隔离规则

## 一、 双文件物理隔离（严禁混写）

- **给 Nano Banana 2 的提示词 `.md`**：保持 100% **零阿拉伯数字、零 `#` 色号、零百分比**（遵守 `fig-design-workflow` 红线）。
- **给 M4 与体检脚本的 `layout_manifest.json`**：把精确 `CB_Pastel2_Set2` Hex 色板、真实胞体尺寸（`tight_body`）、密度下限 `density_targets`、比例边界 `ratio_checks`、每条箭头的起止对象与证据线型（`solid` / `dashed` / `brake_gate`）、终稿英式英文标注、斜体基因清单与引用号 `[N]` 全部集中存放在这份 JSON 里。

---

## 二、 标准字段结构

```json
{
  "schema_version": "1.1",
  "figure_id": "FigX_ShortName",
  "title": "a Short assertion title",
  "journal": "Nature Immunology",
  "spelling": "British English",
  "canvas": {
    "width_pt": 600,
    "height_pt": 340,
    "bg": "#FFFFFF",
    "double_col_scale": 0.85,
    "min_font_pt": 5.9,
    "target_cell_stroke_pt": 0.95
  },
  "master_svg_dir": "<abs_path_to_master_svgs>",
  "tokens_path": "<abs_path_to_cb_pastel2_set2_tokens.json>",
  "palette": { "...": "#HEX" },
  "cell_footprints_pt": {
    "01_mac_trm": 29.0,
    "01_mac_mdm": 29.0,
    "03_tumour_viable": 26.0,
    "04_t_cell_rose": 11.5,
    "05_b_cell": 11.5
  },
  "density_targets": {
    "03_tumour_viable": 25,
    "05_b_cell": 20,
    "04_t_cell_rose": 16
  },
  "ratio_checks": {
    "mac_vs_tumour": { "num": "01_mac", "den": "03_tumour_viable", "min": 1.0, "max": 1.25 }
  },
  "zones": [
    { "id": "zone_1", "bbox_pt": [12, 30, 260, 140], "description": "..." }
  ],
  "arrows": [
    { "id": "arr_1", "from": "A", "to": "B", "style": "solid", "meaning": "..." }
  ],
  "required_labels": [ "..." ],
  "required_master_cells": [ "01_mac_trm", "01_mac_mdm" ],
  "lint_tiles": [
    { "name": "tile_1_TL.png", "box": [0.00, 0.00, 0.55, 0.55] },
    { "name": "tile_2_BL.png", "box": [0.00, 0.45, 0.62, 1.00] },
    { "name": "tile_3_TR.png", "box": [0.45, 0.00, 1.00, 0.58] },
    { "name": "tile_4_BR.png", "box": [0.45, 0.45, 1.00, 1.00] }
  ],
  "scientific_guardrails": [ "..." ]
}
```

### 字段说明
- `cell_footprints_pt`：全部指**扣除四周空白后的真实胞体宽（`tight_body` `pt`）**。同大类细胞（如 `01_mac_trm` 与 `01_mac_mdm`）必须锁定相同数值；建议巨噬 `28–30 pt`、肿瘤 `25–27 pt`（比值约 `1.08–1.15`）、单核 `16–17 pt`、T/B 淋巴细胞 `11–12 pt`。
- `density_targets`：支持按前缀匹配多变体（例如 `"03_tumour_viable": 25` 会自动汇总 `03_tumour_viable_a..d` 的总实例数），不足直接报错 `FAIL`。
- `ratio_checks`：自动读取拼装后 `<g data-body-w="...">` 实测均值比，超出 `[min, max]` 报错 `FAIL`。
- `spelling`：包含 `"British"` 时，`render_and_lint.py` 自动启用英式拼写检查（拦截 `tumor`, `polarization`, `signaling`, `reprogram`, `antitumor`, `protumor`）。
