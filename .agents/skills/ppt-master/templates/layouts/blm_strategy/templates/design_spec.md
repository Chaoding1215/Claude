---
layout_id: blm_strategy
kind: layout
category: scenario
summary: BLM (Business Leadership Model) strategy-to-execution consulting layout system — 13 structured 16:9 prototypes with analytical diagrams, tables, matrices, and bottom takeaway banners.
keywords: [blm, strategy, business-leadership-model, training, consulting, dense]
canvas_format: ppt169
canvas_width: 1280
canvas_height: 720
canvas_viewbox: "0 0 1280 720"
source_canvas_width: 1280
source_canvas_height: 720
source_viewbox: "0 0 1280 720"
replication_mode: fidelity
native_structure_mode: structured
page_count: 13
page_types:
  - cover
  - chapter
  - content_text
  - content_text_sidebar
  - content_table
  - content_comparison_cards
  - content_numbered_list_image
  - content_process_horizontal
  - content_hierarchy_diagram
  - content_2x2_matrix
  - content_chart
  - content_icon_grid
  - ending
placeholders:
  03b_content_text_sidebar: ["{{PAGE_TITLE}}", "{{SECTION_NAME}}", "{{CONTENT_AREA}}", "{{KEY_MESSAGE}}", "{{SIDEBAR_TITLE}}", "{{SIDEBAR_BODY}}"]
  03c_content_table: ["{{PAGE_TITLE}}", "{{TABLE_HEADER_1}}", "{{TABLE_HEADER_2}}", "{{TABLE_HEADER_3}}", "{{TABLE_HEADER_4}}", "{{TABLE_ROW_N_LABEL}}", "{{TABLE_ROW_N_VALUE}}", "{{KEY_MESSAGE}}"]
  03d_content_comparison_cards: ["{{PAGE_TITLE}}", "{{CARD_1_HEADER}}", "{{CARD_1_BODY}}", "{{CARD_2_HEADER}}", "{{CARD_2_BODY}}", "{{CARD_3_HEADER}}", "{{CARD_3_BODY}}", "{{CARD_4_HEADER}}", "{{CARD_4_BODY}}", "{{CARD_5_HEADER}}", "{{CARD_5_BODY}}", "{{KEY_MESSAGE}}"]
  03e_content_numbered_list_image: ["{{PAGE_TITLE}}", "{{LIST_ITEM_N_TITLE}}", "{{LIST_ITEM_N_DESC}}", "{{IMAGE}}", "{{KEY_MESSAGE}}"]
  03f_content_process_horizontal: ["{{PAGE_TITLE}}", "{{PHASE_N_LABEL}}", "{{PHASE_N_DESC}}", "{{CONTENT_AREA}}", "{{KEY_MESSAGE}}"]
  03g_content_hierarchy_diagram: ["{{PAGE_TITLE}}", "{{GROUP_1_LABEL}}", "{{GROUP_2_LABEL}}", "{{NODE_LABEL}}", "{{GAP_LABEL}}", "{{RESULT_LABEL}}"]
  03h_content_2x2_matrix: ["{{PAGE_TITLE}}", "{{AXIS_X_LABEL}}", "{{AXIS_Y_LABEL}}", "{{QUADRANT_1_LABEL}}", "{{QUADRANT_2_LABEL}}", "{{QUADRANT_3_LABEL}}", "{{QUADRANT_4_LABEL}}", "{{KEY_MESSAGE}}"]
  03i_content_chart: ["{{PAGE_TITLE}}", "{{CHART_AREA}}", "{{KEY_MESSAGE}}"]
  03j_content_icon_grid: ["{{PAGE_TITLE}}", "{{ICON_ITEM_N_LABEL}}", "{{KEY_MESSAGE}}"]
---

# BLM Strategy — Design Specification

## IV. Signature Design Elements

Structure-only layout system distilled from a 64-slide BLM (Business Leadership Model) strategy-to-execution deck. Prototype fills and fonts exist only to expose zone hierarchy and geometry; palette, typeface identity, logo, voice, and icon style remain downstream Brand/Style decisions.

| Element | Template-specific behavior |
|---|---|
| Action-title header zone | Every content variant opens with a top-left single-line title slot (`x=48..1232, y=24..88`) carrying the page's action conclusion, keeping vertical entry identical across all 10 content geometries. |
| Full-width bottom takeaway banner | Most content variants close with a full-width takeaway strip (`x=0, w=1280, h=48, y≈660`) holding centered `{{KEY_MESSAGE}}` text. Treat it as optional per page; omit on dense chart or framework pages when the body needs full height. |
| Load-bearing analytical skeletons | Each `03*` variant supplies its real structural skeleton (table gridlines, multi-column comparison cards, hierarchy network with connectors, horizontal chevron phases, 2×2 quadrant axes, numbered list + image split) rather than an empty content box. |
| Synthesized chapter divider | Because the source training deck had no standalone section divider, `02_chapter` is synthesized to complete a usable roster while preserving the light-content / bold-divider contrast rhythm. |
| No bundled content assets | Example hardware photos and company logos from the source course are omitted; downstream projects supply their own Brand assets and content visuals. |

## V. Page Roster

| SVG | Layout key | PowerPoint picker name | Purpose |
|---|---|---|---|
| `01_cover.svg` | `cover` | Cover | Full-bleed cover backdrop frame with centered title and subtitle zone |
| `02_chapter.svg` | `chapter` | Chapter Divider | Full-bleed chapter divider with large section numeral, rule, and chapter title |
| `03a_content_text.svg` | `content_text` | Content Text | Single bordered text frame for dense narrative or Q&A breakdowns |
| `03b_content_text_sidebar.svg` | `content_text_sidebar` | Content Text Sidebar | Main body (~65% left) paired with a highlighted case-study sidebar (~35% right) |
| `03c_content_table.svg` | `content_table` | Content Table | Structured 4-column × 5-row analytical grid with header row and takeaway bar |
| `03d_content_comparison_cards.svg` | `content_comparison_cards` | Content Comparison Cards | 3–5 side-by-side comparison columns with header bands for option evaluation |
| `03e_content_numbered_list_image.svg` | `content_numbered_list_image` | Content Numbered List Image | Left numbered vertical list with connector cues paired with a right visual zone |
| `03f_content_process_horizontal.svg` | `content_process_horizontal` | Content Process Horizontal | Left-to-right 4-phase chevron/process flow for DSTE and planning cycles |
| `03g_content_hierarchy_diagram.svg` | `content_hierarchy_diagram` | Content Hierarchy Diagram | Signature multi-node BLM framework network with labeled boxes and connectors |
| `03h_content_2x2_matrix.svg` | `content_2x2_matrix` | Content 2x2 Matrix | Quadrant matrix with labeled X/Y axes for portfolio and opportunity mapping |
| `03i_content_chart.svg` | `content_chart` | Content Chart | Framed data-visualization canvas with axis baselines and bottom takeaway |
| `03j_content_icon_grid.svg` | `content_icon_grid` | Content Icon Grid | 2×3 factor/capability grid pairing icon nodes with structured labels |
| `04_ending.svg` | `ending` | Ending | Centered stylized closing wordmark with bottom accent rule |
