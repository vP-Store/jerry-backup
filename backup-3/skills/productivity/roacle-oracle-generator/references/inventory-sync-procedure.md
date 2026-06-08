# Inventory Sync — Produkte v3 vs. XLSX

## Wann nötig
- Nachdem neue Decks in `fertig für claude/Produkte v3/` abgelegt wurden
- Wenn Inventory "Planned" zeigt obwohl das Deck bereits existiert
- Vor Morty's Research (um korrekte Referenz zu haben)

## Workflow (2026-06-04, 12 Decks korrigiert)

### 1. Produkte v3 Ordner auslesen
```python
from pathlib import Path
v3_path = Path("fertig für claude/Produkte v3")
v3_decks = {d.name.replace(" — Product v3", "") for d in v3_path.iterdir() if d.is_dir()}
```

### 2. Inventory auslesen (openpyxl)
```python
import openpyxl
wb = openpyxl.load_workbook('inventory/Roacle_Product_Inventory.xlsx')
ws = wb.active
# Rows 5-39: id+4 = row (row 5 = id 1, row 6 = id 2, ...)
```

### 3. Vergleichen und aktualisieren
- Planned + in Produkte v3 → auf "Existing (v3)" setzen
- Version v1 → v3 (v3 Standard = 33 Karten)
- Cards auf 33 setzen

### 4. CSVs aktualisieren
```python
import csv
# Path 1: C:/Users/kevin/Desktop/Roacle_Product_Inventory_COLORS.csv
# Path 2: C:/Users/kevin/Desktop/Roacle_Product_Inventory.csv
```

### 5. existing-decks.json regenerieren
```python
with open('anger-resentment-system/data/existing-decks.json', 'w') as f:
    json.dump(decks, f, indent=2)
```

## Inventory-Struktur
| Spalte | Name | Beispiel |
|--------|------|---------|
| A | # | 1-35 |
| B | Product Name | The Cycle Breaker Oracle |
| C | Theme | Generational Healing |
| D | Status | New / Existing / Planned |
| E | Version | v1 / v3 |
| F | Cards | 28 / 33 |
| G | Priority | High / Medium / Low |
| H | Notes | Kurzbeschreibung |

## Aktueller Stand (2026-06-04)
- 35 Decks gesamt
- 22 in Produkte v3 als v3 vorhanden
- 0 Planned (alle 12 korrigiert)
- 10 New (v1, noch nicht als v3 konvertiert)
- 13 Existing (v3, Decks 7-19 ohne v3-Ordner — existieren woanders)
