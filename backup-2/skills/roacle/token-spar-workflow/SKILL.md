---
name: token-spar-workflow
title: Token-Spar-Workflow für Roacle Decks
description: >-
  Ersetzt den alten 4-Subagenten-Workflow durch einen optimierten
  2-Schritt-Prozess. Content schreibe ich direkt, Build+QA+Inventory
  in einem execute_code-Aufruf. ~80% Token-Ersparnis. Inkl. Live-Demo
  für "The Money Wound Healing Oracle" (2026-06-05).
category: roacle
---

# Token-Spar-Workflow

## Altes System (teuer) → Neues System (optimiert)

```
ALT: Jerry → Morty (50K) → Summer → Beth Vision (15K) → Jerry
     ≈ 83.000 Tokens pro Deck

NEU: Jerry schreibt 28 Karten direkt (5K) → execute_code baut+QA+Inventory
     ≈ 17.000 Tokens pro Deck (80% weniger)
```

### Token-Verbrauch (Live-Demo "Money Wound", 2026-06-05)
| Schritt | Tokens |
|---------|--------|
| Deck-Idee aus Bibliothek | **0** |
| 28 Karten + Support schreiben | ~5.000 |
| patch_generator.py (auto-patch) | **0** (lokal) |
| JSONs schreiben + build | **0** (lokal) |
| local_qa.py QA | **0** (lokal) |
| inventory-update | **0** (lokal) |
| **Total** | **~5.000 Tokens** |

## 🔴 WICHTIG: Nur v5 zählt (User-Preference, 2026-06-04)
Decks in `fertig/` mit PDFs nach altem Standard (v1-v4) gelten NICHT als fertig.
Nur Builds via `generate_deck_v5.py` oder `generate_deck_v2.py` sind gültig.
Bei der Frage "was ist fertig?" immer nachfragen ob v5-Standard gemeint ist.

## ⚠️ KRITISCH: Generator erwartet 28 Karten, grokcards hat 52
Der v5 Generator (`generate_deck_v5.py`) ist auf 28 Karten in 5 Themen ausgelegt
(theme_counts ≈ [6,5,6,5,6]). Aber Karten-Bilder in `grokcards/` haben 52+1 pro Deck.

**Entscheidung vor Build nötig:**
- Option A: Nur 28 Karten nutzen (Subset aus 52) = schneller, v5-Standard-konform
- Option B: Generator auf 52 Karten erweitern = aufwändig, aber alle Karten drin
- → Im Zweifel bei Scott klären, bevor 112 Karten Content geschrieben werden

## Workflow (validiert 2026-06-04, ergänzt 2026-06-04)

### Schritt 0: Inventory-Check (0 Tokens)
Bevor Content geschrieben wird: prüfen welche Decks tatsächlich baubar sind.

**Quellen für neue Decks:**
- `C:\Users\kevin\Desktop\etsy\Decks\grokcards/` → Roh-Kartenbilder (JPGs, 52+1 pro Deck)
- `C:\Users\kevin\Desktop\etsy\Decks\fertig/` → alte PDFs (nicht v5, nur als Ideenquelle)
- `second_brain/roacle/deck-ideen-bibliothek.md` → geplante Decks

**Vollständigkeits-Check pro deck in grokcards/:**
```bash
# Prüfen ob 52+1 JPGs vorhanden
ls -1 "/c/Users/kevin/Desktop/etsy/Decks/grokcards/<Deck>/"*.jpg | wc -l
# Sollte 53 sein (52 Front + 1 Back)
```

**Zusätzliche Ordner (meist leer/nicht relevant):**
- `outputs/` = Backup alter fertig/ Kopien
- `nicht fertig/` = Rohlinge mit Code-Dateinamen, selten nutzbar
- `masterdokumente/` = 5 PDF-Vorlagen (für alle Decks identisch)
- `tracking/` = processed_decks.xlsx

### Schritt 1: Deck-Idee holen (0 Tokens)
Aus `second_brain/roacle/deck-ideen-bibliothek.md` das nächste Planned-Deck.
Themes, Farbpalette, Zielgruppe, Theme-Counts sind dort dokumentiert.

### Schritt 2: Content schreiben (~5K Tokens)
28 Karten als JSON-Array, jedes Card-Objekt:
```python
{"id": 1, "section_idx": 0,
 "title": "The Knot in My Chest",
 "quote": "Money fear doesn't live in your bank account. It lives in your body.",
 "questions": [4 Prompt-Fragen]}
```

Ergänzend: `supplemental-content.json` mit Ritualen (Templates!), Closing-Text,
Journal-Titel (können aus Cards generiert werden via `[c["title"] for c in cards]`).

### Schritt 3: Generator ausführen (0 Tokens)

**v3 Standard-Design (Pastell):**
```bash
cd /c/Users/kevin/Desktop/Rick\\ Sanchez/anger-resentment-system
python3 generate_deck_v2.py
```

**Anger-Design (Rot/Gold, Shadow Work, Boundaries):**
```bash
cd /c/Users/kevin/Desktop/Rick\\ Sanchez/anger-resentment-system
python3 generate_deck_v5.py
```

