# PIL Image Processing Techniques (Product Pin Builder)

> Techniques discovered during Pinterest Pin production. 100% local with PIL/Pillow.

## 1. Letterbox (statt Crop)

**Problem:** Quadratisches Produktbild (2000x2000) muss in 2:3 (2000x3000) für Pinterest.

**Lösung:**
```python
# Dominante Farbe aus Bild extrahieren
small = bg.resize((10, 10), Image.LANCZOS)
pixels = list(small.getdata())
avg_color = tuple(int(sum(c[i] for c in pixels) / len(pixels)) for i in range(3))

# Canvas 2000x3000 mit Hintergrundfarbe
canvas = Image.new("RGB", (2000, 3000), avg_color)
# Produktbild mittig platzieren
canvas.paste(product_img, (0, 500))  # y=500 bei 2000er Höhe
```

**Nie Center-Crop!** Das schneidet Bildinhalte ab.

## 2. Schlagschatten für rotierte Karten

**Problem:** `getpixel/putpixel` pro Karte dauert ~209ms. Bei 207 Karten = 43s.

**Aktuelle (langsame) Methode:**
```python
shadow = Image.new("RGBA", rotated.size, (0,0,0,0))
for y in range(rotated.size[1]):
    for x in range(rotated.size[0]):
        r, g, b, a = rotated.getpixel((x, y))
        if a > 20:
            shadow.putpixel((x, y), (0, 0, 0, 40))
```

**Forschungsbedarf:** Schnellere Alternative gesucht. Mögliche Ansätze:
- PIL.ImageFilter.GaussianBlur auf Alpha-Matte
- numpy Array-Operationen
- `Image.composite()` mit vorgefertigter Maske

## 3. Dominante Farbe aus Karten-Set

**Bessere Alternative zur einfachen Durchschnittsfarbe:**
Die Durchschnittsfarbe aller Pixel (aktuell) tendiert zu Beige/Creme.
Besser: Häufigste Farbe (mode), oder Farbclustering für 2-3 Hauptfarben.

## 4. JPEG-Artefakte vermeiden

**Regel:** Niemals JPEG für Endprodukte speichern. JPEG erzeugt sichtbare
Block-Artefakte bei Text-Overlays und klaren Kanten. Immer PNG verlustfrei.

## 5. Batch-Performance

- Aktuell: ~42s für 9 Decks (4.7s pro Deck mit ~200 Karten)
- Engpass: Die pixelweise Schattenberechnung
- Ziel: <10s durch schnellere Schatten-Methode
