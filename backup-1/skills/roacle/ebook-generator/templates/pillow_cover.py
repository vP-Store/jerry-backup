#!/usr/bin/env python3
"""
Pillow Gradient Cover Generator — kostenlos, kein API-Call.
Erzeugt ein 1240×1754px A4-JPEG Cover-Bild mit Farbverlauf + Titel.

Usage:
    python pillow_cover.py --output cover.jpg \\
        --color1 "#2d1b4e" --color2 "#1a6b6b" \\
        --title "Your Title" --subtitle "Your Subtitle"

Farbpaletten:
    Gold/Amber/Purple      → Manifestation, Self-Love
    Navy/Silver/Moonlight   → Sleep, Letting Go
    Grün/Blau/Sanft         → Trauma Healing, Mindfulness
    Deep Purple/Teal        → Narcissistic Abuse, Codependency
    Orange/Gold/Sunset      → Morning/Evening Rituals, Self-Discovery
"""
import argparse
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

WIDTH, HEIGHT = 1240, 1754  # A4 at 150dpi


def hex_to_rgb(hex_color: str) -> tuple:
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))


def create_gradient(width, height, color1, color2):
    """Create a vertical gradient from color1 (top) to color2 (bottom)."""
    c1 = hex_to_rgb(color1)
    c2 = hex_to_rgb(color2)
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)
    for y in range(height):
        r = int(c1[0] + (c2[0] - c1[0]) * y / height)
        g = int(c1[1] + (c2[1] - c1[1]) * y / height)
        b = int(c1[2] + (c2[2] - c1[2]) * y / height)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    return img


def add_vignette(img, strength=0.3):
    """Add a dark vignette overlay to improve text readability."""
    w, h = img.size
    vignette = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(vignette)
    for x in range(w):
        for y in range(h):
            dx = (x - w / 2) / (w / 2)
            dy = (y - h / 2) / (h / 2)
            dist = (dx * dx + dy * dy) ** 0.5
            alpha = int(min(255, dist * 255 * strength))
            if alpha > 0:
                draw.point((x, y), (0, 0, 0, alpha))
    return Image.alpha_composite(img.convert("RGBA"), vignette).convert("RGB")


def find_font(name, size):
    """Try to find a font; fall back to default if missing."""
    try:
        return ImageFont.truetype(name, size)
    except (IOError, OSError):
        try:
            return ImageFont.truetype(name.replace(" ", ""), size)
        except (IOError, OSError):
            return ImageFont.load_default()


def add_text(img, title, subtitle):
    """Overlay title + subtitle text centered on the image."""
    draw = ImageDraw.Draw(img)
    w, h = img.size

    # Title font
    try:
        title_font = ImageFont.truetype("PlayfairDisplay-Regular.ttf", 72)
    except (IOError, OSError):
        title_font = ImageFont.truetype("arial.ttf", 48)

    try:
        sub_font = ImageFont.truetype("DancingScript-Regular.ttf", 36)
    except (IOError, OSError):
        sub_font = ImageFont.truetype("arial.ttf", 28)

    # Title — centered, white, with shadow
    title_bbox = draw.textbbox((0, 0), title, font=title_font)
    tx = (w - (title_bbox[2] - title_bbox[0])) / 2
    ty = h * 0.35

    # Shadow
    draw.text((tx + 2, ty + 2), title, font=title_font, fill=(0, 0, 0, 80))
    # Main text
    draw.text((tx, ty), title, font=title_font, fill=(255, 255, 255))

    # Subtitle
    if subtitle:
        sub_bbox = draw.textbbox((0, 0), subtitle, font=sub_font)
        sx = (w - (sub_bbox[2] - sub_bbox[0])) / 2
        sy = ty + (title_bbox[3] - title_bbox[1]) + 20
        draw.text((sx + 1, sy + 1), subtitle, font=sub_font, fill=(0, 0, 0, 60))
        draw.text((sx, sy), subtitle, font=sub_font, fill=(220, 220, 220))

    return img


def main():
    parser = argparse.ArgumentParser(description="Generate gradient cover image")
    parser.add_argument("--output", default="cover.jpg", help="Output filename")
    parser.add_argument("--color1", default="#2d1b4e", help="Top gradient color")
    parser.add_argument("--color2", default="#1a6b6b", help="Bottom gradient color")
    parser.add_argument("--title", default="Your Title", help="Book title")
    parser.add_argument("--subtitle", default="", help="Book subtitle")
    args = parser.parse_args()

    img = create_gradient(WIDTH, HEIGHT, args.color1, args.color2)
    img = add_vignette(img, strength=0.35)
    img = add_text(img, args.title, args.subtitle)
    img.save(args.output, "JPEG", quality=92)
    print(f"✅ Cover saved: {args.output} ({os.path.getsize(args.output) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
