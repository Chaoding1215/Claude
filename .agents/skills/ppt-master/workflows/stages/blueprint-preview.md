---
description: Opt-in pilot-page preview gate at the start of Generate Step 6. Triggered only when the user explicitly asks. Before the normal P01–P05 → early gate → remaining pages cadence, the Executor renders 1–2 representative pilot pages first and HARD STOPS so the user can confirm composition, density, and visual language before committing the whole deck.
---

# Blueprint Preview Workflow

> Standalone, **opt-in** pilot-page gate for [`generate-pptx.md`](../generate-pptx.md) Step 6.
> The default Executor phase generates pages continuously (`P01–P05 → --stage early → remaining pages → final gate`), where `--stage early` is an automated static check without a user pause. When the user explicitly asks to inspect the visual look before committing the deck, this stage authors 1–2 **pilot pages** first, validates and previews them through the existing SVG pipeline, then **stops** for explicit user approval before generating the remaining pages.

This stage is **conditional**, same shape as [`refine-spec.md`](./refine-spec.md): it never fires on its own and the default path is unchanged. Pilot pages are ordinary `<project_path>/svg_output/` SVGs — **not** throwaway bitmap mockups — so approved pilots stay directly in the deck.

## When to Run

The user **explicitly asks** to preview the look / a sample page / the composition before the full deck is generated:

| Pattern | Example |
|---|---|
| "show me one page first" | "do a sample slide before you build all of them" |
| "let me see the style on a real page before the rest" | "render the cover and one content page, then pause" |
| "preview the composition before committing the deck" | "I want to approve the look before generating 20 slides" |

**Default is OFF.** No explicit request → skip this stage and follow [`generate-pptx.md`](../generate-pptx.md) Step 6 directly.

**Prerequisite**: `design_spec.md` and `spec_lock.md` exist, Strategist confirmation is settled, and Step 6's `text_measure.py calibrate` + live-preview startup have completed.

---

## Step 1: Pick the pilot pages

Choose the **smallest set that de-risks the look** — normally 1–2 pages, never the whole deck:

- **The cover (`P01`)** — highest visual variance and sets tone.
- **One representative content page** — choose a dense content page whose `page_layouts` / `page_charts` pattern is reused most heavily across the deck (for structured Layout/Deck runs, pick the layout's signature high-density variant).

State the chosen pilot pages and rationale in one line, then proceed without asking the user to pick them unless they already specified pages.

---

## Step 2: Author, statically check, and preview the pilot pages only

Author **only** the pilot pages into `<project_path>/svg_output/` following [`executor-base.md`](../../references/executor-base.md) (and [`executor-structured.md`](../../references/executor-structured.md) when `pptx_structure.mode: structured`).

1. Run the partial-roster static checker on the authored pilot(s):
   ```bash
   python3 ${SKILL_DIR}/scripts/svg_quality_checker.py <project_path> --canonical-authoring --stage early --json
   ```
   Fix any blocking error before presenting — never show a broken pilot.
2. Keep the live-preview server running (`scripts/svg_editor/server.py <project_path> --live --daemon`, per [`live-preview.md`](./live-preview.md)) or render pilot PNGs via `visual_review.py --pages <pilot_ids>` so the user sees the real rendered look.

Do **not** run `finalize_svg.py` or `svg_to_pptx.py` here — export remains Step 7 once the full roster exists.

---

## Step 3: ⛔ HARD STOP — confirm or revise

Present the rendered pilot pages and **wait for explicit user approval or revision before authoring any remaining page**. Discuss concretely in prose (no numeric rubric scores):

- **Composition** — does the layout follow information weight rather than falling into a uniform grid?
- **Density** — does realized content density match `page_rhythm` / `delivery_purpose`? (If under-supplied, consult [`docs/agents/ppt-master-evidence.md`](../../../../../docs/agents/ppt-master-evidence.md) §2–§3.)
- **Visual language** — do the locked palette, typography ramp, icon style, and data-viz treatment read as intended?

Route the user's response:

- **Approve** → go to Step 4.
- **Local composition tweak** (spacing, element position, minor accent adjustment) → update the pilot SVG directly, re-run `--stage early`, re-present.
- **Spec-level change** (palette, typography, layout system, page rhythm, outline) → hand back to [`refine-spec.md`](./refine-spec.md) to update `design_spec.md` and `spec_lock.md` in sync, re-run `text_measure.py calibrate`, and **regenerate the pilot** before continuing.

---

## Step 4: Hand back to Generate Step 6

Once the pilot is approved, return to [`generate-pptx.md`](../generate-pptx.md) Step 6 and author the **remaining** pages in the normal cadence (`P01–P05 → --stage early → remaining pages → final gate`) without redrawing approved pilot pages. Continue to Step 7 export as usual.
