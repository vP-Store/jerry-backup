# v7 Build Script Architecture — `build_decks_v7.py`

Location: `D:/jerrys-brain/affirmation-decks-10/build_decks_v7.py`

## Core concept

Single Python script that builds ALL decks. Each deck gets its own `hero.jpg` as card background. Text is placed DIRECTLY on the image (no overlay). Uses PIL/Pillow for image rendering, fpdf2 for PDF assembly, and PyMuPDF (fitz) for grid generation.

## Architecture

### `create_card_image(hero_path, affirmation_text, card_num, total, output_path, font_reg, font_bold, font_size_body)`

1. Opens `hero.jpg`, resizes to A5 card dimensions (105×150mm = 1240×1772px at 300 DPI)
2. Creates transparent overlay layer (RGBA) — kept transparent, only used for text drawing
3. Draws "I AM" heading at 32mm from top — EB Garamond Bold 28pt, gold (#CDAF7D), with 1px shadow
4. Draws gold divider line at 50mm
5. Draws body text (everything after "I AM ") centered between 56-128mm, cream (#F5EAD6)
6. Draws card number #N at bottom-right, gold with shadow — NO background pill
7. Composites overlay onto hero, saves as JPEG (quality 95)

### `build_individual_cards_pdf(affirmations, hero_path, output_path, deck_name, font_reg, font_bold)`

- For each of 52 affirmations: calls `create_card_image()` with dynamic font sizing
  - Text ≤ 30 chars: 42pt
  - Text 30-45 chars: 38pt
  - Text 45-60 chars: 34pt
  - Text > 60 chars: 32pt
- Creates temp JPEGs, inserts each into A5 fpdf2 page
- Cleans up temp files

### `build_grid_pdf(affirmations, a5_path, output_path)`

- Opens A5 PDF with PyMuPDF (fitz)
- For each A5 page, clips card area (105×150mm centered on A5 = 21.5mm left, 30mm top offset)
- Renders at 150 DPI, JPEG quality 90
- Places into A4 portrait page (3×3 grid: 12mm margin, 4mm gap)
- Cream background (#F5EAD6 at the grid level only)
- Saves with compression; if >19MB splits into parts

### `build_info_pdf(title, body_lines, output_path, deck_info)`

- fpdf2 A4 page with cream background
- Decorative gold top/bottom bars
- EB Garamond body text
- Used for Welcome_Guide.pdf and Print_Guide.pdf

## Card Dimensions (300 DPI)

| Metric | mm | pixels |
|--------|----|--------|
| Card width | 105 | 1240 |
| Card height | 150 | 1772 |
| "I AM" Y | 32 | 378 |
| Divider Y | 50 | 591 |
| Body Start Y | 56 | 661 |
| Body End Y | 128 | 1512 |

## Grid Dimensions (150 DPI)

| Metric | mm | pixels |
|--------|----|--------|
| A4 width | 210 | 1240 |
| A4 height | 297 | 1754 |
| Card cell | 59.3×89.7 | 350×530 |
| Margin | 12 | 71 |
| Gap | 4 | 24 |

## Dependencies

```
fpdf2==2.8.7
PyMuPDF==1.27.2.3
Pillow>=10.0.0
```

## Batch runner (`build_all_v7.py`)

```python
from build_decks_v7 import build_deck

DECKS = [
    ("01_Wealth_Abundance", "I AM Affirmations for Wealth & Abundance"),
    ...
]

for folder, name in DECKS:
    build_deck(os.path.join(BASE, folder), name, 52)
```
