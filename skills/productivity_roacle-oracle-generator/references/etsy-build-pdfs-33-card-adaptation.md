# Etsy build_pdfs.py → Roacle 33-Card Adaptation Guide

## Source
Adapted from `Desktop/etsy/Decks/fertig/...` production pipeline. The original `build_pdfs.py` (560 lines) produces 5 PDFs from 52 card images + deck_config.json. This document shows how to adapt that engine for Roacle's 33-card (28+5) format.

## Core Differences

| Aspect | Etsy (52 cards) | Roacle (33 cards) |
|--------|----------------|--------------------|
| Cards | 52 illustrated | 28 illustrated + 5 support pages |
| Page size | 924×1316 px (companion), 896×1372 px (card sheet) | Same sizes work |
| Card sheet | 3×3 grid = 9 per page → 6 pages | Custom grid or 4×2 / 3×3 |
| Fonts | canvas-fonts (Gloock, CrimsonPro, WorkSans) | Same fonts work |
| Output | 5 PDFs | 6 files (Welcome + Ritual + Journal + Closing + Product + Etsy Listing) |

## The deck_config.json Pattern (Data-Driven)

The core innovation: separate **configuration** (deck_config.json) from **rendering** (build_pdfs.py). This allows generating one deck per config file without touching code.

### Roacle deck_config.json Schema (33-Card Version)

```json
{
  "deck_name": "The Mother Wound Healing Oracle",
  "deck_subtitle": "33 Cards – Gentle Healing for the Wounded Daughter",
  "deck_dir": "C:/Users/kevin/Desktop/Rick Sanchez/Working Deck/Cards/",
  "out_dir": "C:/Users/kevin/Desktop/Rick Sanchez/Working Deck/Output/",
  "font_dir": "",
  "colors": {
    "bg":       [15, 12, 28],
    "bg2":      [30, 20, 45],
    "border":   [160, 120, 50],
    "accent":   [192, 158, 60],
    "gold":     [220, 180, 70],
    "text":     [248, 238, 210],
    "text_dim": [205, 190, 160]
  },
  "categories": {
    "Awareness": {
      "color":         [200, 150, 180],
      "extended_text": "In this card, awareness dawns gently...",
      "reflection":    "What is one truth you are gently ready to see?",
      "practice":      "Sit quietly for three breaths and ask: what wants to be seen?",
      "label":         "Gentle Awareness"
    },
    "Healing": {
      "color":         [150, 200, 180],
      "extended_text": "...",
      "reflection":    "...",
      "practice":      "...",
      "label":         "Sacred Healing"
    }
  },
  "cards": [
    ["Gently Opening the Door", "Awareness", "The first step is always tenderness."],
    ["Honouring What Was", "Healing", "Your past shaped you. Your healing redefines you."]
  ],
  "welcome_quote": "Healing is not a race — it is a returning, again and again, to yourself with love.",
  "quote_source": "— Roacle",
  "deck_intro_short": "The Mother Wound Healing Oracle is a 33-card gentle healing deck...",
  "deck_intro_long": "This oracle was created for those navigating the tender territory...",
  "opening_blessing": "May every card you draw be a soft landing on your healing path."
}
```

### Page Size Constants (from Etsy original)

```python
SHEET_W,     SHEET_H     = 896,  1372  # Card print sheet (3×3 grid)
COMPANION_W, COMPANION_H = 924,  1316  # Welcome, Print Guide, Spreads, Guidebook
```

### PDF Save Pattern (from Etsy original — critical!)

```python
from PIL import Image
import img2pdf
import io
import os

def save_real_pdf(pil_images, output_path, page_w, page_h):
    """Saves a list of PIL Images as a real PDF 1.3 file via img2pdf."""
    jpeg_bytes = []
    for img in pil_images:
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=92)
        jpeg_bytes.append(buf.getvalue())
    
    w_pt = img2pdf.in_to_pt(page_w / 96)
    h_pt = img2pdf.in_to_pt(page_h / 96)
    layout = img2pdf.get_layout_fun((w_pt, h_pt))
    pdf_bytes = img2pdf.convert(jpeg_bytes, layout_fun=layout)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "wb") as f:
        f.write(pdf_bytes)
```

⚠️ **NEVER use**: PIL.save("file.pdf"), zipfile with .pdf extension, or reportlab for image-based PDFs. Only img2pdf creates real PDF 1.3 files that open correctly.

### Font Loader Pattern (from Etsy original)

```python
FONT_DIR = "C:/path/to/canvas-fonts/"  # or "" for auto-detect

def load_font(name, size):
    try:
        return ImageFont.truetype(f"{FONT_DIR}/{name}", size)
    except Exception:
        return ImageFont.load_default()

# Available fonts:
# Titles:   Gloock-Regular.ttf, YoungSerif-Regular.ttf, Lora-Regular.ttf
# Body:     CrimsonPro-Regular.ttf, CrimsonPro-Bold.ttf, CrimsonPro-Italic.ttf
# Labels:   WorkSans-Bold.ttf, WorkSans-Regular.ttf, Outfit-Bold.ttf
# Decorative: PoiretOne-Regular.ttf, NationalPark-Regular.ttf
```

### PIL Design Primitives (from Etsy original — reusable)

