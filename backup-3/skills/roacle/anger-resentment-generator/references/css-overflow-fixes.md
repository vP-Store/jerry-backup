# CSS Overflow Fixes — Checkliste für jedes neue Deck

## Datei: `anger-resentment-system/css/anger-design-system.css`

### 1. overflow:hidden auf Page-Containern
JEDE dieser Klassen braucht `overflow: hidden;`:
```css
.welcome-page { overflow: hidden; ... }
.ritual-page { overflow: hidden; ... }
.closing-page { overflow: hidden; ... }
.journal-page { overflow: hidden; page-break-after: always; break-after: page; }
.journal-quote-page { overflow: hidden; page-break-after: always; break-after: page; }
.journal-week-page { overflow: hidden; page-break-after: always; break-after: page; }
.journal-blessing-page { overflow: hidden; page-break-after: always; break-after: page; }
.print-page { overflow: hidden; ... }
.product-card { overflow: hidden; ... }
```

### 2. @media print — page-break-after für ALLE
```css
@media print {
  body { background: white !important; }
  .welcome-page, .ritual-page, .closing-page, .journal-page,
  .journal-quote-page, .print-page, .product-card {
    margin: 0 !important; box-shadow: none !important;
  }
  .welcome-page { page-break-after: always; }
  .ritual-page { page-break-after: always; }
  .closing-page { page-break-after: always; }
  .journal-page { page-break-after: always; }
  .journal-quote-page { page-break-after: always; }
  .print-page { page-break-after: always; }
  .product-card { page-break-after: always; }
}
```

### 3. page_specs in generate_deck.py = exakte CSS min-height
| Page-Typ | CSS min-height | page_spec | 
|----------|---------------|-----------|
| welcome-page | 1123px | (794, 1123) |
| ritual-page | 877px | (620, 877) |
| closing-page | 880px | (620, 880) |
| journal-page | 1123px | (794, 1123) |
| print-page | 877px | (620, 877) |
| product-card | 830px | (560, 830) |

### 4. writing_lines in build_journal() 
Wenn Journal bei page_spec 1123px zu viele Seiten hat: writing_lines von 18 auf 14 reduzieren (Zeile 538 in generate_deck.py).

### Symptom-Tabelle
| Symptom | Ursache | Fix |
|---------|---------|-----|
| 44+ Seiten statt 42 (Journal) | Fehlendes overflow:hidden | CSS ergänzen |
| Weissraum unten auf allen Seiten | page_spec > CSS min-height | page_spec reduzieren |
| Seiten kleben zusammen | Fehlendes page-break-after | CSS + @media print ergänzen |
| Diamond-Ecken unsichtbar | CSS ::before/::after → Chromium | Explizite HTML-Elemente nutzen |
