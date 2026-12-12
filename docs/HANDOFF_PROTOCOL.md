# BioFig Studio Human-in-the-Loop Agent Handoff Protocol (`.biofig/`)

BioFig Studio bridges **code-driven vector assembly** (AI agents writing reproducible Python SVG builders) and **human visual precision** (biologists dragging cells, adjusting arrows, and pinning review comments on a live canvas) through a zero-port, file-based handoff contract.

## Directory Contract

Inside any figure directory (e.g., `examples/demo_tme_chemotaxis/`):

```text
<figure_dir>/
├── <fig_id>.svg                        # 7-layer Illustrator-safe vector output
├── <fig_id>_layout_config.json         # Declarative scene specification
├── build_<fig_id>.py                   # Optional reproducible builder (--overrides --commit-spec)
├── layout_overrides_working.json       # Atomic working overrides saved on Ctrl+S
└── .biofig/
    ├── handoff.json                    # Compact machine-readable summary for AI agents
    ├── HANDOFF.md                      # <= 30-line human/agent quick summary
    ├── handoff_reply.json              # Agent per-pin resolution receipts (done / rejected)
    └── previews/                       # Optional 3x preview PNGs
```

## 4-Step Collaboration Loop

1. **Human Edits & Drops Pins**: Open the figure in BioFig Studio, nudge cells/labels/arrows, press `N` to drop annotation pins (`pin_...`), and hit `Ctrl+Shift+H` (Save & Handoff).
2. **Agent Reads 0-Token Summary**: Instead of reading large raw JSON files, the AI agent runs:
   ```bash
   python skills/fig-svg-assemble/scripts/biofig_handoff.py read <figure_dir>
   ```
3. **Agent Rebuilds Clean Vector Code**: The agent updates the builder script or runs:
   ```bash
   python build_demo_figure.py --overrides layout_overrides_working.json --commit-spec
   ```
4. **Agent Writes Receipts & Studio Hot-Reloads**:
   ```bash
   python skills/fig-svg-assemble/scripts/biofig_handoff.py reply <figure_dir>      --uid pin_demo_01 --status done      --reason "Calibrated dashed arrow stroke to 0.95 pt"      --changed arr_plasticity
   ```
   BioFig Studio polls file modification times every 2 seconds: it pops a one-click **Hot Reload** banner for the updated SVG and automatically turns resolved pins **green** (`done`) or **slate** (`rejected`) with the agent's explanation.
