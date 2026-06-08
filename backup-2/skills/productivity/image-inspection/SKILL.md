---
name: image-inspection
description: >
  Analyze images programmatically using PIL/Python when the vision tool is unavailable.
  Covers dimensions, dominant color palettes, format detection, EXIF/metadata, 
  file size, and color-theme categorization.
---

# Image Inspection (PIL-based, no vision API needed)

Use this skill when:
- `vision_analyze` fails (401 auth error, missing API key, or backend down)
- You need batch image analysis (20+ files) — PIL is faster than per-image vision calls
- You need quantitative image data (exact pixel dimensions, byte sizes, color percentages)
- You're comparing many images against a reference (templates, assets, exports)
- The user asks you to "look at" or "check" image files but vision isn't available

## Prerequisites
```bash
pip install Pillow
# Pillow is typically pre-installed in most environments
```

## Workflow

### 1. Quick Scan — Dimensions, Format, File Size
```python
from PIL import Image
import os

img = Image.open(path)
print(f"Size: {img.size[0]}x{img.size[1]}")
print(f"Mode: {img.mode}")
print(f"DPI: {img.info.get('dpi', 'not set')}")
print(f"Format: {img.format}")
print(f"File size: {os.path.getsize(path) / 1024:.1f} KB")
```

### 2. Dominant Color Palette Extraction
```python
from PIL import Image
from collections import Counter

def get_palette(img, n=6):
    small = img.resize((50, 50))  # Downscale for speed
    pal = small.quantize(colors=n).convert('RGB')
    pixels = list(pal.getdata())
    counts = Counter(pixels)
    total = sum(counts.values())
    return [(c, round(cnt/total*100)) for c, cnt in counts.most_common(n)]
```

### 3. Color Descriptors (warm/cool/dark/light)
```python
import colorsys

def describe_color(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)
    if v < 0.15: return "black/dark"
    if v > 0.85 and s < 0.15: return "white/light"
    if s < 0.2: return f"gray ({int(v*100)}%)"
    h = h * 360
    if h < 30: return "red/orange"
    if h < 60: return "orange/yellow"
    if h < 120: return "green"
    if h < 180: return "teal/cyan"
    if h < 240: return "blue"
    if h < 300: return "purple/violet"
    return "pink/red"
```

### 4. Batch Analysis (many files at once)
Loop through `glob.glob('*.jpg')` and collect all info in one script (see `references/palette-analysis.py`).

### 5. EXIF / Metadata Check
```python
img.info  # dict with exif, jfif, dpi, etc.
img.getextrema()  # min/max per RGB channel — tells you if image uses full color range
```

### 6. Compare Against Reference
Check if images match expected dimensions:
```python
expected = (576, 1024)
if img.size != expected:
    print(f"MISMATCH: {name} is {img.size}, expected {expected}")
```

## Pitfalls

- **JPG vs PNG:** JPGs lose DPI/metadata fidelity. PNGs retain more EXIF.
- **Quantize fidelity:** `Image.quantize(colors=n)` gives approximate palette. For precise dominant colors, use `getcolors()` or k-means.
- **EXIF orientation:** Some images have EXIF rotation tags. Use `img.getexif()` and check tag 0x0112 if images look rotated.
- **Large batches:** Resize to 50x50 or 100x100 before quantization to keep it fast.
- **CMYK mode:** Convert to RGB first: `img.convert('RGB')`.

## Verification
After running a batch analysis, check:
1. All images same expected dimensions? (batch consistency)
2. Color ranges are reasonable (not all black/white/garbage)?
3. File sizes correlate with complexity (no anomalous tiny files)?

## References
- `references/palette-analysis.py` — full script: batch reads, quantizes, categorizes by palette, outputs formatted table with hex colors and percentages.
