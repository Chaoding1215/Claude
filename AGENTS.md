# Antigravity Workspace Instructions

This repository is configured for **Antigravity** cloud environments and bundles presentation/slide engineering skills under [`.agents/skills/`](.agents/skills/).

## Cloud Environment Setup

- **Auto-rebuild**: [`.agents/environment.json`](.agents/environment.json) invokes [`setup.sh`](setup.sh) on every new cloud session. Warm re-runs use SHA-256 + import preflight (`bash setup.sh --verify`) to verify readiness in ~1 second.
- **Installed toolchain**: LibreOffice Impress (`libreoffice`), Poppler (`pdftoppm`), Pandoc, FFmpeg, Python dependencies (`ppt-master` v6.11.0 incl. `skia-pathops`/`uharfbuzz`, `cairosvg`, `PyYAML`, `pdfplumber`, `python-pptx`, `Pillow`, `numpy`, Playwright + Chromium), and global Node `pptxgenjs` (with `NODE_PATH` persisted in `~/.bashrc`).

## Session Continuity & Overwrite Snapshot

- **New-session zero-noise handoff**: At the start of a new conversation, read [`CONTEXT_SNAPSHOT.md`](CONTEXT_SNAPSHOT.md) once to restore Google Drive folder IDs (`PPT_Pipeline_Workspace` and its 3 zones), active task state, and settled architectural decisions before asking questions.
- **Overwrite-only rule**: Never append history logs to the snapshot, and never place scripts or snapshot files inside any Google Drive zone (`01_原始输入区` / `02_中间加工区` / `03_成品优化区` — all three zones store content documents and presentation deliverables only). After completing a milestone or before ending a session, overwrite [`CONTEXT_SNAPSHOT.md`](CONTEXT_SNAPSHOT.md) in the workspace root via:
  `python3 snapshot.py update --task "..." --stage "..." --next "..." --sync-drive`

## Bundled Skills (`.agents/skills/`)

- **`ppt-master` (v6.11.0)** ([`.agents/skills/ppt-master/SKILL.md`](.agents/skills/ppt-master/SKILL.md)): Multi-format source-to-SVG-to-PPTX presentation pipeline (`generate-pptx`, `create-template`, `edit-native-pptx`).
  - **Custom workspaces**: Official [`huawei`](.agents/skills/ppt-master/templates/brands/huawei/templates/design_spec.md) brand (with corporate lockup & `[fact]` palette) and three structured layout systems: [`blm_strategy`](.agents/skills/ppt-master/templates/layouts/blm_strategy/templates/design_spec.md), [`omea_b2b_summit`](.agents/skills/ppt-master/templates/layouts/omea_b2b_summit/templates/design_spec.md), and [`financial_briefing_dense`](.agents/skills/ppt-master/templates/layouts/financial_briefing_dense/templates/design_spec.md).
  - **Opt-in pilot preview**: [`blueprint-preview`](.agents/skills/ppt-master/workflows/stages/blueprint-preview.md) (explicit user request at start of Generate Step 6).
  - **Evidence & density discipline (opt-in)**: When the `ppt-master` Strategist encounters thin source material or conflicting figures, consult [`docs/agents/ppt-master-evidence.md`](docs/agents/ppt-master-evidence.md) (opt-in; complements `mbb-consulting` Style and does not override `strategist.md`).
- **`cyber-ppt`** ([`.agents/skills/cyber-ppt/SKILL.md`](.agents/skills/cyber-ppt/SKILL.md)): MBB-style consulting presentation workflow using evidence tables, SCR storylines, ImageGen blueprints, PptxGenJS Stage 3 reconstruction, and strict visual/structural QA.
- **`distill-slide-style`** ([`.agents/skills/distill-slide-style/SKILL.md`](.agents/skills/distill-slide-style/SKILL.md)): Incremental corpus mining for PPTX/PDF decks to produce versioned style specifications.

## Antigravity Tool Mappings

When a skill references host-native capabilities, map them to Antigravity tools:

| Skill capability | Antigravity tool / script |
|---|---|
| Native image generation (blueprints, illustrations) | `generate_image` |
| Web search / web page reading | `google_search`, `browse` (or `web_to_md.py` fallback) |
| Parallel batch subagents (e.g. visual review, sample profiling) | `invoke_subagent` (`TypeName: "self"` or `"research"`) + `send_message` |
| PPTX-to-PNG rendering on Linux | `.agents/skills/cyber-ppt/scripts/export_ppt_render.sh` (`libreoffice` + `pdftoppm`) |
| Single-page PPTX merging on Linux | `.agents/skills/cyber-ppt/scripts/merge_verified_pages.py` (OOXML package merge) |
| Interactive local servers (`confirm_ui`, `svg_editor`) | Run with `run_command(..., IsDaemon: true)` and bookmark `http://localhost:<PORT>` if needed |
| Issue tracker | GitHub Issues (`Chaoding1215/Claude`) via `gh` CLI |
