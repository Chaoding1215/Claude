---
layout_id: omea_b2b_summit
kind: layout
category: scenario
summary: Dense B2B account-strategy summit layout system — 6 dark-ground structured 16:9 prototypes with top-right industry-segment nav chips, KPI/map panels, agenda pills, and arrow roadmaps.
keywords: [omea, b2b, consulting-dense, country-case, summit, dark]
canvas_format: ppt169
canvas_width: 1280
canvas_height: 720
canvas_viewbox: "0 0 1280 720"
source_canvas_width: 1280
source_canvas_height: 720
source_viewbox: "0 0 1280 720"
replication_mode: fidelity
native_structure_mode: structured
page_count: 6
page_types:
  - chapter_speaker
  - content_case_shell
  - content_agenda_pills
  - content_divider
  - content_process_framework
  - ending
placeholders:
  01_chapter_speaker: ["{{CHAPTER_TITLE}}", "{{SPEAKER_NAME}}", "{{SPEAKER_ROLE}}"]
  02_content_case_shell: ["{{PAGE_TITLE}}", "{{CONTENT_AREA}}", "{{KEY_MESSAGE}}"]
  03_content_agenda_pills: ["{{TOC_ITEM_1_TITLE}}", "{{TOC_ITEM_2_TITLE}}", "{{TOC_ITEM_3_TITLE}}"]
  04_content_divider: ["{{DIVIDER_TITLE}}"]
  05_content_process_framework: ["{{PAGE_TITLE}}", "{{PHASE_N_LABEL}}", "{{PHASE_N_DESC}}"]
  06_ending: ["{{CLOSING_MESSAGE}}", "{{QUADRANT_N_LABEL}}"]
---

# OMEA B2B Summit — Design Specification

## IV. Signature Design Elements

Structure-only layout system distilled from a 26-slide cross-regional B2B account-strategy summit deck. Prototype dark surfaces and accent fills are preview paint exposing hierarchy and chrome geometry; final palette, typography, logo, voice, and icon style remain downstream Brand/Style decisions.

| Element | Template-specific behavior |
|---|---|
| Top-right industry-segment nav strip | `02_content_case_shell` carries a fixed row of six small horizontal chips top-right (`y=10, h=23`) marking vertical focus, with one active chip highlighted to orient the reader to the current case vertical. |
| Full-width top-left title slot | Content pages open with a bold top-left title slot (`x=36..1244, y=24..88`) above drawn data panels, keeping vertical scanning anchored consistently across case pages. |
| Distinct agenda pills vs. arrow roadmap | Keep the 3-row vertical numbered pill agenda (`03_content_agenda_pills`) separate from the horizontal 6-stop chevron roadmap (`05_content_process_framework`); they serve different structural roles and must not collapse into one variant. |
| Load-bearing case-panel geometry | `02_content_case_shell` supplies bordered stat blocks and callout frames rather than a blank canvas; fill the drawn slots for single-market or single-vertical business cases. |
| Speaker-led opener | The source deck opens directly with a speaker/session chapter slide (`01_chapter_speaker`) rather than a separate cover; `01_chapter_speaker` therefore opens this roster. |

## V. Page Roster

| SVG | Layout key | PowerPoint picker name | Purpose |
|---|---|---|---|
| `01_chapter_speaker.svg` | `chapter_speaker` | Chapter Speaker | Centered session/chapter title with speaker name and role block beneath |
| `02_content_case_shell.svg` | `content_case_shell` | Content Case Shell | Dense case shell with title bar, six-chip top-right segment nav, KPI blocks, and data panels |
| `03_content_agenda_pills.svg` | `content_agenda_pills` | Content Agenda Pills | Three stacked numbered pill bars for compact TOC or three-part discussion walk-throughs |
| `04_content_divider.svg` | `content_divider` | Content Divider | High-contrast full-bleed section divider carrying a single centered section wordmark |
| `05_content_process_framework.svg` | `content_process_framework` | Content Process Framework | Horizontal chevron arrow banner with six evenly spaced milestone dots and phase labels |
| `06_ending.svg` | `ending` | Ending | Four-quadrant showcase/demo grid with bordered image frames and captions |
