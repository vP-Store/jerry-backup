# Companion Tools

## local_qa.py (`scripts/local_qa.py`)

Ersetzt Beth's Vision-QA vollständig. 0 Tokens, PyMuPDF-basiert.

### Usage
```bash
python3 scripts/local_qa.py "Deck Name"           # Auto-Suche nach PDFs
python3 scripts/local_qa.py --path "pfad/zu/pdf"  # Direkter Pfad
```

### Prüfungen
- ✅ Seitenzahlen (Sollwerte: 3,6,2,42,38,33)
- ✅ `**`-Markdown-Leaks im PDF-Text
- ✅ Text-Overflow (Text der über Seitenrand ragt)
- ✅ Closing-Struktur (Seite 1 = Closing, Seite 2 = Thank You)
- ✅ Journal-Kohärenz (Card N/28 + Kartentitel auf gleicher Seite)
- ✅ Leere Seiten (>3 unerwartete leere Seiten)
- ✅ Merged Words ([a-z][A-Z][a-z])

### Exit-Code
`0` = bestanden, `1` = Fehler gefunden

### Ersparnis
~15.000 Tokens pro Deck vs. Vision-LLM.

---

## patch_generator.py (`scripts/patch_generator.py`)

Auto-Patch von `generate_deck.py` für neue Decks.

### Usage
```bash
python3 scripts/patch_generator.py \
  --deck-name "The ... Oracle" \
  --short "..." --subtitle "..." --tagline "..." \
  --theme1 "..." --color1 "#..." \
  --theme2 "..." --color2 "#..." \
  --theme3 "..." --color3 "#..." \
  --theme4 "..." --color4 "#..." \
  --theme5 "..." --color5 "#..."
```

### Was wird gepatcht
- DECK_NAME, DECK_SHORT, SUBTITLE, TAGLINE
- THEME_MAP (5 Theme-Namen + Slugs + Farben)
- theme_descriptions (5 Kurzbeschreibungen)
- theme_dot_colors (5 Farb-Hexcodes)

### Was wird NICHT gepatcht
- `build_journal()` (CEN-spezifische Hardcodings Zeilen 545-800)
- CSS-Fixes (overflow:hidden, page-break-after)
