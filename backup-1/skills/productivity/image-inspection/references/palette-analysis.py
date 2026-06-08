"""
Batch image palette analysis — extract dominant colors, categorize by theme.

Use case: analyzing template images, comparing design variants,
checking color consistency across a batch.

Usage:
  python references/palette-analysis.py <folder> [options]

Options:
  --glob "*.jpg"    File pattern (default: *.jpg)
  --colors N        Number of palette colors (default: 5)
  --sample N        Resize sample size (default: 50)

Example:
  python palette-analysis.py "C:/path/to/templates" --glob "*.png" --colors 6

Output: formatted table with filename, hex colors + percentages, mood/theme descriptor.
"""

import os
import glob as globmod
import sys
from collections import Counter
from PIL import Image


def get_palette(img, n=5, sample=50):
    """Extract n dominant colors from an image via quantize."""
    small = img.resize((sample, sample))
    pal = small.quantize(colors=n).convert("RGB")
    pixels = list(pal.getdata())
    counts = Counter(pixels)
    total = sum(counts.values())
    return [(c, round(cnt / total * 100)) for c, cnt in counts.most_common(n)]


def describe_hue(r, g, b):
    """Basic hue name based on HSV."""
    import colorsys

    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if v < 0.15:
        return "black/dark"
    if v > 0.85 and s < 0.15:
        return "white/light"
    if s < 0.2:
        return f"gray ({int(v*100)}%)"
    h = h * 360
    if h < 30:
        return "red/orange"
    if h < 60:
        return "orange/yellow"
    if h < 120:
        return "green"
    if h < 180:
        return "teal/cyan"
    if h < 240:
        return "blue"
    if h < 300:
        return "purple/violet"
    return "pink/red"


def describe_mood(palette):
    """Categorize overall tone from dominant color."""
    main = palette[0][0]
    r, g, b = main
    brightness = (r + g + b) / 3
    if brightness < 50:
        return "dark"
    if brightness < 100:
        return "muted"
    if brightness < 180:
        return "mid"
    return "light"


def analyze_batch(folder, glob_pattern="*.jpg", n_colors=5, sample_size=50):
    """Analyze all matching images and print a summary table."""
    files = sorted(globmod.glob(os.path.join(folder, glob_pattern)))

    if not files:
        print(f"No files matching '{glob_pattern}' in {folder}")
        return

    print(f"Analyzing {len(files)} files in {folder}")
    print(f"{'File':25s} | {'Palette (hex %)':50s} | {'Tone':10s} | Size")
    print("-" * 100)

    for f in files:
        img = Image.open(f)
        name = os.path.basename(f)
        pal = get_palette(img, n_colors, sample_size)
        hexes = [f"#{c[0]:02x}{c[1]:02x}{c[2]:02x} {p}%" for c, p in pal]
        mood = describe_mood(pal)
        size_kb = os.path.getsize(f) / 1024
        print(f"{name:25s} | {' | '.join(hexes[:3]):50s} | {mood:10s} | {size_kb:.1f} KB")

    print()
    print(f"Dimensions check: all {img.size[0]}x{img.size[1]}" if all(
        Image.open(f).size == Image.open(files[0]).size for f in files
    ) else "Dimensions: VARIED — check individually!")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python palette-analysis.py <folder> [--glob *.jpg] [--colors 5]")
        sys.exit(1)

    folder = sys.argv[1]
    kwargs = {}
    for i, arg in enumerate(sys.argv[2:], start=2):
        if arg == "--glob" and i + 1 < len(sys.argv):
            kwargs["glob_pattern"] = sys.argv[i + 1]
        elif arg == "--colors" and i + 1 < len(sys.argv):
            kwargs["n_colors"] = int(sys.argv[i + 1])
        elif arg == "--sample" and i + 1 < len(sys.argv):
            kwargs["sample_size"] = int(sys.argv[i + 1])

    analyze_batch(folder, **kwargs)
