# Template Image Analysis (PIL fallback)

When vision_analyze fails (401/API key missing), use PIL to extract template metadata.

## Dimensions & Size

```python
from PIL import Image
import os

img = Image.open(path)
print(f"{os.path.basename(path):20s} | {img.size[0]}x{img.size[1]} | {img.mode:5s} | {os.path.getsize(path)/1024:7.1f} KB")
```

## Dominant Colors

```python
from PIL import Image
from collections import Counter

def get_dominant_colors(img, n=5):
    small = img.resize((100, 100))
    pal = small.quantize(colors=n).convert('RGB')
    pixels = list(pal.getdata())
    counts = Counter(pixels)
    total = sum(counts.values())
    return [(c, round(cnt/total*100)) for c, cnt in counts.most_common(n)]

def rgb_to_hex(r, g, b):
    return f'#{r:02x}{g:02x}{b:02x}'

# Usage
img = Image.open(path)
colors = get_dominant_colors(img, 5)
for color, pct in colors:
    hex_color = rgb_to_hex(*color)
    print(f"{hex_color} {pct}%")
```

## Color Name (basic HSV)

```python
import colorsys

def describe_color(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)
    if v < 0.15: return "schwarz/dunkel"
    if v > 0.85 and s < 0.15: return "weiß/hell"
    if s < 0.2: return f"grau ({int(v*100)}%)"
    h = h * 360
    if h < 30: return "rot/orange"
    if h < 60: return "orange/gelb"
    if h < 120: return "grün"
    if h < 180: return "türkis/cyan"
    if h < 240: return "blau"
    if h < 300: return "lila/violett"
    return "pink/rot"
```

## Complete Analysis Script

```python
import os, glob
from PIL import Image
from collections import Counter
import colorsys

folder = r'C:\Users\kevin\Desktop\Rick Sanchez\Affirmation Cards\templetes'
files = sorted(glob.glob(os.path.join(folder, '*.jpg')))

for f in files:
    img = Image.open(f)
    name = os.path.basename(f)
    size_kb = os.path.getsize(f) / 1024
    
    # Dominant colors
    small = img.resize((50, 50))
    pal = small.quantize(colors=5).convert('RGB')
    pixels = list(pal.getdata())
    counts = Counter(pixels)
    total = sum(counts.values())
    top = counts.most_common(3)
    
    hexes = [f'#{c[0]:02x}{c[1]:02x}{c[2]:02x}' for c, _ in top]
    pcts = [f'{cnt/total*100:.0f}%' for _, cnt in top]
    
    print(f'{name:20s} | {img.size[0]}x{img.size[1]} | {size_kb:5.1f}KB | {" ".join(hexes)} | {" ".join(pcts)}')
```

## When to use this
- vision_analyze returns 401 (no API key configured for vision backend)
- You need to batch-analyze many images (>5) where individual vision calls would be wasteful
- You only need dimensions, file size, or dominant colors — not semantic understanding
