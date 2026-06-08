---
name: affirmation-cards-builder
description: "Build 52-100 card printable affirmation decks for Etsy. FLUX v6 Vintage template + EB Garamond overlay. English only, I AM format. 4 PDFs per deck."
version: 6.0.0
author: Hermes Agent + Scott
license: MIT
---

# Affirmation Cards Builder (v6 — English, I AM, FLUX, A4 Portrait Grid)

## Trigger
"neues affirmationsdeck", "neue karten", "affirmation cards", "mach ein deck".

## CRITICAL: Build Order
1. A5 individual cards FIRST
2. Grid cards SECOND — renders A5 pages as images into A4 PORTRAIT 3×3 grid
3. Welcome + Print Guide LAST

Grid is NOT rendered with fpdf2. Grid imports A5 page renders as cropped card images. This ensures pixel-perfect match.

## Grid: A4 Portrait (210×297mm) — 3×3 = 9 cards per page

```python
# In build_cards_pdf():
DPI = 72  # 300 dpi = 1.27GB file, 72 dpi = 71KB
a4_w = int(210 * DPI / 25.4)  # 210mm wide
a4_h = int(297 * DPI / 25.4)  # 297mm tall
```

Card slot: 59.3 × 88.3mm. Grid fits exactly: 3×59.3 + 2×4 + 2×12 = 210mm.

### Grid rendering (pixel-perfect from A5)
```python
# DPI tradeoff: 72 = 71KB grid, 100 = 8.3MB grid (sharp), 300 = 1.27GB (too large)
DPI = 100
a4_w = int(210 * DPI / 25.4)
a4_h = int(297 * DPI / 25.4)

# JPEG compression keeps files under 19 MB limit
jpg_quality = 92  # 85-95 range. Higher = larger file but sharper

for i in range(start_idx, end_idx):
    a5_page = a5_doc[i]
    # CRITICAL: clip uses POINTS, not mm!  1pt = 1/72 inch
    mm2pt = 72 / 25.4
    card_clip = fitz.Rect(
        21.5 * mm2pt, 30 * mm2pt,           # card top-left on A5
        (21.5 + 105) * mm2pt, (30 + 150) * mm2pt  # card bottom-right
    )
    card_pix = a5_page.get_pixmap(dpi=DPI, clip=card_clip)
    img_bytes = card_pix.tobytes("jpeg", jpg_quality=jpg_quality)
    a4_page.insert_image(
        fitz.Rect(px, py, px + card_w, py + card_h),
        stream=img_bytes
    )
```

⚠️ **PITFALL: clip Rect values are in POINTS, not mm.** Passing raw mm values (21.5, 30) crops to 7.6×10.6mm instead of 105×150mm. Always convert: `mm * 72/25.4`. This was a real bug — user saw only a small border of each card.

## 🔴 CRITICAL: Talk-first-then-build (User Preference)
Scott insists on discussing architecture and creating a **plan** before any code/files are written.
**DO NOT** start building after hearing a rough idea — stop and ask: "Sollen wir erstmal drüber reden?"
Present options, trade-offs, and let him decide. Only begin implementation after explicit go-ahead.
This applies to: new decks, generator changes, template changes, new features, batch operations.
Exception: trivial fixes (typos, single-line patches) are fine to execute directly.

## Template Analysis (PIL fallback when vision_analyze fails)
When vision_analyze returns a 401/API error, use PIL to extract dimensions, file sizes, color palettes:
```python
from PIL import Image
img = Image.open(path)
img.size  # (width, height)
os.path.getsize(path) / 1024  # KB
# Get dominant colors via quantize:
small = img.resize((100, 100))
pal = small.quantize(colors=5).convert('RGB')
pixels = list(pal.getdata())
from collections import Counter
counts = Counter(pixels)
# Each color + percentage
for color, count in counts.most_common(5):
    print(f'#{color[0]:02x}{color[1]:02x}{color[2]:02x} {count/sum(counts.values())*100:.0f}%')
```

## ℹ️ templetes/ Folder Convention
Scott created `templetes/` (misspelled, intentional) at:
`C:\Users\kevin\Desktop\Rick Sanchez\Affirmation Cards\templetes/`
This holds raw JPG template candidates for upcoming decks — NOT the same as
`images/flux_clean_template.png` used by the generator.
Each JPG is 784×1168px A5 portrait. Needs to be reviewed, themed, and assigned
before use.

