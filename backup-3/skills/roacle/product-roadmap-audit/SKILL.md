---
name: product-roadmap-audit
title: "Roacle Product Roadmap Audit"
description: "Scan the filesystem for all Roacle Oracle Decks, extract metadata, and build/update the comprehensive Product Roadmap xlsx (Product_Master, Version_Details, Production_Pipeline, Dashboard, Ideas_Bank)."
category: roacle
triggers:
  - "roadmap aktualisieren"
  - "inventur machen"
  - "neue produkte in roadmap eintragen"
  - "product master tracker updaten"
  - "stand aller decks prüfen"
  - "xlsx mit unseren daten befüllen"
---

# Roacle Product Roadmap Audit

## Wann verwenden?
Immer wenn Scott sagt: "Trag die Produkte in die Roadmap ein", "Aktualisier den Product Master", "Check den Stand aller Decks", oder "Neue Decks müssen in die xlsx".

## Datenquellen (in dieser Reihenfolge checken)

### 1. fertig für claude/ — Fertige Decks mit PDFs
- **`fertig für claude/Produkte v3/`** — Product v3 PDFs + Etsy Listing + MDs (23 Decks)
- **`fertig für claude/`** — Root-level Ordner mit MDs/PDFs/images (einige Decks)
- **`fertig für claude/claude hat fertig/`** — Minimalstruktur (1 Deck)
- **`fertig für claude/The Golden Thorn Oracle/`** etc. — Anger-System Decks mit 52_Printable_Cards_PDF.pdf

### 2. anger-resentment-system-*/ — Generator-Systeme
Jeder Ordner produziert ein Deck:
- `anger-resentment-system/` → The Shadow Self Healing Oracle (BASE)
- `anger-resentment-system-golden-thorn/` → The Golden Thorn Oracle
- `anger-resentment-system-lumina-veil/` → The Lumina Veil Oracle
- `anger-resentment-system-wildheart/` → The Wildheart Animal Spirit Oracle
- `anger-resentment-system-mudras/` → The Mudra Oracle

Deck-Metadaten in `data/deck-content.json`:
- `deck.name`, `deck.total_cards`, `deck.themes[].name`

### 4. ffc/ — v5-gebuildete Decks (neuester Standard, 2026-06-05)
- **`~/Desktop/ffc/`** — 27 Decks mit 6 v5 PDFs (01-06). Diese sind der Goldstandard.
- Status = "Ready / In ffc"
- Jedes Deck hat `data/deck-content.json` mit Metadaten (Themes, Cards, Tagline)
- `~/Desktop/Roacle_Product_Inventory.csv` — Ältere CSV mit 35 Produkten
- `~/Desktop/Rick Sanchez/Roacle_Product_Inventory.xlsx` — Alte xlsx (Stand 02.06.2026)

## Workflow für den Build

### Schritt 1: Filesystem scannen
```
ls "Rick Sanchez/fertig für claude/" — alle Produktordner
ls "Rick Sanchez/fertig für claude/Produkte v3/" — v3-fertige Decks
ls "Rick Sanchez/anger-resentment-system-*/data/deck-content.json" — Generator-Decks
```

### Schritt 2: Metadaten extrahieren
Pro Deck brauchst du:
- **Name** — aus Ordnername oder deck-content.json
- **Theme/Kategorie** — aus Etsy Listing Subtitle oder deck-content themes
- **Healing Focus** — aus `Product v3.md` erste Zeilen oder Etsy Listing
- **Card Count** — 28 (Standard für v1), 33 (v3 Existing)
- **Status** — "Ready" wenn PDFs in fertig für claude, "v3 Existing" wenn nur in CSV, "Planned" wenn nirgends
- **Journal Pages** — 36 (Standard), 42 (Premium), 35/38 (var.)
- **Ritual Count** — 4 (Standard), 5 (einige Premium)
- **Palette + Accent Color** — aus Thema ableiten

### Schritt 3: Produkt-Tupel-Struktur
Jedes Produkt ist ein Python-Tupel mit 18 Elementen:
```python
(pid, name, slug, theme, healing_focus, cards, status, priority, quarter,
 mini_price, core_price, premium_price, journal_pages, ritual_count,
 has_companion_cards, color_palette, accent_color, notes)
```

