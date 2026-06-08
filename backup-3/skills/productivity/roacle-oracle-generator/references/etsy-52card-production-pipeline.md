# Etsy 52-Card Oracle Deck Production Pipeline

## Source
This reference documents the existing production system found at `C:\Users\kevin\Desktop\etsy\` — a complete Grok → Claude → PDF → Etsy pipeline for 52-card oracle decks. While Roacle uses 33 cards (28+5), the architectural patterns are directly transferable.

## Workflow Overview

```
Grok (image generation via Grok Imagine)
   → grokcards/<DeckName>/  (52+1 JPGs with meaningful filenames)
   → Claude reads all cards in batches of 12 via vision
   → Claude generates deck_config.json
   → build_pdfs.py reads config → produces 5 themed PDFs
   → PDFs copied to fertig/<DeckName>/
   → Etsy draft created via browser automation (etsy-draft-listing.skill)
   → processed_decks.xlsx updated
```

## Completed Decks (tracked in processed_decks.xlsx)

| Deck | Etsy Listing |
|------|-------------|
| mudras deck | `etsy.com/listing/4510384405` |
| The Lumina Veil Oracle | `etsy.com/listing/4510530218` |
| The Golden Thorn Oracle | `etsy.com/listing/4510664914` |
| The Wildheart Animal Spirit Oracle | `etsy.com/listing/4510794267` |
| Oracle Shadow Work | `etsy.com/listing/4511286797` |

~8 additional completed decks in `fertig/` without Etsy tracking.

## Key Architectural Patterns

### 1. Deck Configuration (deck_config.json)

Instead of hard-coding card data in a Python script, use a JSON config:

```json
{
  "deck_name": "My Oracle Deck",
  "deck_subtitle": "52 Cards · Five Elements",
  "deck_dir": "/absolute/path/to/card/images/",
  "out_dir":  "/absolute/path/for/output/pdfs/",
  "colors": {
    "bg":       [18, 12, 28],
    "bg2":      [30, 20, 45],
    "border":   [160, 120, 50],
    "accent":   [192, 158, 60],
    "gold":     [220, 180, 70],
    "text":     [248, 238, 210],
    "text_dim": [205, 190, 160]
  },
  "categories": {
    "CategoryName": {
      "color":         [R, G, B],
      "extended_text": "Interpretation shared by all cards in this category.",
      "reflection":    "A reflection question.",
      "practice":      "A daily practice suggestion.",
      "label":         "Short label (1-2 words) for grid"
    }
  },
  "cards": [
    ["Card Name", "CategoryName", "Subtitle or message"]
  ],
  "welcome_quote":    "Short inspiring quote",
  "quote_source":     "Attribution",
  "deck_intro_short": "2-3 sentence intro",
  "deck_intro_long":  "4-6 sentence intro for guidebook cover",
  "opening_blessing": "Poetic closing sentence",
  "spreads": [
    {"n": 3, "title": "Three Rivers – Past · Present · Future", ...}
  ]
}
```

**Key insight:** Colors are extracted from the card back image using PIL + numpy median sampling. This makes each deck uniquely themed without manual color picking.

### 2. PDF Generation Engine (build_pdfs.py)

A single 560-line Python script using **PIL + img2pdf** that generates all 5 PDFs from one config file.

**Critical rule:** Always use `img2pdf` for final PDF output. Never use `PIL.Image.save("file.pdf")` (single-page only, non-standard) or `zipfile` with `.pdf` extension (opens as ZIP on user's computer). The correct pattern:

```python
import img2pdf, io
from PIL import Image

def save_real_pdf(pil_images, output_path, page_w, page_h):
    jpeg_bytes = []
    for img in pil_images:
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=92)
        jpeg_bytes.append(buf.getvalue())
    w_pt = img2pdf.in_to_pt(page_w / 96)
    h_pt = img2pdf.in_to_pt(page_h / 96)
    layout = img2pdf.get_layout_fun((w_pt, h_pt))
    pdf_bytes = img2pdf.convert(jpeg_bytes, layout_fun=layout)
    with open(output_path, "wb") as f:
        f.write(pdf_bytes)
