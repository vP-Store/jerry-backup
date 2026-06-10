---
name: affirmation-cards-builder
description: "Build 52-100 card printable affirmation decks for Etsy. Two build modes: v6 (FLUX template) and v7 (PIL + Hero-Bild als Hintergrund). English only, I AM format. 4 PDFs per deck."
version: 7.0.0
author: Hermes Agent + Scott
license: MIT
---

# Affirmation Cards Builder (v7 — Hero-Image Background, PIL-based)

## Trigger
"neues affirmationsdeck", "neue karten", "affirmation cards", "mach ein deck", "10 themen", "neue produkte", "generator".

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

## Phase 0.5: Product Concept Creation (pre-build)

Before building PDFs, create the product listing itself: hero image + affirmation texts + product description. This phase runs AFTER theme approval (Phase 0) but BEFORE folder creation (Phase 1).

### Multi-agent parallel workflow

```
[You/Jerry] → defines 10 themes, presents for approval
         ↓ approved
    ┌────┴────┐  (delegate_task, parallel)
    │         │
  Rick      Text Agent
  (images)  (affirmations)
    │         │
    └────┬────┘
         ↓
    Combine → product.md per deck
         ↓
    Beth (QA review) → fixes → done
```

### Image Generation (Rick or direct `image_generate` tool)
- Aspect ratio: `portrait` (A5 orientation, ~784×1168px)
- Style: Pastel watercolor — weich, verträumt, ätherisch
- Use `image_generate` tool (FAL backend) — faster and more reliable than Grok
- For multi-image batches, they can all be called in parallel (no rate limit)
- Download URLs to `images/hero.jpg` in each deck folder
- Target file size: **800KB–1.5MB per image** (quality check via `stat -c%s`)
- If image is under 800KB, regenerate — it means the output was too compressed

### Affirmation Text Generation (Text Agent)
- 52 unique "I am" affirmations per deck
- All English, no religious language, universally spiritual
- 5–12 words per affirmation, deeply poetic
- Zero duplicates within or across decks
- Save as `texts/affirmations.md` per deck folder

### Product Description Generation (Combine Agent)
- Create `product.md` per deck with format:
  ```markdown
  # [Deck Name] — I AM Affirmation Cards
  
  ![Hero Image](images/hero.jpg)
  
  ## Description
  [2-3 poetische Absätze — luxuriös, emotional, kaufanregend]
  
  ## What's Included
  - 52 unique I AM affirmation cards (digital download)
  - 4 PDF files ready to print on A4 paper
  - A5 individual cards + 3×3 grid layout
  - Instant download after purchase
  
  ## Sample Affirmations
  [6-8 echte Beispiele aus der affirmations.md]
  
  ## Product Details
  - Format: Digital download (PDF)
  - Language: English
  - Cards: 52 unique affirmations
  
  ## Tags
  affirmation cards, [theme], self-care, ...
  
  ---
  *This is a digital product. No physical item will be shipped.*
  ```
- CRITICAL: Sample Affirmations MUST be verbatim from that deck's `affirmations.md`

### QA Phase (Beth)
- Validate: all 3 files exist per deck (hero.jpg, affirmations.md, product.md)
- Validate: 52 "I am" affirmations per deck
- Validate: hero.jpg 800KB–1.5MB
- Validate: product.md samples match affirmations.md
- Validate: no copy-paste across decks (MD5 hash comparison)
- Generate `QA_REPORT.md` with per-deck findings
- Fix issues immediately before proceeding to Phase 1

### Multi-Deck Scaling
- 10 decks = ideal batch size
- Project root: `D:/jerrys-brain/affirmation-decks-10/`
- Subfolder pattern: `01_Theme_Name/images/`, `texts/`, `product.md`
- 8 of 10 will be perfect first-pass; plan for 2 fixes on average
- Common issues: typos in samples (patch fix), low-quality image (regenerate)

---

## v7 Build Mode (Hero-Image Background, PIL-based) — PREFERRED

**Use this mode for NEW decks.** v6 (FLUX template) is kept for backward compatibility with existing decks.

### Key difference from v6
- NO flux_clean_template.png — each card uses the deck's own `hero.jpg` as background
- NO dark overlay on the image — text is placed DIRECTLY on the hero image
- PIL/Pillow renders the card, not fpdf2 — fpdf2 is only used to collect pages into PDF
- Each deck gets a UNIQUE look based on its pastel watercolor hero image

### 🔴 HARD RULE: No dark overlay
Scott said: **"Keine dunkle Fläche in der Karte — Text direkt auf das Bild, die Karte bleibt wie sie ist."**

- NEVER add semi-transparent rectangles, rounded boxes, or any background behind text
- Text MUST go directly on the hero image
- Use text shadow (black with 40% opacity, 1-2px offset) for legibility on light backgrounds
- "I AM" in gold (#CDAF7D), body text in cream (#F5EAD6)
- Card number (#N) in gold, only with a subtle drop-shadow — NO rounded background pill

### Card Layout (pixel-based, 300 DPI, A5 = 105×150mm)

| Element | Y-position from top | Style |
|---------|-------------------|-------|
| Hero image | 0 (full card) | Skaliert auf Kartengröße (105×150mm) |
| "I AM" heading | 32mm | EB Garamond Bold 28pt, gold, shadow 1px |
| Gold divider line | 50mm | 2px line, width = "I AM" + 40px |
| Body text | 56-128mm | EB Garamond Regular, 38pt, dynamisch skaliert |
| Card number | Bottom-right, 8mm margin | EB Garamond Regular 10pt, gold, shadow |

### Build script

```
D:/jerrys-brain/affirmation-decks-10/build_decks_v7.py
```

This single script builds ALL decks. It calls:
1. `create_card_image()` — PIL: hero.jpg + text overlay → JPEG card
2. `build_individual_cards_pdf()` — fpdf2: cards → A5 PDF
3. `build_grid_pdf()` — fitz: A5 renders → A4 3×3 grid PDF
4. `build_info_pdf()` — fpdf2: Welcome + Print Guide

### Dependencies

```bash
pip install fpdf2 pymupdf pillow
```

Fonts: `EBGaramond.ttf` (Regular), `EBGaramond-Bold.ttf` — erwartet unter `D:/jerrys-brain/affirmation-decks-10/fonts/`

### Multi-deck batch build

```bash
cd D:/jerrys-brain/affirmation-decks-10 && python build_all_v7.py
```

This runs `build_deck()` for all 10 decks sequentially. Each deck produces 4 PDFs in its `pdfs/` folder.

### Source files per deck (for v7 build)

Each deck folder needs:
- `images/hero.jpg` — the hero image (card background, 800KB-1.5MB)
- `source/affirmations.md` — 52 affirmations in `- I am ...` format (parsed by `parse_affirmations()`)
- `source/welcome.md` — welcome guide markdown
- `source/print-guide.md` — print instructions markdown

### File size constraints
- Grid PDF (A4, 150dpi JPEG q90): **under 19 MB** — typically 5-10 MB for 52 cards
- A5 PDF (300 DPI): typically 23-40 MB — acceptable for the source file

See `references/v7-build-script.md` for the full build_decks_v7.py architecture and code.

---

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
