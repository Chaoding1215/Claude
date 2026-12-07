---
brand_id: huawei
kind: brand
summary: Huawei corporate identity — official red/dark-neutral theme extracted from Huawei 16:9 template for ICT, enterprise, carrier, and strategy briefings
primary_color: "#C7000A"
---

# Huawei Brand Specification

> Identity-only preset. No SVG page roster — pages are composed freely under these constraints.

## I. Brand Overview

| Property | Value |
|---|---|
| Brand Name | Huawei (华为) |
| Use Cases | Enterprise/telecom/ICT briefings, internal strategy reports, product and solution decks, carrier and customer presentations |
| Tone | Formal, precise, corporate, technology-forward, evidence-led |
| Sources | Extracted from Huawei official light-version 16:9 PPTX template theme XML and embedded corporate lockup asset (`[fact]`) |

## II. Color Scheme

| Role | HEX | Provenance | Notes |
|---|---|---|---|
| primary | `#C7000A` | fact | Huawei Red — theme `accent1` / primary brand accent |
| secondary | `#E9002F` | fact | Brighter red variant — theme `accent2`, for focal highlights |
| accent | `#F4A100` | fact | Amber/gold — theme `accent3`, sparing use for callouts or data-viz |
| neutral-dark | `#232323` | fact | Dark neutral — theme `accent5` |
| muted-text | `#666666` | fact | Secondary gray — theme `accent6`, captions and annotations |
| text | `#1D1D1A` | fact | Primary body text (near-black) |
| bg | `#FFFFFF` | fact | Default light canvas (`#1D1D1A` ground with `#FFFFFF` text for dark variant) |

Red carries the primary brand weight under a restrained-accent discipline: let white, near-black, and neutral gray build the page structure, and spend `#C7000A` deliberately on titles, key dividers, and focal callouts rather than large body fills.

## III. Typography

| Role | Family | Weight |
|---|---|---|
| title | `Arial, "Microsoft YaHei", sans-serif` | 700 |
| body | `Arial, "Microsoft YaHei", sans-serif` | 400 |
| data | `Arial, "Microsoft YaHei", sans-serif` | 600–700 |

- Write the unified CSS stack `Arial, "Microsoft YaHei", sans-serif` on SVG text elements; `svg_to_pptx.py` automatically resolves Latin glyphs to `<a:latin typeface="Arial"/>` and East Asian glyphs to `<a:ea typeface="Microsoft YaHei"/>` in OOXML without manual per-script `<tspan>` splitting.
- In custom PPTX generation outside `svg_to_pptx.py` (such as PptxGenJS), ensure both `<a:latin typeface="Arial"/>` and `<a:ea typeface="Microsoft YaHei"/>` are populated rather than relying on an unset theme East Asian fallback.

## IV. Logo

| File | Form | Usage |
|---|---|---|
| `../images/logo.png` | Huawei red flower emblem + "HUAWEI" wordmark (529×116, transparent PNG) | Cover-only corporate lockup (top-left or top-right) |

- Cover: place cleanly in the top-left or top-right corner; avoid stamping on every content slide.
- Clearspace: leave at least 0.5× logo height of clear space on all sides; never overlap text or busy photographic backgrounds.
- External publication must follow Huawei trademark and brand-asset guidelines.

## V. Voice & Tone

- Formality: formal
- Person: organization-first / we (`我们`)
- Emoji: forbidden
- Abbreviations: spell out on first use; standard ICT/telecom acronyms (e.g. 5G, SD-WAN, O&M) may be used once clear
- Internal circulation convention: when preparing internal Huawei decks, include the standard cover metadata block (`部门 / 作者 / 日期` — Department / Author / Date) and Security Level classification marker.

## VI. Icon Style

- Preference: linear
- Recommended libraries: `tabler-outline`, `lucide` (thin-stroke, precise geometric line icons matching Huawei's clean engineering register; avoid cartoon or heavy filled sets).
