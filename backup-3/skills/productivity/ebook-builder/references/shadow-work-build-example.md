# Shadow Work for Beginners — Build Reference

## Session: 2026-06-09

First eBook built via the `ebook-builder` workflow. Used as the reference/template for all future eBooks.

## Target Spec

| Field | Value |
|-------|-------|
| Title | Shadow Work for Beginners: The Complete Guide |
| Subtitle | Embrace Your Shadow, Transform Your Life |
| Pages | 25 + cover = 26 |
| Format | A4 PDF (210×297mm) |
| Language | English (worldwide Etsy) |
| Price | €6.99 |
| Cross-sells | "Shadow Work Oracle Deck / Inner Child Healing Oracle" (vp-store.de) |
| Folder | `D:\jerrys-brain\ebooks\shadow-work-for-beginners\` |

## Chapters

1. The Origins of the Shadow (Carl Jung, personal + collective shadow, the gold in the shadow)
2. How Your Shadow Forms (7 sources of shadow formation, cost of repression)
3. Recognizing Your Shadow in Daily Life (7 signals, trigger log exercise, 3 layers)
4. The Shadow Work Toolkit (6 tools: journaling, inner dialogue, active imagination, body, dreams, self-compassion)
5. 30 Shadow Work Prompts (6 pages, prompts 1-30, working with prompts, deepening practice, what to expect)
6. Integrating Your Shadow (4 steps: recognition, acceptance, compassion, integration + ritual + timeline)
7. Common Challenges (5 challenges with coping strategies)
8. Living Integrated (morning practice, micro-practices, weekly/monthly review, creating container)
Journal Page: blank template with writing lines
Closing Blessing: warm parting message + cross-sell

## Content Writing Notes

- Written as Markdown with `<!-- Page N: Title -->` separators
- Inline **bold** converts to `<strong>`, *italic* to `<em>`
- Must be written in manageable chunks — total content is ~6,400 words
- Shell quoting problem with apostrophes: write Python scripts (not shell heredocs) that append content in parts
- Each chapter: intro paragraph + 2-3 sub-sections with bullet points

## Cover Image

Generated via `image_generate(prompt="...", aspect_ratio="portrait")`:
*A pastel watercolor book cover for "Shadow Work for Beginners". A gentle silhouette of a person standing at the threshold between shadow and light. Soft golden light illuminates their path forward. Deep midnight blue and warm amber tones. Ethereal, gentle, inviting. No text.*

Saved as `cover.jpg` in the project folder. Embedded in HTML via `background-image: url('file:///...')`.

## CSS Design Tokens

| Element | Property | Value |
|---------|----------|-------|
| Page BG | `background` | `#f5f0e6` creme |
| Cover BG | `background` | `#1a1a2e` deep navy |
| Accent/gold | `color` | `#c4a24a` |
| Body font | `font-family` | 'Cormorant Garamond', Georgia, serif |
| Body size | `font-size` | 11.5pt |
| Body line-height | `line-height` | 1.6 |
| H1 font | `font-family` | 'Playfair Display', Georgia, serif |
| H1 size | `font-size` | 22pt |
| H2 color | `color` | `#c4a24a` (gold) |
| H2 size | `font-size` | 16pt |
| Footer | `font-size` | 8pt, centered, top-border |

## Page Spec

- `width: 210mm; height: 297mm` (A4)
- `padding: 25mm 28mm` (generous margins)
- `overflow: hidden` — prevents Chromium splitting
- `page-break-after: always; break-after: page`

## PDF Result

| Metric | Value |
|--------|-------|
| Total pages | 26 |
| Total words | ~6,366 |
| File size | 2.0 MB |
| Cover image | ✅ embedded |
| Prompts | ✅ 30/30 |
| QA status | ✅ PASS |

## Build Script

`D:\jerrys-brain\ebooks\shadow-work-for-beginners\build_ebook.py` — standalone Python script:
1. Reads content.md → splits on `<!-- Page N -->`
2. md_to_html() parser: headers, bold/italic, lists, hr, escape HTML chars
3. Wraps in HTML with CSS + Google Fonts
4. Playwright chromium → PDF
