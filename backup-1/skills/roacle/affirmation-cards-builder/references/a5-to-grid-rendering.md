# A5-to-Grid Rendering (2026-06-07)

## The Problem
Grid cards (3x3 on A4, 59.3x88.3mm each) must look IDENTICAL to A5 cards (105x150mm), just scaled down. 
Initial approach: re-render with fpdf2 → looked different, text positions wrong.
Final approach: render A5 pages as images, crop to card area, embed in A4 grid.

## Key Parameters (tested and working)
- DPI: **100** (sweet spot between sharpness and file size)
  - 72 dpi = 71 KB grid (tiny but slightly soft)
  - 100 dpi = 8.3 MB grid (sharp, under 19 MB) ← winner
  - 300 dpi = 1.27 GB grid (unusable)
- JPEG quality: **92** (range 85-95, higher = sharper but larger)

## The Clip Rect Bug (CRITICAL)
```python
# WRONG — values treated as POINTS (1/72 inch), not mm
card_clip = fitz.Rect(21.5, 30, 126.5, 180)
# Crops to 7.6x10.6mm instead of 105x150mm

# CORRECT — convert mm to points
mm2pt = 72 / 25.4
card_clip = fitz.Rect(
    21.5 * mm2pt, 30 * mm2pt,
    (21.5 + 105) * mm2pt, (30 + 150) * mm2pt
)
```

## Code Template
```python
import fitz

a5_doc = fitz.open("...A5.pdf")
output_doc = fitz.open()

DPI = 100
jpg_quality = 92
mm2pt = 72 / 25.4

a4_w = int(210 * DPI / 25.4)  # A4 portrait
a4_h = int(297 * DPI / 25.4)

card_w = int(59.3 * DPI / 25.4)
card_h = int(88.3 * DPI / 25.4)

for page_num in range(num_pages):
    a4_page = output_doc.new_page(width=a4_w, height=a4_h)
    
    for i in range(start, end):
        px = margin + col * (card_w + gap)
        py = margin + row * (card_h + gap)
        
        a5_page = a5_doc[i]
        card_clip = fitz.Rect(21.5*mm2pt, 30*mm2pt, 126.5*mm2pt, 180*mm2pt)
        card_pix = a5_page.get_pixmap(dpi=DPI, clip=card_clip)
        img_bytes = card_pix.tobytes("jpeg", jpg_quality=jpg_quality)
        
        a4_page.insert_image(
            fitz.Rect(px, py, px + card_w, py + card_h),
            stream=img_bytes
        )

output_doc.save("grid.pdf")
```

## File Size Reference (100 cards)
| DPI | JPEG Quality | Grid PDF Size | Notes |
|-----|-------------|---------------|-------|
| 72 | default | 71 KB | Too soft |
| 100 | 92 | 8.3 MB | Sharp, under 19 MB ✅ |
| 150 | 92 | ~28 MB | Over limit ❌ |
| 300 | N/A | 1.27 GB | Unusable ❌ |

## Order of Operations
1. Build A5 PDF first (fpdf2: FLUX template + body overlay)
2. Build Grid PDF second (fitz: render A5 pages, crop, embed)
3. Welcome + Print Guide last (fpdf2)

No page numbers or footers on grid pages.
