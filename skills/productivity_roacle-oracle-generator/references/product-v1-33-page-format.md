# Product v1 — 33-Page Compact Deck Format

## Overview

The Product v1 PDF is a **33-page booklet in 89×127 mm (3.5×5")** format. It matches the finished v3 products found at `Desktop/roacle alles - Kopie/` (Anxiety Relief Oracle, Trauma Recovery Oracle, Inner Child Healing Oracle, Shadow Work Oracle, Codependency Healing Oracle — all use this exact pattern).

## Page Structure

| Page | Section | Description |
|------|---------|-------------|
| p1 | **Cover** | Deck title, subtitle "28 Cards for...", Roacle branding |
| p2 | **Welcome** | "W E L C O M E" — warm personal intro letter |
| p3 | **How to Use** | "H O W  T O  U S E  T H I S  D E C K" — instructions + daily practice |
| p4 | **Contents** | "C O N T E N T S" — 5 themes with card counts |
| p5-p32 | **28 Cards** | Grouped into 5 healing themes (e.g. 6+6+6+5+5 cards) |
| p33 | **Closing Blessing** | "A  C L O S I N G  B L E S S I N G" — poetic farewell |

## Per-Card Page Design (pages 5-32)

Each card page has:
1. **Theme header bar** — colored strip at top with theme name (e.g. "WOUND AWARENESS")
2. **Card number** — "Card N" centered below theme bar
3. **Card title** — in title font, larger size, centered
4. **Gold rule divider** — horizontal line with diamond
5. **Affirmation** — italic text in a gold border box (border drawn AFTER multi_cell for auto-sizing)
6. **Gold rule divider** — separates affirmation from prompts
7. **"Gentle Prompts:"** label
8. **4 numbered prompts** — each with a gold circle badge + text
9. **Footer** — deck name centered at bottom

## Card Theme Grouping

Cards must be grouped into exactly 5 healing themes. Each theme's card count varies but should be documented on the Contents page. Example from Father Wound Healing Oracle:
- WOUND AWARENESS (6 cards)
- GENTLE REPARENTING (6 cards)
- RELEASING THE PAST (6 cards)
- CLAIMING YOURSELF (5 cards)
- HEALING & NEW BEGINNINGS (5 cards)

## Critical fpdf2 Settings

```python
from fpdf import FPDF
from fpdf.enums import XPos, YPos

# Page size in mm — ALL coordinates are in mm too!
pdf = FPDF("P", "mm", (89, 127))
pdf.set_auto_page_break(auto=False)

# Constants (mm):
PW = 89    # page width
PH = 127   # page height
M = 5      # margin
CW = PW - 2 * M  # usable width = 79 mm
```

## Script Pattern

See `templates/pdf_product_v1_template.py` for the full template. Key sections to customize:
- `DECK_NAME` — change per deck
- `CARDS` array — define each card's (theme, num, title, affirmation) tuple
- Theme counts in `contents_page()` — must match actual card counts
- Welcome text, How to Use instructions, Closing Blessing — rewrite per theme

## Verification

After generation, verify:
- [ ] Exactly 33 pages (check via `len(fitz.open(path))`)
- [ ] No merged words (regex `[a-z][A-Z][a-z]`)
- [ ] No markdown leftovers (`**`, `__`)
- [ ] Contents card counts match actual cards per theme
- [ ] Page size is 89×127 mm (252×360 pts internally)
