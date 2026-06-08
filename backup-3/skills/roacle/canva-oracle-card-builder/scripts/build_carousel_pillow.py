#!/usr/bin/env python3
"""Instagram Carousel Builder — overlay text on images with Pillow.

Usage:
  python build_carousel_pillow.py

Customize the SLIDES array for different carousels.
Output: C:\\Users\\kevin\\Desktop\\instagram-carousel\\fertig\\slide_1..5.png
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, textwrap

# ─── CONFIGURE HERE ─────────────────────────────────────────────
IN_DIR = r"C:\Users\kevin\Desktop\instagram-carousel"
OUT_DIR = r"C:\Users\kevin\Desktop\instagram-carousel\fertig"

SLIDES = [
    {"file": "01_titel.png",
     "title": "5 Zeichen, dass deine\nIntuition mit dir spricht",
     "subtitle": "Höre auf die leise Stimme deiner Seele 🌙"},
    {"file": "02_eingebungen.png",
     "title": "1. Plötzliche\nEingebungen",
     "subtitle": "Gedanken aus dem Nichts — deine innere Stimme ✨"},
    {"file": "03_traeume.png",
     "title": "2. Intensive\nTräume",
     "subtitle": "Dein Unterbewusstsein spricht zu dir 💫"},
    {"file": "04_bauchgefuehl.png",
     "title": "3. Ein starkes\nBauchgefühl",
     "subtitle": "Vertraue dem Gefühl, das du\nnicht erklären kannst 🔮"},
    {"file": "05_synchronizitaeten.png",
     "title": "4. Synchronizitäten\nim Alltag",
     "subtitle": "Das Universum flüstert dir zu 🌌\n\n💾 Speichern & folgen @vpstore"},
]
# ────────────────────────────────────────────────────────────────


def add_text(img_path, title, subtitle, out_path):
    img = Image.open(img_path).convert("RGBA")
    w, h = img.size

    # Semi-transparent gradient overlay at bottom
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for y in range(h - 500, h):
        alpha = int(180 * (1 - (h - y) / 500))
        draw.rectangle([(0, y), (w, y)], fill=(0, 0, 0, alpha))
    # Top gradient for title
    for y in range(0, 200):
        alpha = int(120 * (1 - y / 200))
        draw.rectangle([(0, y), (w, y)], fill=(0, 0, 0, alpha))

    img = Image.alpha_composite(img, overlay).convert("RGB")
    draw = ImageDraw.Draw(img)

    try:
        font_title = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 64)
        font_sub = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 36)
    except:
        font_title = font_sub = ImageFont.load_default()

    # Title (top, centered)
    lines = title.split("\n")
    y = 60
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font_title)
        draw.text(((w - (bbox[2]-bbox[0])) // 2, y), line, fill=(255, 255, 255), font=font_title)
        y += 90

    # Subtitle (bottom, centered)
    sub_lines = subtitle.split("\n")
    y = h - 60 - len(sub_lines) * 45
    for line in sub_lines:
        bbox = draw.textbbox((0, 0), line, font=font_sub)
        draw.text(((w - (bbox[2]-bbox[0])) // 2, y), line, fill=(232, 213, 245), font=font_sub)
        y += 50

    img.save(out_path, "PNG")
    return out_path


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for i, s in enumerate(SLIDES):
        in_path = os.path.join(IN_DIR, s["file"])
        out_path = os.path.join(OUT_DIR, f"slide_{i+1}.png")
        if os.path.exists(in_path):
            add_text(in_path, s["title"], s["subtitle"], out_path)
            print(f"  ✅ {os.path.basename(out_path)}")
        else:
            print(f"  ⚠ Missing: {in_path}")

if __name__ == "__main__":
    main()