### Schritt 4: xlsx bauen
Das Build-Script liegt unter:
```
~/Desktop/Rick Sanchez/roadmap/build_roadmap.py
```

Es erzeugt 7 Sheets:
1. **Dashboard** — Status-Übersicht, Statistiken
2. **Product_Master** — Alle 37 Spalten pro Produkt
3. **Version_Details** — Jedes Produkt × 3 (MINI/CORE/PREMIUM)
4. **Production_Pipeline** — Nächste Schritte, Owner, Hours
5. **Ideas_Bank** — Zukünftige Ideen (aus vpdedigital-Template)
6. **File_Checklist** — Datei-Check pro Version
7. **Etsy_Listing_Template** — Wiederverwendbares Text-Template

### Schritt 5: Speichern
Output: `~/Desktop/Rick Sanchez/roadmap/Roacle_Roadmap.xlsx`

## Wichtige Konventionen

### Pricing
| Version | Price | Files | Enthält |
|---------|-------|-------|---------|
| MINI | $8.99 | 4 | Cards PDF + Welcome + Flipbook + Closing |
| CORE | $12.99 | 8 | Alles außer Journal |
## Wichtige Konventionen

### Status-Definitionen (2026-06-05)
- **Ready / In ffc** 🟢 = 6 v5 PDFs in `Desktop/ffc/<Deck>/` generiert via `batch_v5_builder.py`
- **v3 Existing** 🔵 = Alte v3-Version vorhanden, muss als v1/v5 neugebaut werden
- **Planned** 🟠 = Noch nicht gestartet

**Achtung:** "Ready" bedeutet heute NICHT mehr "PDFs in fertig für claude". Der neue
Goldstandard sind **v5 Anger-Design PDFs in ffc/**. Das `build_remaining.py` Script
prüft: `< 6 v5 PDFs in ffc/ = incomplete → rebuild`. Vertraue nicht auf alte fertig-für-claude-PDFs.

### ID-Schema
- PRD-001 bis PRD-005: von vpdedigital-Template belegt
- PRD-006 bis PRD-034: Unsere Ready/v3-Decks (fertig für claude)
- PRD-035 bis PRD-047: v3 Existing (müssen neugebaut werden)
- PRD-048 bis PRD-050: Planned

## Verwandte Skills

- **`etsy-market-research`** — Für Etsy-spezifische Produktrecherche, Pricing-Strategie, und den Etsy Product Master (Oracle Decks + Affirmation Cards + Workbooks + eBooks)
- **`etsy-draft-listing-automation`** — Für den technischen Etsy API Draft-Workflow (Token-Refresh, Listing-Erstellung)
- **`affirmation-deck-generator`** — Für den Bau von Affirmation Decks (52 Karten, A5+A4 PDFs)

## Pitfalls

⚠️ **python3 != python** — Das Hermes-Venv (`python`) hat kein openpyxl. Verwende `python3` (WindowsApps 3.14) für xlsx-Operationen.

⚠️ **Tuple-Länge beachten** — Jedes Produkt-Tupel hat EXAKT 18 Elemente. Beim Hinzufügen neuer Decks darauf achten, dass die Unpacking-Reihenfolge im Build-Script stimmt.

⚠️ **Alte xlsx ignorieren** — `Roacle_Product_Inventory.xlsx` im Rick Sanchez Root ist Stand 02.06.2026 und NICHT aktuell. Nicht als Datenquelle verwenden.

⚠️ **Keine Doppel-Einträge** — Manche Decks existieren in mehreren Quellen (z.B. "The Shadow Self Healing Oracle" = anger-resentment-system + fertig für claude). Einmal eintragen, Status "Ready".

⚠️ **Nicht mit Etsy-Master verwechseln** — Diese Roadmap ist für Roacle Oracle Decks (auf dem Dateisystem). Der Etsy Product Master (`vpdeDigital_FINAL_Master.xlsx`) ist ein separates Dokument unter `Etsy Master/` und deckt die Etsy-Listings + Affirmation Cards + Workbooks + eBooks ab.