**Kein Patchen nötig** — beide Generatoren lesen ALLE Texte aus den JSON-Dateien.
Build-Dauer: ~6 Minuten (124 Einzelseiten à 2-3 Sekunden).

Wenn `generate_deck_v2.py` nicht verfügbar ist (Legacy-Wartung):
```bash
python3 scripts/patch_generator.py --deck-name "Deck Name" --theme1 "..." ...
# Dann 20+ CEN-Hardcodings manuell fixen (siehe anger-resentment-generator skill)
python3 generate_deck.py
```

### Schritt 4: QA (0 Tokens)
```bash
cd /c/Users/kevin/Desktop/Rick\\ Sanchez/anger-resentment-system
python3 local_qa.py --path output
```

### Schritt 5: Inventory + Kopieren
```bash
python3 scripts/batch-tools.py inventory-update
cp anger-resentment-system/output/*.pdf "fertig für claude/<Deck>/PDFs/"
```

### 🔴 PITFALL: Generator-Kopie für parallele Builds
Der Generator liest/schreibt aus festen Pfaden (`anger-resentment-system/data/*.json` + `output/`).
Bei 4+ Decks parallel: Jedes Deck braucht SEINE EIGENE Generator-Kopie:
```bash
cd "/c/Users/kevin/Desktop/Rick Sanchez"
cp -r "anger-resentment-system" "anger-resentment-system-<deck-name>"
# Dann in der Kopie arbeiten
```

### 🔴 NEU: 28+52 Dual Version Build (User-Preference, 2026-06-04)
Scott will für jedes Deck **BEIDE Versionen**: 28 Karten (v5 Generator) + 52 Karten (mit JPGs aus grokcards/).

**Workflow für EIN Deck:**
1. 28 Karten Subset aus 52 Kartennamen wählen, in 5 Themen einteilen
2. `data/deck-content.json` + `data/supplemental-content.json` schreiben
3. Farben C = {...} in generate_deck_v5.py ans Deck-Thema anpassen
4. Build + QA → 6 PDFs (124 Seiten total, 0 Errors)
5. 52-Karten PDF via reportlab+PIL aus JPGs bauen (1 Karte pro A4-Seite)
6. Beide Versionen nach outputs/ kopieren

**Output-Struktur pro Deck:**
```
outputs/<Deck>/
├── 01_WelcomeGuide.pdf       (3 S)
├── 02_RitualCompanion.pdf    (6 S)
├── 03_ClosingBlessing.pdf    (2 S)
├── 04_Journal.pdf            (42 S)
├── 05_PrintGuidebook.pdf     (38 S)
├── 06_ProductV3.pdf          (33 S)
├── 52_Printable_Cards_PDF.pdf (53 S — aus JPGs)
└── deck-content.json + supplemental-content.json
```

**Timeout bei Subagent-Builds:** Ein kompletter Build (Content + Generator + 52-Karten) dauert ~7-8 Min. Bei Timeout (600s): QA manuell nachholen, 52-Karten PDF nachbauen, Output kopieren.

## Tools
| Datei | Pfad | Funktion | Tokens |
|-------|------|----------|--------|
| `generate_deck_v2.py` | `anger-resentment-system/` | **NEUER** Generator — null Hardcodings | 0 |
| `generate_deck.py` | `anger-resentment-system/` | Alter Generator (Legacy) | 0 |
| `patch_generator.py` | `scripts/` | Auto-patch für v1 (Legacy) | 0 |
| `master_build.py` | `scripts/` | JSON→Build→QA→Inventory (v1) | 0 |
| `local_qa.py` | `anger-resentment-system/` (NICHT scripts/) | PyMuPDF-QA | 0 |
| `batch-tools.py` | `scripts/` | Bulk-Operationen | 0 |
| Ideen-Bibliothek | `second_brain/roacle/` | 23 Planned Decks | 0 |

## Related: Input-Token Reduction

This skill focuses on reducing **output tokens** during deck builds (fewer LLM calls, local scripts).

### Knowledge Graph (New — see `local-agent-knowledge-graph`)
A persistent Kùzu graph DB stores all knowledge (templates, decks, colors, themes, best practices)
as Nodes + Edges. Instead of reading 22 template files to find which are lila (~200+ tokens),
one Cypher query returns the answer in ~20 tokens with a 5ms response.
**Complementary strategy** — reduces file-system I/O that would otherwise flood context.

### Self-Reflection Pipeline (existing — `agent-self-reflection`)
- **Memory-Compressor cron job** — keeps MEMORY.md <70% (~500 Tokens saved per message)
- **Snapshot Diff System** — eliminates redundant context between dream runs
- Both run at 0 tokens via `no_agent=True` cron jobs.

| Mechanism | Tokens Saved | Scope |
|-----------|-------------|-------|
| Batch-tools (fewer terminal calls) | ~60-80% per bulk op | Roacle builds only |
| Memory compression (smaller context) | ~325 Tokens/msg | All conversations |