See `references/template-image-analysis.md` for the PIL-based analysis script.

## Workflow

### 0. Plan phase
Before any build: discuss architecture, options, template assignment, deck theme.
**Talk first, build after explicit approval.**

### 1. Create folder + copy from latest deck
```bash
DECK="100 I AM Affirmations for [Theme]"
BASE="/c/Users/kevin/Desktop/Rick Sanchez/Affirmation Cards/$DECK"
mkdir -p "$BASE/source" "$BASE/pdfs" "$BASE/images" "$BASE/qa"
SRC="/c/Users/kevin/Desktop/Rick Sanchez/Affirmation Cards/100 I AM Affirmations for Wealth & Abundance"
cp "$SRC/build_affirmation_pdfs.py" "$BASE/"
cp "$SRC/images/flux_clean_template.png" "$BASE/images/"
```

### 2. Write affirmations.md
`- "I am [affirmation]."` (lowercase OK — uppercased in code).

### 3. Patch build script
```python
patch(old="Previous Deck Name", new="New Deck Name", path="...", replace_all=true)
patch(old="52_Affirmation", new="100_Affirmation", path="...", replace_all=true)  # filenames
patch(old="Expected 52", new="Expected 100", path="...")  # warning count
```

### 4. Build
```bash
cd "$BASE" && python3 build_affirmation_pdfs.py
```

## v6 Template Constants

| Zone | Position (mm) | Content |
|------|--------------|---------|
| Gold ornament | 0-23 | Top border |
| I AM text | 38-75 | Heading (deep in template!) |
| Gold divider | 75-88 | Thin line |
| Empty space | 88-134 | Body text goes here |
| Bottom gold | 134-150 | Border |

### A5 Card placement
```python
FLUX_W = 150 * 576 / 1024  # 84.4mm
FLUX_X = MARGIN_X + (CARD_W - FLUX_W) / 2  # centered in 105mm card
pdf.image(FLUX_TEMPLATE, FLUX_X, FLUX_Y, h=CARD_H)  # ONLY h!

BODY_Y_START = 95.0   # below I AM + divider
BODY_Y_END = 130.0
```

### Body text slice
```python
if affirmation_text.startswith("I AM "):
    body = affirmation_text[4:]  # removes "I AM " (4 chars)
```

## Colors
```python
COLORS = {
    "bg": (245, 234, 214),   # warm cream
    "text": (53, 26, 15),    # dark brown #351a0f
    "border": (205, 175, 125),  # muted gold
    "shadow": (225, 210, 188),  # subtle cream
}
```

## Font
EB Garamond — Bold for heading (in FLUX template), Regular 11.5pt for body overlay.
Char width factor: 0.50. Line height: 0.55.

## File size constraints
- Max **19 MB per PDF** (user requirement)
- Max **5 PDFs total** per deck
- Grid PDF at 100dpi + JPEG q92 = ~8.3 MB for 100 cards
- Grid PDF at 72dpi + JPEG default = ~71 KB (smallest)
- A5 PDF ~1.2 MB for 100 cards (uncompressed, no JPEG needed)
- If a deck would exceed 19 MB, split into parts: `Deck_Name_Part1.pdf`, `Deck_Name_Part2.pdf`

## Output rules
- **No page numbers** on grid pages (user complaint: "muss weg")
- **No footer text** of any kind on grid cards
- Page numbers only in A5 individual cards (in the template if present)

| Cards | Grid file | A5 file |
|-------|-----------|---------|
| 52 | 52_Affirmation_Cards.pdf | 52_Affirmation_Cards_A5.pdf |
| 100 | 100_Affirmation_Cards.pdf | 100_Affirmation_Cards_A5.pdf |

## Known Pitfalls
- NEVER pass w+h to pdf.image() — stretches! Only h=CARD_H.
- v6 I AM extends to ~75mm. Body text at 95-130mm, NOT 60-120mm.
- Grid renders FROM A5 PDF, NOT with fpdf2. Build A5 first.
- Grid DPI=72. 300DPI creates 1.27GB files.
- clip= Rect uses POINTS (1/72 inch). Convert mm: `mm * 72/25.4`.
- Scott: English only, I AM format, latest FLUX template, v6 style.
- replace_all=true in one patch covers ALL deck name references.
- No German generator — removed per Scott.
