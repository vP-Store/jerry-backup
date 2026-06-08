# v3 → v5 Batch Conversion Pipeline

## Overview

Converts existing v3 Product.md files into v5 Anger-Design PDFs.
Used to bulk-upgrade all oracle decks to the latest generator standard.

## Architecture

The `batch_v5_builder.py` script:

1. **Scans** `Produkte v3/` directory for product folders
2. **Parses** the v3 Product.md file using the CONTENTS→cards mapping (see below)
3. **Creates** `deck-content.json` + `supplemental-content.json` for the v5 generator
4. **Copies** `generate_deck_v5.py` with deck-specific colors patched into the `C = {...}` dict
5. **Runs** the generator (Playwright → 6 PDFs, ~3 min)
6. **Saves** output to `Desktop/ffc/<Deck Name>/`

## v3 Product.md Format

```
# Deck Title
## 28 Cards for Theme...
## WELCOME LETTER (skip)
## HOW TO USE THIS DECK (skip)
## CONTENTS                          ← Theme definitions here
### Theme 1 — 6 Cards
*card list in italic*
### Theme 2 — 5 Cards
...
---                                  ← End of CONTENTS
# THEME NAME (H1)                   ← Card section starts
### Card 1 — Title
*"Quote in italics"*
Body text paragraph(s).

**REFLECT**
- Question 1
- Question 2
- Question 3
- Question 4
---
### Card 2 — Title
...
```

### Critical Parsing Rules

1. **Themes come from CONTENTS section only** — `### THEME NAME — N Cards`
2. **Cards are numbered 1–28** — `### Card N — Title`
3. **Card-to-theme assignment** is by cumulative count from CONTENTS (e.g., if Theme 1 has 6 cards, cards 1–6 go to Theme 1)
4. **`*italic name lists*`** between theme lines in CONTENTS are skipped
5. **CONTENTS ends at `---`**, not at first non-### line
6. **Card sections use `# THEME NAME`** (H1, same level as deck title) — don't confuse with ## or ###

### Prompts Parser

- Header: `**REFLECT**` or `**Prompts**` or `**Gentle Prompts**` or `**Prompts:**`
- Bullets: `- text`, `x text`, `• text`, `1. text`
- Prompts end at blank line, `---`, or next card header
- Exactly 4 questions per card expected

## Theme Color Map

The `THEME_COLORS` dict in `batch_v5_builder.py` maps 25+ deck themes to
appropriate color palettes. Each palette has 10 color keys:
`bg`, `bg2`, `text`, `body`, `mid`, `light`, `red` (main accent), `gold`,
`tan`, `closing_red`.

Key mappings:
- Anger/Shadow → deep red (#A84848)
- Nature → green (#5A7B4A)
- Sacred Rest → deep blue (#5A6B8B)
- Divine Feminine → rose (#C48BA8)
- Inner Child → coral (#E07A5F)
- Sleep → navy (#3A4A6B)

## Output Structure (ffc/)

```
Desktop/ffc/
├── The Deck Name/
│   ├── data/
│   │   ├── deck-content.json       # 28 cards, 5 themes
│   │   └── supplemental-content.json # welcome, rituals, closing
│   ├── generate_deck_v5.py         # Deck-specific generator
│   ├── 01_WelcomeGuide.pdf
│   ├── 02_RitualCompanion.pdf
│   ├── 03_ClosingBlessing.pdf
│   ├── 04_Journal.pdf
│   ├── 05_PrintGuidebook.pdf
│   └── 06_ProductV3.pdf
│   └── _temp_*.html/.pdf           # Temp files (can clean up)
```

## Batch Run

```bash
cd /c/Users/kevin/Desktop/Rick\ Sanchez/roadmap
python3 batch_v5_builder.py
```

~3 min per deck. ~21 decks → ~60 min total.
Run in background: `terminal(background=True, notify_on_complete=True, timeout=7200)`

## 6-Theme Workaround

Der v5 Generator erwartet EXAKT 5 Themes (`theme_slugs: [honour, root, express, release, peace]`).
Einige Decks (z.B. "The Letting Go Oracle") haben 6+ Themes in der CONTENTS-Sektion.

**Symptom:** Generator crasht mit `KeyError` in der `gb_colors.get(slug_order[ti])` Zeile
während der PrintGuidebook-Generierung.

**Fix:** `batch_v5_builder.py` merged automatisch die letzten 2 Themes:
```python
if len(theme_names) > 5:
    while len(theme_names) > 5:
        merged_name = theme_names[-2] + " & " + theme_names[-1]
        merged_count = theme_counts[-2] + theme_counts[-1]
        theme_names = theme_names[:-2] + [merged_name]
        theme_counts = theme_counts[:-2] + [merged_count]
```

Beispiel: MAKING SPACE (5) + WELCOMING WHAT'S NEXT (4) → "MAKING SPACE & WELCOMING WHAT'S NEXT" (9)

## Background Process Handling

Batch-Läufe über 10 Min werden oft durch SIGTERM (-15) abgebrochen.

**Wiederaufnahme nach SIGTERM:**
```bash
# 1. Kill den Prozess
process(action='kill', session_id='...')
# 2. Clean up temp files in incomplete decks
rm -f /c/Users/kevin/Desktop/ffc/<Deck>/_[0-9]*.pdf
rm -rf /c/Users/kevin/Desktop/ffc/<Deck>/data/
rm -f /c/Users/kevin/Desktop/ffc/<Deck>/generate_deck_v*.py
# 3. Restart (überspringt fertige Decks automatisch)
python3 /c/Users/kevin/Desktop/Rick\\\\ Sanchez/roadmap/build_remaining.py
```

**Code-Änderungen während Batch aktiv:** Der Background-Prozess läuft mit der
Version, die beim Start geladen war. Immer killen + neustarten nach Edits.

## 🐛 v1 Parser — CRITICAL `continue` Bug (2026-06-05)

Some decks (Sleep & Dreams, Soul Purpose, Transformation, Trust After Betrayal) 
use `### Card N — Title` (H3) for card headers instead of `**Card N — Title**` (bold).

**The bug:** The H3 regex `^#{2,3}\s+(.+)` matches `### Card 1 — Title` FIRST as a 
"theme header". The skip condition `re.match(r'Card\s+\d+', theme_text, re.I)` catches 
it correctly, but the OLD `continue` statement (outside the if/elif/else) still fired,
skipping the card header check entirely.

**Result:** 0 themes, 0 cards parsed — deck silently "succeeds" with no content.

**Fix (v1_parser.py):** TWO changes required:
1. Add H3 card regex fallback: `re.match(r'^###\s+Card\s+(\d+)\s*[—–-]\s*(.+)$', stripped)`
2. Move `continue` INSIDE the `else` branch — only skip iteration for REAL themes.
   For card headers (which match H3 regex but fail the skip check), execution must
   fall through to the card regex next.

```python
# Before (BUGGY):
else:
    current_theme = theme_text
continue  # ← ALWAYS continues, even for card headers!

# After (FIXED):
else:
    current_theme = theme_text
    continue  # ← ONLY continues for real themes
# ← Falls through to card header check for ### Card N — Title
```
