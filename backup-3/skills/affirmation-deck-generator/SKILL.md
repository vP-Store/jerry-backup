---
name: affirmation-deck-generator
description: "Automatischer Affirmation-Deck-Generator. Holt das nächste Thema aus der Master-xlsx, generiert Bild + Texte + PDFs und trägt alles nach."
version: 1.0.0
author: Jerry Smith (Hermes Agent)
---

# Affirmation Deck Generator

## Trigger
"neue affirmationen", "neues deck", "generier ein deck", "nächstes thema"

## Workflow (BEFOLGE DIESE REIHENFOLGE STRENG!)

### Phase 1: Nächstes Thema holen
Lies die xlsx: `D:\jerrys-brain\affirmation-decks-10\affirmation_decks_master.xlsx`
Suche das ERSTE 🔴 Offen (rot) Thema (Spalte D = "🔴 Offen")
Extrahiere: ID, Thema, Kategorie, SEO-Titel, SEO-Description, Tags, Kurzbeschreibung, Beispiel-Affirmation

### Phase 2: Ordner anlegen
```
D:\jerrys-brain\affirmation-decks-10\[ID]_[Thema_Kurz]/
├── images/
├── texts/
├── pdfs/
└── source/
```

### Phase 3: Bild generieren
Nutze `image_generate` (Portrait, Pastel Watercolor, passend zum Thema)
Prompt-Struktur:
"Pastel watercolor painting, [THEMA-BILD], soft dreamy lighting, ethereal atmosphere, A5 portrait orientation, premium quality, fine art print style"
Speichere als: `images/hero.jpg`

### Phase 4: 52 Affirmationen schreiben
Schreibe `texts/affirmations.md` mit 52 einzigartigen "I am..." Affirmationen auf ENGLISCH
- Jede beginnt mit "I am"
- Keine Wiederholungen
- 5-12 Wörter pro Affirmation
- Tiefgründig, poetisch, hochwertig
- Keine religiöse Sprache

### Phase 5: Product Description schreiben
Schreibe `product.md` mit:
- Titel (aus xlsx SEO-Titel)
- Bild-Referenz
- Description (2-3 poetische Absätze)
- What's Included
- Sample Affirmations (8 Stück)
- Product Details
- Tags (aus xlsx)

### Phase 5b: Etsy Pricing & Market Context
Before creating the Etsy listing, note these market facts:
- **Etsy-Marktpreis:** $4.99 (ca. EUR 4.90) fuer 52-Karten-Affirmation-Decks
- **Marktgroesse:** 68,423 Listings, 95% digital, stark gesaettigt
- **Vorteil:** Hochwertige Pastel-Watercolor-Designs heben sich von Billig-PDFs ab
- **Chance:** Deutsche Affirmation Cards als Digital-Download (kaum Konkurrenz!)
- **Empfohlener Preis pro Deck:** EUR 4.99
- **Bundle-Pricing:** 3er-Pack EUR 9.99, 5er-Pack EUR 14.99
- **Top-Themen fuer Etsy:** Self-Love, Anxiety, Money/Wealth, Badass/Sassy
- **Format:** 52 Karten im A5+A4 PDF -- exakt der Standard, den Etsy-Kaeufer erwarten

### Phase 6: source/ vorbereiten
- `source/affirmations.md` — konvertiert von `1. I am...` zu `- I am...`
- `source/welcome.md` — Willkommenstext
- `source/print-guide.md` — Druckanleitung

### Phase 7: PDFs bauen
Nutze das Build-Script `build_decks_v7.py`:
```python
import sys
sys.path.insert(0, r"D:\jerrys-brain\affirmation-decks-10")
from build_decks_v7 import build_deck
build_deck(r"D:\...\Deck_Ordner", "I AM Affirmations for [Thema]", 52)
```

WICHTIG: KEINE OVERLAY-Fläche auf den Karten! `build_decks_v7.py` hat den Overlay bereits entfernt — Text wird direkt auf das Bild gesetzt.

### Phase 8: xlsx aktualisieren
- Status → "✅ Fertig" (grün)
- Erstellungsdatum → heute
- Ordnerpfad → absoluter Pfad zum Deck-Ordner

### Phase 9: Als Batch
Wenn der User eine Anzahl sagt (z.B. "mach 5"), wiederhole Phasen 1-8 für die nächsten N offenen Themen.

## Wichtige Pfade
- xlsx: `D:\\jerrys-brain\\affirmation-decks-10\\affirmation_decks_master.xlsx`
- Build-Script: `D:\\jerrys-brain\\affirmation-decks-10\\build_decks_v7.py`
- Fonts: `D:\\jerrys-brain\\affirmation-decks-10\\fonts\\`
- Basis-Ordner: `D:\\jerrys-brain\\affirmation-decks-10\\`
- Etsy Product Master: `C:\\Users\\kevin\\Desktop\\Rick Sanchez\\Etsy Master\\vpdeDigital_Product_Master.xlsx`
- Etsy Research: `C:\\Users\\kevin\\Desktop\\Rick Sanchez\\Etsy Master\\_Research\\`

## CRITICAL: Kein Overlay
Die Karten haben KEINE dunkle Overlay-Fläche mehr! Der Text (I AM + Body) wird direkt auf das Pastel-Watercolor-Bild gesetzt. Nur leichte Schatten für Lesbarkeit. Das build_decks_v7.py ist bereits korrekt eingestellt.
