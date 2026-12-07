# Antigravity Workspace Instructions

This repository is configured for **Antigravity** cloud environments and bundles presentation/slide engineering skills under [`.agents/skills/`](.agents/skills/).

## Cloud Environment Setup

- **Config**: [`.agents/environment.json`](.agents/environment.json) invokes [`.agents/setup.sh`](.agents/setup.sh) automatically when a new cloud session starts.
- **Installed toolchain**: LibreOffice Impress (`libreoffice`), Poppler (`pdftoppm`), Pandoc, FFmpeg, Python dependencies (`ppt-master`, `cairosvg`, `PyYAML`, `pdfplumber`, `python-pptx`, `Pillow`, `numpy`, Playwright + Chromium), and global Node `pptxgenjs` (with `NODE_PATH` persisted in `~/.bashrc`).

## Bundled Skills (`.agents/skills/`)

- **`ppt-master`** ([`.agents/skills/ppt-master/SKILL.md`](.agents/skills/ppt-master/SKILL.md)): Multi-format source-to-SVG-to-PPTX presentation pipeline.
  - **Evidence & density discipline (opt-in)**: When the `ppt-master` Strategist encounters thin source material or conflicting figures, consult [`docs/agents/ppt-master-evidence.md`](docs/agents/ppt-master-evidence.md) (opt-in; does not override `strategist.md`).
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
