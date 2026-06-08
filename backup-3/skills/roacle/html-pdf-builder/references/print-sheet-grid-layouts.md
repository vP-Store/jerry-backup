# Print-Sheet Grid Layouts (3×3, 2×3, etc.)

Erstellt aus einem bestehenden Flipbook/Karten-Design ein druckfertiges A4-PDF mit einem **Kartenraster** (z. B. 3×3 = 9 Karten pro Seite).

## Wann?

- Du hast ein HTML-Flipbook oder einen Kartensatz (52 Karten, Affirmationen usw.)
- Der Nutzer will **Print-Sheets zum Ausschneiden** — nicht das interaktive Format
- Du brauchst ein **gerastertes Layout** statt Einzelkarten

## Workflow

### 1. Affirmationen / Kartendaten extrahieren

Aus dem Flipbook-JS: die `const affirmations = [...]` Liste kopieren.
Alternativ aus HTML-Text extrahieren (jede Karte hat `.card-text` etc.).

### 2. Miniatur-Karten-Design bauen

Jede Karte im Raster braucht eine **minimierte Version** des Original-Designs:
- Gleiche Farben, Goldrahmen, Schriftarten
- Kleinere Font-Größen (6–8pt statt 14–17pt)
- `overflow: hidden` auf jeder Karte
- Goldrahmen über `.mini-frame` als `position: absolute`

**Wichtige CSS-Erkenntnisse für Mini-Karten:**
- `::before` und `::after` für Wasserfarben-Layer und Gold-Eck-Akzente funktionieren im PDF
- `page-break-after: always` auf `.sheet`-Divs für Seitentrennung
- `@page { margin: 0; }` + `page.pdf(margin=0)` für randloses A4

### 3. CSS Grid für das Raster

```css
.grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  grid-template-rows: repeat(3, 1fr);
  gap: 3.5mm;
  flex: 1;
}
```

- `repeat(3, 1fr)` = 3×3 Raster. Für 2×3: `repeat(2, 1fr)` + `grid-template-rows: repeat(3, 1fr)`
- `gap` bestimmt den Abstand zwischen Karten (3–4 mm)
- `.sheet` bekommt `display: flex; flex-direction: column` damit `.grid` den ganzen Platz bekommt

### 4. Karten statisch generieren (Python, nicht JS)

**NIEMALS JavaScript im Browser rendern lassen** für Print-Sheets. Chromium PDF wartet nicht auf JS-Ausführung → leere Karten.

**Stattdessen:** Alle Karten im HTML vorplatzieren (statisch):
```python
for i, text in enumerate(affirmations):
    html += f'''<div class="mini-card">
      <div class="mini-frame"></div>
      <div class="mini-number">#{i+1}</div>
      <div class="mini-header">ICH BIN</div>
      <div class="mini-divider"></div>
      <div class="mini-text">{text}</div>
    </div>'''
```

### 5. Auf Seiten aufteilen

52 / 9 = 5 volle Seiten + 1 Seite mit 7 Karten:
```python
for i in range(0, len(affirmations), 9):
    chunk = affirmations[i:i+9]
    # sheet bauen...
```

6 Seiten total. Jede Seite hat einen Header mit "Seite X von Y" und Kartennummern-Bereich.

### 6. PDF rendern (Playwright)

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(f"file:///{html_path}", wait_until="networkidle")
    page.pdf(
        path=pdf_path,
        width="210mm",
        height="297mm",
        margin={"top": "0", "bottom": "0", "left": "0", "right": "0"},
        print_background=True
    )
    browser.close()
```

### 7. Google Fonts laden

```html
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:…" rel="stylesheet">
```

`wait_until="networkidle"` stellt sicher, dass Fonts geladen sind bevor das PDF gerendert wird.

## Häufige Fehler

| Problem | Ursache | Lösung |
|---------|---------|--------|
| Karten im PDF leer | JS-basiertes Rendering | Statisches HTML (alle Karten vorplatziert) |
| Extra weiße Seite am Ende | `page-break-after: always` auf letzter Seite | `:last-child { page-break-after: auto; }` |
| Karten zu klein / Text unleserlich | Falsche Font-Größen | Mini-Text 6pt, Header 7.5pt, Number 5.5pt |
| Text abgeschnitten | `overflow: hidden` blockiert | `max-height: 100%` + `line-height: 1.45` |
| Sheet-Inhalt auf 2 Seiten | Kein `overflow: hidden` | `.sheet { overflow: hidden; }` |
| Shell: nested quotes Fehler | `terminal()` mit Python -c + nested quotes | Separates `.py`-Skript schreiben statt inline |
| Chromium 3MB PDF → OK | Normale Größe für A4 mit Gradienten und Fonts | 2–4 MB sind normal |

## Beispiel aus der Praxis

**Flipbook "Ich Bin – Geburts-Affirmationen"** (52 Karten):

- Quell-HTML: interaktives Flipbook mit `affirmations[]` Array
- Ziel: 6 A4-Seiten, 3×3 Raster
- Jede Mini-Karte: Goldrahmen, "ICH BIN"-Header, goldener Teiler, Affirmation in Caps
- Ergebnis: `Ich_Bin_Geburts_Affirmationen_Printsheets_3x3.pdf` (2,98 MB)