```

Page sizes:
- Card sheet: 896 × 1372 px
- Companion PDFs (Welcome, Print Guide, Spreads, Guidebook): 924 × 1316 px

### 3. Design System (PIL Primitives)

All companion PDFs share reusable primitives:
- `page_header(img, d, title, subtitle)` — double border + gold accents + deck name + title
- `page_footer(d, page_num, section_name)` — divider + diamond + deck name + page number
- `draw_border(d, x1, y1, x2, y2, color, width)`
- `draw_diamond(d, cx, cy, size, color)` — rotated square ornament
- `draw_leaf_row(d, y, count)` — row of small diamonds
- `draw_card_slots(d, panel_x, panel_y, panel_w, num_cards)` — numbered card placeholders
- `draw_element_badge(d, x, y, name, color)` — coloured ◆ label

**Fonts used:** Gloock-Regular.ttf (titles), CrimsonPro (body + italic + bold), WorkSans-Bold (labels), PoiretOne-Regular.ttf (decorative). Source: `canvas-fonts/` directory.

### 4. The 5-PDF Bundle Structure

| PDF | Pages | Size | Content |
|-----|-------|------|---------|
| `52_Printable_Cards_PDF.pdf` | 7 | 3-6 MB | 3×3 grid. Pages 1-6 = cards 1-52 (9 per page). Page 7 = 9× backsheet. |
| `Welcome__Instructions_PDF.pdf` | 1 | 200-400 KB | Opening quote, intro paragraph, 5-step how-to, categories grid, closing blessing |
| `Print_Guide_Creatrix_Oracle_PDF.pdf` | 1 | 200-400 KB | Card size callout, what you need, printer settings, cutting/assembly, tips |
| `Sacred_Spreads_Cheat_Sheet_PDF.pdf` | 2 | 200-400 KB | 6 spreads (1-6 cards) with themed names + meanings + ritual tips |
| `Full_Guidebook_PDF.pdf` | 14 | 2-4 MB | Cover + 13 pages, 4 cards per page with element badge + extended text + reflect/practice |

### 5. Etsy Listing Automation (etsy-draft-listing.skill)

Browser-based automation for creating German Etsy drafts:
- URL: `/your/shops/me/tools/listings/create` (NOT `/sell/listings/new` — that returns 404!)
- Select "Digitale Dateien" first — this changes which fields appear
- Title: max 140 characters
- Tags: exactly 13, max 20 chars each, confirmed via "Alle 13 verwendet" indicator
- Category: use Top-Kategorien (faster than search)
- "Wann hergestellt?" dropdown: set via JavaScript (`sel.value = '2020_2026'`) — UI clicks are unreliable
- Price: German locale uses comma (9,99 not 9.99)
- Three radio groups: "Ich war's", "Ein fertiges Produkt", "Von mir geschaffen"
- Save as draft, extract listing ID from URL

### 6. Image Handling

- 52 card images + 1 backsheet = 53 files per deck
- Files are named by card title (e.g. "Alchemital Rosefire.jpg")
- Backsheet is always "Back.jpg" or "bachsheet.jpg"
- Each image ~300-500 KB JPG, ~750×1050 px native resolution
- Cards have: large title text at top, category indicator (colour stripe/symbol), subtitle/poetic text
- Backsheet: used for colour palette extraction via PIL numpy median on corners

### 7. Card Extraction Workflow (Batched Vision Analysis)

Reading 52 cards through vision calls is done in batches of 12 for efficiency:
- Batch 1: cards 1-12, Batch 2: 13-24, Batch 3: 25-36, Batch 4: 37-48, Batch 5: 49-52 + back
- From each card extract: name (large top text), category (colour/symbol), subtitle
- From backsheet extract: dominant background, border, accent colours via PIL + numpy
- ~10,000 tokens total for all 53 images (vs ~40,000+ for individual reads)

### 8. Etsy SEO Patterns

From `etsy_seo.txt` files in fertig/ decks:

**TITLE format:**
`Oracle Deck Light — 52-Card Printable Digital Oracle | Soul Light & Inner Guidance | Guidebook Included`

**DESCRIPTION structure:**
1. Emoji header: `✦ LET YOUR INNER LIGHT GUIDE THE WAY ✦`
2. Short intro paragraph
3. `✦ WHAT'S INCLUDED IN YOUR DOWNLOAD` — 7 bullet points with emojis
4. `✦ THIS IS A DIGITAL DOWNLOAD` — disclaimer
5. `✦ PRINTING RECOMMENDATIONS` — card size, paper, print services
6. `✦ PERFECT FOR` — 5 audience bullets
7. `TAGS` — 13 tags listed

**TAGS (13 max, 20 chars each):**
`oracle card deck`, `printable oracle`, `light oracle deck`, `digital oracle deck`, `soul guidance cards`, `spiritual gift`, `print and play`, `lightworker oracle`, `affirmation oracle`, `oracle guidebook`, `tarot alternative`, `witchy gift`, `spiritual awakening`

### 9. Differences from Roacle System

| Aspect | Etsy System | Roacle |
|--------|-------------|--------|
| Card count | 52+1 (53 images) | 28+5 = 33 pages |
| Card images | Real JPGs from Grok | Text-based cards + optional images |
| PDF engine | PIL + img2pdf | fpdf2 (Markdown→PDF) |
| Language | Deutsch (Etsy) | Deutsch/Englisch |
| Bundle | 5 PDFs (card-sheet format) | 6 files (Welcome + Ritual + Journal + Closing + Main) |
| Color extraction | numpy/PIL from card back | Manual selection |
| Etsy automation | browser-based draft listing | Manual listing |
| Master templates | 5 static PDFs in masterdokumente/ | Templates in templete erzeuggen/ |
| Tracking | processed_decks.xlsx | Roacle_Product_Inventory.csv |
| Theme/categories | 5 elements (Earth/Water/Fire/Air/Animal) | Gentle healing themes |

### 10. Transferable Patterns for Roacle

1. **deck_config.json** — Replace hard-coded card lists with a JSON config. Makes the generator data-driven and reusable across themes.
2. **Color palette extraction** — If card images are available, extract colours automatically from backsheet using PIL + numpy.
3. **img2pdf** — More reliable than fpdf2 for image-heavy PDFs. For text-heavy companion PDFs, fpdf2 remains appropriate.
4. **Batched vision analysis** — For any future deck with 20+ images, batch reads save 70% tokens vs individual reads.
5. **Etsy listing automation** — The browser automation pattern (skill etsy-draft-listing) can be adapted for Roacle product listings.
6. **Per-category content model** — Instead of writing per-card interpretation text, write per-category (per-element) extended text + reflection + practice. Cards of the same category share these. This dramatically reduces content volume while maintaining depth.
