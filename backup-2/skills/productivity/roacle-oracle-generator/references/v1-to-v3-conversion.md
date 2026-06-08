# v1 → v3 Conversion Workflow (2026-06-04)

Konvertiert bestehende v1 Orcale Decks zu v3 Decks mit der HTML/CSS Engine.
Getestet mit 13 Decks in einer Session.

## Workflow

### Schritt 1: v1 MDs prüfen
Jedes v1 Deck in `fertig für claude/<Deck>/MDs/` hat diese 6 Dateien:
- `Product v1.md` — 28 Karten (auch wenn "v1" im Namen, Inhalt ist brauchbar)
- `Welcome Guide.md`
- `Gentle Ritual Companion.md`
- `30-Day Journal.md`
- `Closing Blessing & Thank You.md`
- `Etsy Listing.txt`

### Schritt 2: HTML PDFs bauen
```bash
python3 vorlagen/html_build.py --deck "The Perfectionism Healing Oracle"
```
→ Sucht Source in `fertig für claude/<Deck>/MDs/`
→ Output nach `fertig für claude/<Deck>/pdfs_html/`
→ Generiert: Product v3.pdf, Welcome Guide.pdf, Cards.pdf, Gentle Ritual Companion.pdf, 30-Day Journal.pdf, Closing Blessing.pdf

### Schritt 3: In Produkte v3 kopieren
```bash
target="fertig für claude/Produkte v3/<Deck> — Product v3"
mkdir -p "$target"
cp "fertig für claude/<Deck>/pdfs_html/"*.pdf "$target/"
# Product v1.pdf weglassen — nur v3 PDFs
cp "fertig für claude/<Deck>/MDs/"* "$target/"
```

### Schritt 4: Inventory aktualisieren
```bash
python3 scripts/batch-tools.py inventory-update
```

## Wichtige Erkenntnisse

### html_build.py akzeptiert BEIDE Formate
- `**Card N — Title**` (v1) und `### Card N — Title` (v3) werden beide erkannt
- `1. text` (v1) und `x text` (v3) Prompts werden beide erkannt
- `## THEME NAME` (v1-caps) und `## Theme Name` (v3-mixed) werden beide erkannt
- **Keine Source-Änderung nötig** für v1→v3 Konvertierung mit html_build.py

### Batch-Build mit batch-tools.py
```bash
python3 scripts/batch-tools.py build "deck1" "deck2" "deck3" "deck4"
```
⚠️ **Bekannter Bug**: batch-tools.py prüft auf `"OK: Product v1.pdf"` statt `"OK: Product v3.pdf"`
→ Build läuft korrekt, Status-Anzeige ist falsch.

### Partielle Decks (3 Stück)
Wenn Source MDs nicht im default Pfad liegen, mit `--source`/`--output` Flags:
```bash
python3 vorlagen/html_build.py --deck "Deck Name" \
  --source "fertig für claude/Produkte v3/<Deck> — Product v3" \
  --output "fertig für claude/Produkte v3/<Deck> — Product v3"
```

### In einer Session ging's (13 Decks)
- 10 v1-only Decks → 10 v3 Decks (je ~45s Build)
- 3 partielle v3 Decks fertiggestellt (MDs+PDFs)
- Playwright + Chromium mussten einmal installiert werden (siehe html-pdf-builder skill)
- Inventory-CSV hatte keine "Planned" Einträge mehr nach dem Update
