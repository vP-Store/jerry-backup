# 52-Card A4 PDF from JPG Card Images

## Use Case
When `grokcards/` has 52 individual card JPGs (52 front + 1 Back.jpg) and you need a print-ready A4 PDF with one card per page.

## Implementation

### Prerequisites
```bash
pip install reportlab Pillow
```

### Script Pattern
```python
import os, glob
from PIL import Image
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

GROKCARDS = r"path\to\grokcards\<Deck Name>"
OUTPUT = r"path\to\outputs\<Deck Name>"
os.makedirs(OUTPUT, exist_ok=True)

card_jpgs = sorted(glob.glob(os.path.join(GROKCARDS, "*.jpg")))
card_names = sorted([
    os.path.splitext(os.path.basename(f))[0]
    for f in card_jpgs
    if os.path.basename(f).lower() != "back.jpg"
])
back_jpg = os.path.join(GROKCARDS, "Back.jpg")

w, h = A4  # 595.27 × 841.89 points
c = canvas.Canvas(os.path.join(OUTPUT, "52_Printable_Cards_PDF.pdf"), pagesize=A4)

# Title page
c.setFont("Helvetica-Bold", 24)
c.drawCentredString(w / 2, h / 2 + 50, "Deck Name")
c.setFont("Helvetica", 16)
c.drawCentredString(w / 2, h / 2, "52 Printable Cards")
c.showPage()

# One card per page
for name in card_names:
    jpg = os.path.join(GROKCARDS, f"{name}.jpg")
    if not os.path.exists(jpg):
        continue
    try:
        img = Image.open(jpg)
        # Scale to fit A4 with 10mm margins each side
        max_w = w - 20 * mm
        max_h = h - 20 * mm
        iw, ih = img.size
        scale = min(max_w / iw, max_h / ih)
        dw, dh = iw * scale, ih * scale
        x = (w - dw) / 2
        y = (h - dh) / 2
        c.drawImage(jpg, x, y, dw, dh)
    except Exception as e:
        print(f"Skipping {name}: {e}")
    c.showPage()

# Back card
if os.path.exists(back_jpg):
    img = Image.open(back_jpg)
    iw, ih = img.size
    scale = min((w - 20 * mm) / iw, (h - 20 * mm) / ih)
    c.drawImage(back_jpg, (w - iw * scale) / 2, (h - ih * scale) / 2, iw * scale, ih * scale)
    c.showPage()

c.save()
print(f"Saved: {os.path.join(OUTPUT, '52_Printable_Cards_PDF.pdf')}")
```

## File Sizes
- With ~400KB JPGs × 53 pages: ~20-25 MB PDF
- With ~2.5MB JPGs × 53 pages: ~140 MB PDF
- For Etsy listings: compress JPGs first (resize to ~1200px wide at 72dpi) to keep PDF under 20MB

## Known Issues
- Reportlab's `drawImage` embeds the full JPG data — no recompression
- Memory usage: ~500 MB for 53 high-res cards during build
- For very large JPGs (>5MB each): resize before embedding
