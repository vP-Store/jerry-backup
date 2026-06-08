# Pin Image Processing — Technische Details

## Automatisiertes Build-Script

**Pfad:** `D:\jerrys-brain\pinterest-pins\build_product_pin.py`

**Usage:** `python build_product_pin.py "The Anxiety Relief Oracle"`

Das Script erstellt den kompletten Produkt-Pin (2000x3000 PNG + pin.json) in einem Befehl.
Enthaelt den gesamten Karten-Faecher-Algorithmus. Fuer Updates einfach das Script patchen.

---

## Letterbox (Quadrat → 2:3)

**Problem:** Etsy-Produktbilder sind 2000x2000 (1:1), Pinterest braucht 2:3.

**Loesung:** Canvas erweitern statt croppen. Bild bleibt vollstaendig.

```python
from PIL import Image

im = Image.open("Produktbild_1.png")  # 2000x2000

# Dominante Farbe (Mittelwert ueber 10x10)
small = im.resize((10, 10), Image.LANCZOS)
pixels = list(small.getdata())
avg = tuple(int(sum(c[i] for c in pixels) / len(pixels)) for i in range(3))

# Canvas 2000x3000 (2:3)
canvas = Image.new("RGB", (2000, 3000), avg)

# Original zentriert bei y=500 (500px oben/unten frei)
canvas.paste(im, (0, 500))

# ALS PNG SPEICHERN — NIEMALS JPEG!
canvas.save("pin.png", format="PNG")
```

> 2000x3000 PNG, ~3-6MB — unter Pinterest-Limit von 20MB

## Karten-Faecher — Dichte 6-Reihen-Version (final)

**6 Reihen:** 3 oben + 3 unten. Karten 195px einheitliche Hoehe.
Alle Karten zufaellig aus den 29 Cards gewaehlt (random.choice, kein cycle).
Nie zwei gleiche Karten nebeneinander.

```python
random.seed(42)  # reproduzierbar, aber organisch

# Konfiguration
TOP_ROWS = [
    (125, -65,  65, 50),    # y, angle_from, angle_to, gap_px
    (260, -48,  48, 62),
    (398, -28,  28, 76),
]
BOTTOM_ROWS = [
    (2602,  28, -28, 76),
    (2740,  48, -48, 62),
    (2875,  65, -65, 50),
]

def make_card(card, h, angle):
    h = int(h)
    ratio = h / card.size[1]
    w = int(card.size[0] * ratio)
    resized = card.resize((w, h), Image.LANCZOS)
    rotated = resized.rotate(angle, expand=True,
              resample=Image.BICUBIC, fillcolor=(0,0,0,0))
    # Schatten (40/255 alpha, 2px offset)
    shadow = Image.new("RGBA", rotated.size, (0,0,0,0))
    for y in range(rotated.size[1]):
        for x in range(rotated.size[0]):
            r, g, b, a = rotated.getpixel((x, y))
            if a > 20:
                shadow.putpixel((x, y), (0, 0, 0, 40))
    return rotated, shadow

def dense_row(canvas, cards_pool, y_base, h, angle_from, angle_to, gap):
    x = random.randint(-20, 0)
    i = 0
    while x < 2050:
        t = i / 40
        angle = angle_from + (angle_to - angle_from) * min(t, 1.0)
        angle += random.uniform(-2, 2)
        y_off = random.uniform(-6, 6)
        card = random.choice(all_cards)
        rotated, shadow = make_card(card, h, angle)
        rx, ry = rotated.size
        px = int(x - rx // 2)
        py = int(y_base + y_off - ry // 2)
        canvas.paste(shadow, (px+2, py+3), shadow)
        canvas.paste(rotated, (px, py), rotated)
        x += gap
        i += 1
    return i

# Ausfuehrung
for y_base, a_from, a_to, gap in TOP_ROWS:
    dense_row(canvas, all_cards, y_base, 195, a_from, a_to, gap)
for y_base, a_from, a_to, gap in BOTTOM_ROWS:
    dense_row(canvas, all_cards, y_base, 195, a_from, a_to, gap)
```

## Dateiformat-Entscheidungen

| Situation | Format | Begruendung |
|-----------|--------|------------|
| Produkt-Pin | PNG | 2000x3000, verlustfrei, ~6MB |
| Inspiration-Pin | PNG | 784x1168 (aus Cards/) |
| Video-Pin | MP4 | Kopie aus Etsy Versions/0601.mp4 |
| Zwischenergebnisse | PNG | Keine Qualitaetsverluste |

**NIEMALS JPEG fuer Pin-Bilder.** JPEG-Artefakte bei 2000x3000 sind sichtbar und Scott hat es sofort gesehen ("super heftig verpixelt"). PNG ist Pflicht.

## Pfad-Probleme unter MSYS Bash

Pfade mit `&`, `—`, etc. brechen in Bash. Python fuer Datei-Operationen nutzen.

```python
import shutil
shutil.copy2(r"C:\pfad\mit & und —.jpg", r"C:\ziel\")
```

## Dominant Color

**Methode (Mittelwert — empfohlen):**
```python
small = im.resize((10, 10), Image.LANCZOS)
pixels = list(small.getdata())
avg = tuple(int(sum(c[i] for c in pixels) / len(pixels)) for i in range(3))
```

Bei RGBA-Bildern: `getdata()` gibt 4-Tupel zurueck. Nach Mittelwert nur [:3] nehmen.
Oder Bild vorher in RGB konvertieren: `.convert("RGB")`.
