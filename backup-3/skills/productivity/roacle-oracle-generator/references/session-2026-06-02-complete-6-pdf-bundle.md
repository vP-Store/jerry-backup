# Session 2026-06-02: Complete Product v1 Upgrade

## What was built
Complete 6-PDF Roacle product bundle for "The Father Wound Healing Oracle" in the Jerry workspace.

## PDF Format Reference

### Format A: Product v1.pdf (33 pages, 89×127mm)
- Script: `generate_product_v1.py`
- Structure: Cover + Welcome + How to Use + Contents + 28 cards (5 themes) + Closing Blessing = 33 pages
- Theme breakdown: WOUND AWARENESS (6), GENTLE REPARENTING (6), RELEASING THE PAST (6), CLAIMING YOURSELF (5), HEALING & NEW BEGINNINGS (5)
- Each card page: theme header + "Card N" + title + affirmation + 4 gentle prompts
- **CRITICAL: mm coordinates NOT pts.** When `FPDF("P", "mm", (89, 127))`, PW=89, PH=127, MARGIN=5mm

### Format B: Welcome Guide.pdf (3 pages, A5 — 148×210mm)
- Script: `generate_welcome_guide.py`
- Structure: Cover + Welcome content + How to Use / Important Note
- **CRITICAL: Call `lm()` (set_x(MARGIN)) before `multi_cell()` on content pages** — otherwise text starts at default left margin (10mm) instead of inside the gold box

### Format C: Gentle Ritual Companion.pdf (7 pages, A4)
- Script: `generate_ritual_pdf.py`
- Structure: Cover + Intro + 5 ritual pages (each on its own page)
- Parses `### Ritual N – Title` from MD, stops at `---` or "All rituals should"
- Renders `*italic*` sections with gold left accent bar
- Each ritual page has: double gold frame, bg pattern, diamonds, footer

### Format D: 30-Day Journal.pdf (33 pages, A4)
- Script: `generate_journal_pdf.py`
- Structure: Cover + Intro + 30 daily pages (each on own page) + Closing
- Parses `**Day N** – [prompt]` from MD source
- Each day page: "Day N" header, gold divider, gold-bordered prompt box with corner diamonds, journaling lines

### Format E: Closing Blessing.pdf (2 pages, A4)
- Script: `generate_closing_blessing.py`
- Structure: Cover + Full blessing page
- Uses `_render_mixed_text()` to parse `**bold**` and `*italic*` markers inline within the same line
- **CRITICAL: Footer at y=278, NOT y=283.** The outer box bottom edge is at y=283. Footer at 283+ is outside the frame.

### Format F: Cards.pdf (29 pages, A4) — optional variant
- Script: `generate_cards_pdf_v5.py`
- Each card on its own A4 page, with title + affirmation + 4 numbered prompts

## Critical Pitfalls (all encountered and fixed this session)

1. **mm vs pts**: When `FPDF("P", "mm", size)`, all coordinates are in mm. Do NOT use pts values (252, 360). Using pts renders objects outside the page.

2. **Footer position**: `set_y(283)` places text outside the bottom gold frame border. Use y=278 for A4, y=195 for A5.

3. **lm() before multi_cell()**: After `cell(..., align="C", new_x=XPos.LMARGIN)`, cursor resets to default left margin (10mm), NOT the inner gold box edge (MARGIN=18mm). Always call `set_x(MARGIN)` before `multi_cell()` on content pages.

4. **cell() line breaks**: In fpdf2 v2.5+, `cell()` does NOT advance to next line. Use `new_x=XPos.LMARGIN, new_y=YPos.NEXT` for line breaks. Import from `fpdf.enums`.

5. **Markdown strip**: Source MD files contain `**bold**` markers. Strip with `s.replace("**", "").strip()` in all body/ritual functions.

6. **Ritual parsing boundaries**: Stop parsing ritual text at `---` or lines starting with "All rituals should". The MD has multiple separators that can confuse parsers.

## Generator Scripts (in Jerry workspace)
All generators are also copied to skill templates:
- `generate_product_v1.py` → template `pdf_product_v1_template.py`
- `generate_welcome_guide.py` → template `pdf_welcome_guide_template.py`
- `generate_ritual_pdf.py` → template `pdf_ritual_companion_template.py`
- `generate_journal_pdf.py` → template `pdf_journal_template.py`
- `generate_closing_blessing.py` → template `pdf_closing_blessing_template.py`
- `generate_cards_pdf_v5.py` → template `pdf_cards_1perpage_template.py`
