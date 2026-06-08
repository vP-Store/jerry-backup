# Gentle Ritual Companion — 1 Ritual Per Page Format

## Overview

The Ritual Companion PDF is an **A4 document** (210×297 mm) where each ritual occupies its **own full page** with a gold double-border frame, sacred geometry ornaments, and a dark navy background with subtle watermark lines.

## Page Structure

| Page | Content |
|------|---------|
| p1 | **Cover** — deck title, "Gentle Ritual Companion", Roacle branding, sacred geometry symbol |
| p2 | **Intro** — "These rituals are designed to be soft, safe, and honoring of your nervous system..." |
| p3-p7 | **Rituals 1-5** — one ritual per page (adjust count per deck) |

## Per-Ritual Page Design

Each ritual page has:
1. **Full page background** — dark navy (`C_BG = (18, 22, 50)`) with vertical watermark lines
2. **Gold double-border frame** — outer border, gold middle border, inner border
3. **Top/bottom bars** — dark border bar + thin gold line
4. **Corner L-ornaments** — gold L-shapes at all four corners
5. **Top diamonds** — 9 small gold diamonds across the top
6. **"Ritual N" title** — in bold, gold, centered
7. **Gold rule** — horizontal line with diamond centerpiece
8. **Ritual name** — in title font (Constantia), 14pt, cream text
9. **Gold rule** — second divider
10. **Body text** — multiple sections:
    - Regular body text: Georgia 9.5pt, cream
    - *Italic affirmations*: italic font with a **gold side bar** (0.8mm wide rect drawn along the left edge of the italic block)
    - Bullet points: gold diamond bullet + text
    - Dashed lines (`—`): italic, dimmer text
11. **Footer** — deck name + "Gentle Ritual Companion · Roacle"

## MD Source Format

```markdown
### Ritual N – Title
Body paragraph text...

*Italic affirmation text*

--- (separator)
More body text...
```

The parser looks for:
- **`### Ritual N – Title`** — ritual header (level 3 heading)
- Body text between rituals
- `*italic*` — wrapped text rendered with gold side bar
- `---` — stops ritual collection

## fpdf2 Implementation Notes

- Page size: A4 → `FPDF("P", "mm", "A4")`
- `set_auto_page_break(auto=False)` — manual page control
- Gold side bar for italic: draw `rect(M+1, y0, 0.8, y1-y0, "F")` after multi_cell
- `_box()` — reusable full-page frame function
- `_bg_pattern()` — vertical watermark lines every 14mm
- `_footer()` — placed at y=283, includes bottom diamonds

## Script Pattern

See `templates/pdf_ritual_companion_template.py` for the full template.
