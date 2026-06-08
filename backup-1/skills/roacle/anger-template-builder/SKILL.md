---
name: anger-template-builder
description: "Schritt-für-Schritt Anleitung für Summer, um ein neues Deck im exakten Anger & Resentment Oracle Design zu bauen. Nutzt generate_deck_v5.py — pixelgenau aus den originalen HTMLs, Seite-für-Seite, 42 Journal Seiten, Debug-HTMLs parallel, alle Texte aus JSONs, keine Hardcodings."
version: 1.1.0
related_skills: [html-pdf-builder, anger-resentment-generator]
---

# Anger Template Builder — Summer's Anleitung

## Überblick

Dieser Skill beschreibt, wie Summer ein neues Oracle Deck im **exakten Anger & Resentment Design** baut:
- Hauptfarbe: `#A84848` (Rot), Gold: `#C4A24A`, Hintergrund: `#F5F0E6` (Creme)
- Fonts: Georgia, EB Garamond, Jost
- Bullets: ◆ (Diamond)
- Labels: "R E F L E C T" (gespaced)
- 28 Karten, 5 Themes, 4 Rituale
- 6 PDFs: Welcome Guide, Ritual Companion, Closing Blessing, Journal, Print Guidebook, Product V3

Der Generator (`generate_deck_v5.py`) ist 100% datengetrieben aus den originalen Claude-HTMLs (pixelgenau) + JSONs — **kein Hardcoding von Inhalten, Seite-für-Seite Render, Debug-HTMLs in output/debug_pages/**.

## Schritt 1: Content-JSONs schreiben

**`data/deck-content.json`** — Deck-Infos + 28 Karten in 5 Themes:

```json
{
  "deck": {
    "name": "The Anger & Resentment Release",
    "short_name": "Anger & Resentment Release Oracle",
    "subtitle": "28 Cards to Free Your Heart",
    "tagline": "H O N O U R  ·  E X P R E S S  ·  R E L E A S E  ·  P E A C E",
    "brand": "vpdedigital",
    "theme_counts": [6, 5, 6, 5, 6],
    "total_cards": 28,
    "theme_dot_colors": ["#c87878", "#8070a0", "#a89050", "#6080a8", "#508878"],
    "theme_slugs": ["honour", "root", "express", "release", "peace"]
  },
  "themes": [
    {
      "name": "Honouring Your Anger",
      "slug": "honour",
      "count": 6,
      "section_description": "Validating your anger as a real and worthy signal.",
      "cards": [
        {
          "id": 1,
          "section": "Honouring Your Anger",
          "title": "Your Anger Makes Sense",
          "quote": "Anger is a response to violation...",
          "questions": [
            "What is your anger pointing to?",
            "What was violated — a value, a boundary, a trust?",
            "Is this carrying older weight?",
            "Name what was crossed as clearly as you can."
          ]
        }
      ]
    }
  ]
}
```

**`data/supplemental-content.json`** — Rituale, Closing, Welcome-Texte, Journal:

```json
{
  "welcome_guide": {
    "greeting": "Dear One Carrying Anger,",
    "letter_paragraphs": ["...", "...", "..."],
    "steps_title": "Working With Anger Safely",
    "steps": [
      {"title": "When anger arises", "desc": "..."},
      {"title": "To understand the root", "desc": "..."}
    ],
    "closing_quote": "There is no wrong way to begin."
  },
  "journal_welcome": {
    "body_paragraphs": ["...", "...", "..."]
  },
  "rituals": [
    {"id": 1, "of": 4, "title": "...", "time": "3–4 minutes",
     "quote": "...", "description": "...",
     "steps": ["...", "...", "..."]}
  ],
  "closing": {
    "greeting": "Dear Burning Heart,",
    "body_text": ["...", "..."],
    "signature": "Walking with you through the fire, vpdedigital",
    "thank_you_title": "...",
    "thank_you_text": "..."
  },
  "journal_card_titles": [
    {"title": "...", "prompt": "... für jede der 28 Karten"}
  ]
}
```

### Wichtige Regeln für JSON

| Feld | Erwartung | Beispiel |
|------|-----------|----------|
| `id` in cards | 1–28, durchgehend | 1, 2, 3… |
| `slug` in themes | `honour, root, express, release, peace` | 1:1 mit `THEME_SLUGS` im Generator |
| `theme_slugs` | Reihenfolge zu Theme 1–5 | ["honour","root","express","release","peace"] |
| `theme_dot_colors` | 5 Farben, zu Theme 1–5 | ["#c87878","#8070a0","#a89050","#6080a8","#508878"] |
| `rituals` id | 1–4, `of` = 4 | `{"id":1,"of":4,...}` |
Der Generator (`generate_deck_v5.py`) ist der sauberste: Seite-für-Seite aus originalen HTMLs (exakte Dims, Klassen, Farben, Fonts, Layouts), alle Inhalte aus JSON (inkl. neue journal_quotes/weeks/checkins), Debug-HTMLs parallel, Merge mit Fallback pypdf/fitz, Blank-Cleanup, KEIN page-break. Die 5+1 HTMLs sind QUELLE DER WAHRHEIT.

## Schritt 2: Generator ausführen

```bash
cd /c/Users/kevin/Desktop/Rick\\ Sanchez/anger-resentment-system
python generate_deck_v5.py
```

Das erzeugt 6 PDFs in `output/` (Seitenzahlen exakt aus HTML-Quellen + JSON Content):
| Datei | Seiten | Format (aus HTML CSS) |
|-------|--------|-----------------------|
| 01_WelcomeGuide.pdf | 3 | 794×1123px |
| 02_RitualCompanion.pdf | 6 | 620×877px |
| 03_ClosingBlessing.pdf | 2 | 620×880px (Closing + Thank You) |
| 04_Journal.pdf | 42 | 794×1123px (inkl. 3 Quotes + 4 Weeks + 3 Checks) |
| 05_PrintGuidebook.pdf | 38 | 620×877px |
| 06_ProductV3.pdf | 33 | 560×800px |

Zusätzlich: `output/debug_pages/*.html` für jede gerenderte Seite (pixelgenaues Debug).

## Schritt 3: QA ausführen

```bash
python3 ../scripts/local_qa.py --path "C:\Users\kevin\Desktop\Rick Sanchez\anger-resentment-system\output"
```

Prüft:
- ✅ Seitenzahlen gegen Erwartung
- ✅ Keine **-Leaks (Markdown-Bold im PDF)
- ✅ Keine leeren Seiten
- ✅ Closing-Struktur (Seite 1 = Closing, Seite 2 = Thank You)
- ✅ Journal-Kohärenz (alle 28 Karten haben Titel)
- ✅ Text-Overflow an Seitenrändern

## Schritt 4: PDFs deployen

```bash
# Kopiere in fertig für claude/ Deck-Ordner
OUTPUT="C:/Users/kevin/Desktop/Rick Sanchez/anger-resentment-system/output"
DECK_DIR="C:/Users/kevin/Desktop/Rick Sanchez/fertig für claude/<Deck-Name>"
mkdir -p "$DECK_DIR/PDFs"
cp "$OUTPUT"/*.pdf "$DECK_DIR/PDFs/"
```

## Schritt 5: Inventory updaten

```bash
python3 ../scripts/batch-tools.py inventory-update
```

## Design-Referenz: Anger & Resentment Tokens

### Farben
```
Hintergrund: #F5F0E6 / #F2EBE3 (warmes Creme)
Text:        #2E1E18 / #3b2e28 / #2A2A2A (warmes Dunkelbraun)
Rot (primary): #A84848
Gold (accent): #C4A24A
Tan (blobs): #C8B49A / #d4b5a0
Hell: #9A8C84 / #7a6258 (footer/sekundär)
```

### Fonts
```
Welcome Guide: Georgia, Times New Roman
Ritual/Closing: EB Garamond, Georgia
Print Guidebook: Jost (headings), EB Garamond (quotes)
Journal: Georgia, Times New Roman
Product V3: Georgia, Times New Roman
```

### Theme-Farben (Product V3)
```
Honouring:     bg #EDD8D8, label #9B5555
Root:          bg #E4DCF0, label #7060A0
Expressing:    bg #EDE4D4, label #9A8050
Releasing:     bg #D8E0EC, label #5878A0
Making Peace:  bg #D4E8E0, label #488070
```

### Theme-Farben (Print Guidebook)
```
Honouring:     #b85050  (--sc: #b85050)
Root:          #8a7850
Expressing:    #c08040
Releasing:     #507858
Making Peace:  #6878a8
```

### Page Specs (exakt — aus den .page/.card CSS der originalen 6 HTML-Quellen!)
```
Welcome Guide:   794×1123px (01_WelcomeGuide.html)
Ritual Companion: 620×877px (02)
Closing Blessing: 620×880px (03)
Journal:         794×1123px (04)
Print Guidebook:  620×877px (05)
Product V3:      560×800px (06)
```
Wichtig: overflow:hidden auf .page Containern, margin=0 in pdf(), keine page-break-after in Einzelseiten.
```

## Fehlerbehebung

### "Keine Seiten generiert!"
→ Prüfe ob `deck-content.json` valide ist (JSON syntax)
→ Prüfe ob `supplemental-content.json` existiert
→ Prüfe ob `css/anger-design-system.css` existiert

### "❌ ... fehlgeschlagen!"
→ Playwright installiert? Check mit:
```bash
"/c/Users/kevin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -m playwright install chromium
```

### QA findet falsche Seitenzahlen
→ Prüfe `theme_counts` in deck-content.json — Summe muss 28 sein
→ Prüfe ob alle 28 Karten in `themes[]>cards[]` sind

### PDFs haben 0 Seiten oder sind leer
→ **Nested HTML Tags:** Prüfe ob die Content-Strings in generate_deck_v5.py bereits `<html>`, `<head>`, oder `<body>`-Tags enthalten. Die `render()`-Funktion wrappt jedes Fragment in ein vollständiges HTML-Dokument — doppelte Tags erzeugen leere PDFs.
→ **Lösung:** Entweder ALLE Content-Strings als reine `<div>`-Fragmente (ohne DTD/HTML/Head), ODER Inline-Styles verwenden. Nicht mischen.

### **-Leaks im PDF
→ Normalerweise nicht möglich (keine Markdown-Parsing im v3 Generator)
→ Falls doch: Prüfe auf `**` in den JSON-Textwerten (quote, questions)

### Output zeigt "leere Seiten entfernt"
→ Normal — Playwright erzeugt manchmal Extra-Seiten. Wird automatisch bereinigt.

## Generator-Architektur (für Rick)

```
generate_deck_v5.py
├── load_data()          → deck-content.json + supplemental-content.json
├── render()             → Einzelseite via Playwright: wrappt Content in volles HTML-Dokument + <style>
├── merge()              → PyMuPDF merge aller Einzelseiten, cleanup _tmp files
│
├── build_welcome()      → 01 (3s, 794x1123) — Inline-Styles
├── build_rituals()      → 02 (6s, 620x877) — Inline-Styles
├── build_closing()      → 03 (2s, 620x880, Blessing+ThankYou) — Inline-Styles
├── build_journal()      → 04 (42s, 794x1123: cover+welcome+tracker +28c +3q +4w +3ch +bless)
├── build_guidebook()    → 05 (38s, 620x877)
├── build_product()      → 06 (33s, 560x800)
│
└── main()               → Orchestriert, rendert Seite-für-Seite, merged, cleanup _tmp + blanks, reports from build counts
```

## Wichtig: Kein Überschreiben

`generate_deck_v5.py` arbeitet parallel zu `generate_deck_v2.py` (und v4):
- Nutzt die gleichen `data/` JSONs
- Schreibt ins gleiche `output/`
- Überschreibt keine Dateien vom v2 System
- KEIN externes CSS nötig — alle Styles sind inline im Generator definiert
