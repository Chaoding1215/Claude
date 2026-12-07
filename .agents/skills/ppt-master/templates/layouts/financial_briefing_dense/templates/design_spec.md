---
layout_id: financial_briefing_dense
kind: layout
category: scenario
summary: Dense financial/account-strategy briefing layout system — 6 dark-ground structured 16:9 prototypes featuring a full-width three-panel KPI band and an asymmetric narrow-chart / wide-initiatives split.
keywords: [financial, briefing, kpi-band, dense, consulting, dashboard, segment-analysis]
canvas_format: ppt169
canvas_width: 1280
canvas_height: 720
canvas_viewbox: "0 0 1280 720"
source_canvas_width: 1280
source_canvas_height: 720
source_viewbox: "0 0 1280 720"
replication_mode: standard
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
  02_content_case_shell: ["{{PAGE_TITLE}}", "{{KPI_1_LABEL}}", "{{KPI_1_VALUE}}", "{{KPI_1_DETAIL_1}}", "{{KPI_1_DETAIL_2}}", "{{KPI_2_LABEL}}", "{{KPI_2_VALUE}}", "{{KPI_2_DETAIL_1}}", "{{KPI_2_DETAIL_2}}", "{{KPI_3_LABEL}}", "{{KPI_3_VALUE}}", "{{KPI_3_DETAIL_1}}", "{{KPI_3_DETAIL_2}}", "{{CHART_CAPTION}}", "{{KEY_INITIATIVES_ITEM_1}}", "{{KEY_INITIATIVES_ITEM_2}}", "{{KEY_INITIATIVES_ITEM_3}}", "{{KEY_INITIATIVES_ITEM_4}}", "{{SOURCE_FOOTNOTE}}"]
  03_content_agenda_pills: ["{{TOC_ITEM_1_TITLE}}", "{{TOC_ITEM_2_TITLE}}", "{{TOC_ITEM_3_TITLE}}"]
  04_content_divider: ["{{DIVIDER_TITLE}}"]
  05_content_process_framework: ["{{PAGE_TITLE}}", "{{PHASE_N_LABEL}}", "{{PHASE_N_DESC}}"]
  06_ending: ["{{CLOSING_MESSAGE}}", "{{QUADRANT_N_LABEL}}"]
---

# Financial Briefing (Dense) — Design Specification

## IV. Signature Design Elements

Structure-only layout system distilled from a live financial and account-strategy briefing redesign. Prototype dark fills and accent colors serve only to clarify panel geometry and contrast zones; downstream Brand/Style presets supply final palette, typography, logo, voice, and icon treatment.

| Element | Template-specific behavior |
|---|---|
| Single-line title + KPI hero cap | `02_content_case_shell` keeps titles strictly single-line (`x=36..1244`, tighten wording first, step size down before wrapping) and enforces `hero_number <= page_title_size` inside the KPI band so the page title always remains visually dominant. |
| Full-width three-panel KPI band | Three equal panels (`w=386` each at `x=36, 447, 858`, `y=120..260`) span the full safe width with no competing side chrome. Each panel holds caption label → hero figure → 1–2 lines of supporting variance detail. |
| Asymmetric chart / initiatives split | Below the KPI band, the canvas splits into a narrow left visualization column (`~460 px`, favoring portrait bars or compact tables) paired with a wide right "Key Initiatives" column (`~728 px`) listing 3–5 action-paired bullets (`marker + 2-line statement`). |
| Data-sized charts & inline legends | Size charts to the data rather than stretching to fill dead width, and place legends inside sparse regions of the plot area instead of spending a separate legend row. |
| No decorative nav chrome | Segment-nav strips are deliberately omitted on content pages so horizontal canvas width goes entirely to KPIs, charts, and initiatives; place source attribution in the bottom footnote slot (`y=705`). |

## V. Page Roster

| SVG | Layout key | PowerPoint picker name | Purpose |
|---|---|---|---|
| `01_chapter_speaker.svg` | `chapter_speaker` | Chapter Speaker | Centered session/chapter title with speaker name and role credit block |
| `02_content_case_shell.svg` | `content_case_shell` | Content Case Shell | Core dense briefing slide: single-line title, 3-panel KPI band, narrow left chart zone, wide right initiatives column, and footnote |
| `03_content_agenda_pills.svg` | `content_agenda_pills` | Content Agenda Pills | Three stacked numbered pill bars for compact TOC or agenda walk-throughs |
| `04_content_divider.svg` | `content_divider` | Content Divider | High-contrast full-bleed section divider with centered title wordmark |
| `05_content_process_framework.svg` | `content_process_framework` | Content Process Framework | Horizontal chevron arrow banner with six evenly spaced milestone stops and phase labels |
| `06_ending.svg` | `ending` | Ending | Four-quadrant showcase grid with bordered frames and captions beneath |