```python
from PIL import Image, ImageDraw, ImageFont

PAGE_W, PAGE_H = 924, 1316
MARGIN = 60
TW = PAGE_W - MARGIN * 2

def new_page(bg_color=(15, 12, 28)):
    img = Image.new("RGB", (PAGE_W, PAGE_H), bg_color)
    return img, ImageDraw.Draw(img)

def draw_border(d, x1, y1, x2, y2, color=None, width=1):
    c = color or (160, 120, 50)
    for i in range(width):
        d.rectangle([x1+i, y1+i, x2-i, y2-i], outline=c)

def draw_divider(d, y, x1=None, x2=None, color=None):
    d.line([(x1 or MARGIN, y), (x2 or PAGE_W-MARGIN, y)], fill=color or (160, 120, 50), width=1)

def draw_diamond(d, cx, cy, size=6, color=None):
    c = color or (220, 180, 70)
    d.polygon([(cx, cy-size), (cx+size, cy), (cx, cy+size), (cx-size, cy)], fill=c)

def draw_leaf_row(d, y, count=7, color=None):
    spacing = (PAGE_W - MARGIN*2) // (count - 1)
    for i in range(count):
        draw_diamond(d, MARGIN + i*spacing, y, 3, color or (192, 158, 60))

def wrap_text(d, text, font, max_width):
    words = text.split()
    lines, current = [], ""
    for word in words:
        test = (current + " " + word).strip()
        if d.textbbox((0, 0), test, font=font)[2] <= max_width:
            current = test
        else:
            if current: lines.append(current)
            current = word
    if current: lines.append(current)
    return lines

def draw_text_block(d, text, font, x, y, max_width, color, line_spacing=6):
    for line in wrap_text(d, text, font, max_width):
        d.text((x, y), line, font=font, fill=color)
        y += d.textbbox((0, 0), line, font=font)[3] + line_spacing
    return y
```

### Page Header/Footer (from Etsy original — universal)

```python
def page_header(img, d, title, subtitle=None, deck_name="DECK NAME"):
    # Top colour bars
    d.rectangle([0, 0, PAGE_W, 8], fill=C_BORDER)
    d.rectangle([0, 8, PAGE_W, 10], fill=C_GOLD)
    # Outer page border (double)
    draw_border(d, 20, 20, PAGE_W-20, PAGE_H-20, C_BORDER, 1)
    draw_border(d, 25, 25, PAGE_W-25, PAGE_H-25, C_ACCENT, 1)
    # Header panel
    d.rectangle([20, 20, PAGE_W-20, 130], fill=C_BG2)
    draw_border(d, 20, 20, PAGE_W-20, 130, C_BORDER, 1)
    # Deck name
    f_deck = load_font("CrimsonPro-Italic.ttf", 18)
    d.text((PAGE_W//2, 38), deck_name, font=f_deck, fill=C_GOLD, anchor="mm")
    draw_divider(d, 58, 60, PAGE_W-60, C_BORDER)
    draw_diamond(d, PAGE_W//2, 58, 5, C_GOLD)
    # Title
    f_title = load_font("Gloock-Regular.ttf", 42)
    d.text((PAGE_W//2, 93), title.upper(), font=f_title, fill=C_TEXT, anchor="mm")
    if subtitle:
        f_sub = load_font("CrimsonPro-Italic.ttf", 20)
        d.text((PAGE_W//2, 118), subtitle, font=f_sub, fill=C_TEXT_DIM, anchor="mm")
    draw_divider(d, 130, 20, PAGE_W-20, C_BORDER)
    draw_diamond(d, PAGE_W//2, 130, 5, C_GOLD)
    return 150

def page_footer(d, page_num=None, section_name=None, deck_name="DECK NAME"):
    draw_divider(d, PAGE_H-90, 20, PAGE_W-20, C_BORDER)
    draw_diamond(d, PAGE_W//2, PAGE_H-90, 5, C_GOLD)
    f_foot = load_font("CrimsonPro-Italic.ttf", 16)
    d.text((PAGE_W//2, PAGE_H-70), deck_name, font=f_foot, fill=C_ACCENT, anchor="mm")
    if page_num:
        d.text((PAGE_W-55, PAGE_H-70), str(page_num), font=f_foot, fill=C_BORDER, anchor="mm")
    if section_name:
        d.text((55, PAGE_H-70), section_name, font=f_foot, fill=C_BORDER, anchor="lm")
    d.rectangle([0, PAGE_H-10, PAGE_W, PAGE_H], fill=C_BORDER)
    d.rectangle([0, PAGE_H-12, PAGE_W, PAGE_H-10], fill=C_GOLD)
```

## Token Budget (for planning)

| Action | Approx tokens |
|--------|--------------|
| Batch vision (12 images) | ~2,000 |
| All batches (53 images) | ~10,000 |
| Generate deck_config.json | ~1,500 |
| Run build_pdfs.py | ~200 |
| Total | ~12,000 |

For Roacle (33 cards): 3 batches of 12 = ~6,000 tokens for vision.

## Batched Vision Analysis Pattern (from Etsy SKILL.md)

Always read images in batches of 12 for efficiency. Extract from each card:
- Card name (large text at top)
- Category/theme (from colour, symbol, or text)
- Poetic subtitle or message

After all batches, extract from backsheet:
- BG_COLOR, BORDER_COLOR, ACCENT_COLOR, TEXT_COLOR, TEXT_DIM
- CATEGORIES list
- TONE (earthy / mystical / gentle / poetic / etc.)

## Full source

For the complete 560-line build_pdfs.py (original 52-card version), see:
`/tmp/skill_extract/oracle-deck-production/oracle-deck-production/scripts/build_pdfs.py`
