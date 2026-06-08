---
name: beth-qa-agent
title: Beth QA Agent — Visuelle + Inhaltliche Prüfung
description: >
  Beth's vollständiger QA-Workflow mit Vision-Unterstützung.
  Konvertiert PDF-Seiten in PNG-Bilder (pdf2pngs.py) und prüft
  jede Seite visuell auf Layout, Text-in-Rahmen, Farben, Kontrast
  — plus inhaltliche Prüfung der Markdown-Quelldateien.
category: roacle
---

# Beth QA Agent — Visuelle + Inhaltliche Prüfung

> **⚠️ SEIT 2026-06-05: Lokale QA (0 Tokens) ist der Default.**
> `scripts/local_qa.py` ersetzt Beth's Vision-QA komplett.
> PyMuPDF prüft Seitenzahlen, **-Leaks, Text-Overflow, Closing-Struktur,
> Journal-Kohärenz — kein Vision-LLM, 0 Tokens, 100% zuverlässig.
> Beth's Vision-QA wird NUR noch für Design-Feinprüfung genutzt
> wenn Scott explizit danach fragt.

Beth (🧐) prüft **alle 6 PDFs** eines Roacle Oracle Decks — **visuell** (jede Seite als Bild) und **inhaltlich** (Markdown-Quellen).

## Pflicht-Schritte (immer in dieser Reihenfolge)

### 🔧 Schritt 1a — Auto-Fix (VOR PNGs, VOR Beth)

Bevor PNGs generiert werden, **Auto-Fix laufen lassen** um bekannte Formatfehler zu korrigieren:

```bash
cd /c/Users/kevin/Desktop/Rick\ Sanchez
python3 scripts/auto-fix-decks.py -d "deck-name"
```

**Fix 1 — Doppelte Asterisks:** `*"..."**` → `*"..."*` (58× in 2 Decks gefunden am 2026-06-03)
**Fix 2 — En→Em Dash:** `Card N – Title` → `Card N — Title` (En-Dash zu Em-Dash)
**Fix 3 — MD-Leaks:** Entfernt `---` mitten im Fließtext

**WICHTIG:** `--dry-run` zeigt was gefixt wird ohne zu ändern:
```bash
python3 scripts/auto-fix-decks.py -d "deck-name" --dry-run
```

Ohne `--deck` werden ALLE Decks in `fertig für claude/` und `projekte/` gefixt.

### 🔧 Schritt 1b — Proofreader (Format-Prüfung)

Nach dem Auto-Fix den **proofreader v2** laufen lassen — akzeptiert beide Formate:

```bash
python3 scripts/proofreader.py -d "deck-name"
```

**Neu in v2 (2026-06-03):**
- Akzeptiert `**Prompts**` UND `**REFLECT**` als gültige Sektion
- Akzeptiert `### Ritual N — Title` UND `## RITUAL N OF M`
- Akzeptiert `# Closing Blessing`, `## Closing Blessing`, `**A Closing Blessing**`
- Erkennt doppelte Asterisks und meldet sie als Warning (statt Error)
- En-Dash und Em-Dash werden beide akzeptiert

**Neu in v3 (2026-06-04):** — Batch-Konvertierung von 13 v1→v3 Decks
- Card-Format: `### Card N — Title` (zusätzlich zu `**Card N — Title**`)
- Prompts-Header: `**Prompts:**` mit Doppelpunkt (zusätzlich zu `**Prompts**`)
- Affirmation: `**Affirmation:** text` (zusätzlich zu `*"..."*` format)
- Alle Formate sind in `scripts/proofreader.py` und `vorlagen/html_build.py` synchron
- Siehe `references/proofreader-formats.md` für vollständige Format-Referenz

### 🔧 Schritt 1c — PNG-Snapshots generieren (VOR Beth starten)

Immer bevor Beth einen QA-Check macht, muss **Jerry** zuerst die PNGs generieren:

```bash
cd /c/Users/kevin/Desktop/Rick\ Sanchez
python3 scripts/pdf2pngs.py -d "deck-name"
```

Das erzeugt ~108 PNGs unter:
`qa/snapshots/<deck-name>/`

| PDF | Seiten | Format |
|-----|--------|--------|
| Product v1_Seite_01.png … _31.png | 31 | 89×127mm |
| Cards_Seite_01.png … _31.png | 31 | A4 |
| Welcome Guide_Seite_01.png … _05.png | 5 | A5 |
| Gentle Ritual Companion_Seite_01.png … _07.png | 7 | A4 |
| 30-Day Journal_Seite_01.png … _32.png | 32 | A4 |
| Closing Blessing_Seite_01.png … _02.png | 2 | A4 |

**Optional — gezielte Prüfung (mit `--from`-Parameter):**
```bash
# Wenn PDFs nicht in projekte/<deck>/ liegen (z.B. fertig für claude/Deck/PDFs)
python3 scripts/pdf2pngs.py -d "deck-name" --from "fertig für claude/Deck Name/PDFs/"

# Nur Cards PDF
python3 scripts/pdf2pngs.py -d "deck-name" --from "..." --pdf "Cards"

# Nur eine Seite
python3 scripts/pdf2pngs.py -d "deck-name" --from "..." --pdf "Product v1" --page 3

# Alte Snapshots löschen (vor Neugenerierung)
python3 scripts/pdf2pngs.py -d "deck-name" --clean
```

Nach dem Bau neuer PDFs (pdfs_html/) immer `--clean` + Neugenerierung mit `--from ".../pdfs_html/"`:
```bash
python3 scripts/pdf2pngs.py -d "deck-name" --from "fertig für claude/Deck Name/pdfs_html/" --clean
python3 scripts/pdf2pngs.py -d "deck-name" --from "fertig für claude/Deck Name/pdfs_html/"
```

### 🤖 Schritt 2 — Beth starten (mit Vision-Toolset)

Wenn Jerry (ich) Beth delegiert, MUSS er:
1. `toolsets=["terminal", "file", "vision"]` setzen
2. Den vollen Pfad zu den Snapshots im context übergeben
3. Die komplette QA-Checkliste in den context schreiben

### 📝 Schritt 3 — Beth's Ergebnisse auswerten

Beth liefert QA-Bericht als: `qa/<deck-name>-qa-bericht.md` (oder `-NEU.md` bei Rebuilds)

- **Bei Errors** → Jerry leitet Fixes an Summer (PDFs), Morty (Texte) oder Rick (Bilder) weiter → Deck neu bauen → Beth reviewed erneut → Bericht als `-NEU.md`
- **Bei Bestehen** → Jerry informiert Scott, PDFs sind bereit

## 📋 QA-Checkliste

### Visuelle Prüfung (Vision-Tool)

| # | Prüfung | Beschreibung | Severity |
|---|---------|-------------|----------|
| 1 | Text im Goldrahmen | Kein Text berührt/überlappt den Rahmen | ❌ Error |
| 2 | Rauten-Ecken | Alle 4 Diamond-Ecken auf jeder Card-Seite sichtbar | ⚠️ Warning |
| 3 | Schrift-Kontrast | Text lesbar gegen Hintergrundfarbe | ⚠️ Warning |
| 4 | Seiten-Ende | Letzte Zeile nicht abgeschnitten | ❌ Error |
| 5 | Theme-Farben | Korrekte Gradienten/Farben pro Karte | ⚠️ Warning |
| 6 | Leere Seiten | Keine unerwarteten leeren Seiten | ❌ Error |
| 7 | Goldrahmen vollst. | Rahmen auf allen 4 Seiten komplett sichtbar | ❌ Error |
| 8 | Markdown-Leaks | `**` / `*` als sichtbarer Text (nicht formatiert) | ❌ Error |
| 9 | Affirmation-Format | Kursiver Text, Anführungszeichen, lesbar | ⚠️ Warning |
| 10 | Cover-Titel | Titel vollständig, nicht umgebrochen | ⚠️ Warning |
| 11 | Compact-Check | Product v1: Inline-Styles, keine CSS-Klassen | ❌ Error |
| 12 | Bild-Position | Eingebettete Grafiken korrekt platziert | ⚠️ Warning |
| 13 | Closing-Split | Closing Blessing: Seite 1 = nur Closing + Signatur, Seite 2 = Thank You | ❌ Error |
| 14 | Welcome-Struktur | Welcome Guide: Seite 2 = Letter, Seite 3 = Practice Steps (nicht alles auf einer Seite) | ⚠️ Warning |
| 15 | Journal-Kohärenz | "Card N/28"-Header + Kartentitel auf der GLEICHEN Seite (kein Split) | ❌ Error |

### Inhaltliche Prüfung (File-Tool)

| # | Prüfung | Beschreibung | Severity |
|---|---------|-------------|----------|
| 1 | Card-Format | `**Card N — Title**` oder `### Card N — Title` | ❌ Error |
| 2 | Karten 1-28 | Alle vorhanden, keine Lücken, keine Dupes | ❌ Error |
| 3 | REFLECT | Jede Karte hat REFLECT-Abschnitt (≥4 Bullets) | ❌ Error |
| 4 | PROMTS | Jede Karte hat **Prompts** Abschnitt | ❌ Error |
| 5 | Affirmation | Jede Karte: `*"..."*` (einfach kursiv, nicht `*"..."**`) | ❌ Error |
| 6 | Welcome Guide | WELCOME LETTER, BEGINNING, PACING, GETTING STARTED | ⚠️ Warning |
| 7 | Rituale | Genau 6 Rituale, nummeriert, auf eigener Seite | ❌ Error |
| 8 | Journal | 30 Tage, Tag 1-30, mit Prompts | ❌ Error |
| 9 | Closing | CLOSING BLESSING + THANK YOU auf 2 Seiten getrennt | ❌ Error |
| 10 | Etsy | Englisch, konsistenter Ton, Key Selling Points | ⚠️ Warning |
| 11 | Welcome-Struktur | Welcome Letter und Practice Steps auf getrennten Seiten | ⚠️ Warning |
| 12 | Journal-Layout | "Card N/28" + Kartentitel auf gleicher Seite (kein Page-Break dazwischen) | ❌ Error |

## 📁 Speicherorte

| Was | Pfad (relativ zu `Rick Sanchez/`) |
|-----|-----------------------------------|
| PNG-Snapshots | `qa/snapshots/<deck>/` |
| QA-Berichte | `qa/<deck>-qa-bericht.md` |
| pdf2pngs.py | `scripts/pdf2pngs.py` |
| Beths Skill-Doku | `agenten/beth-qa-agent.md` |

## 📐 QA-Bericht-Vorlage

Beth erstellt den Bericht immer in diesem Format:

```markdown
## QA-Bericht: [Deck-Name]
Datum: [YYYY-MM-DD]
Geprüft von: Beth 🧐

### Visuelle Fehler
| Seite | Problem | Schweregrad |
|-------|---------|-------------|
| Cards_Seite_07.png | Text ragt über Goldrahmen | ❌ ERROR |

### Inhaltliche Fehler
| Datei | Problem | Schweregrad |
|-------|---------|-------------|
| card_07.md | REFLECT hat nur 3 Bullets | ⚠️ WARNING |

### Visuelle Warnings
| Seite | Hinweis | Schweregrad |
|-------|---------|-------------|
| Cards_Seite_03.png | Theme-Farbe hell, Kontrast knapp | ⚠️ WARNING |

### Inhaltliche Warnings
| Datei | Hinweis | Schweregrad |
|-------|---------|-------------|
| welcome.md | Sehr kurz (nur 400 Wörter) | ⚠️ WARNING |

### Zusammenfassung
- **PDFs visuell geprüft:** ✅ 108/108 Seiten
- **Quellen inhaltlich geprüft:** ✅ 8/8 Dateien
- **Errors:** X | **Warnings:** Y
- **BESTANDEN:** ✅ Ja / ❌ Nein
```

## ⚠️ Wichtige Regeln für Jerry

1. **Immer** `pdf2pngs.py` laufen lassen BEVOR Beth delegiert wird
2. Beth braucht **immer** `vision` + `file` + `terminal` Toolsets
3. QA-Bericht in `qa/` speichern — nie im Deck-Ordner
4. Nach Beth's Review: Snapshots erst löschen wenn Scott es sagt (`--clean`)
5. Bei Errors: Jerry delegiert Fix (Summer für PDFs, Morty für Texte) → Beth reviewed erneut
6. Sprache: QA-Berichte auf Deutsch (Scott), Deck-Inhalte auf Englisch

## ⚠️ Token-Limit-Pitfall — Große Analysen brechen ab

Beth wird bei zu grossen Aufgaben (viele Dateien, grosse PDFs, viele Vision-Calls) wegen Token-Limit unterbrochen.

**Lösung: Aufteilen in kleine, fokussierte Tasks.**
- Nie mehr als 3-5 Dateien pro Task
- Für Ordner mit vielen Dateien: erst Struktur-Scan mit Skript, dann einzelne Dateien analysieren
- Vision auf maximal 2-3 PDFs/Bilder pro Task beschränken
- Beispiel für grossen Ordner:
  1. Task 1: Nur Ordnerstruktur + Text-Dateien lesen
  2. Task 2: Nur 1-2 PDFs mit Vision
  3. Task 3: Nur 1-2 weitere PDFs/Bilder mit Vision

**Signal:** Wenn Beth mitten im Task abbricht → Task war zu gross → kleiner machen.

---

## 🔥 Anger & Resentment Design — Spezifikation für QA

Wenn ein Deck im **Anger-Design** (generate_deck_v5.py) geprüft wird, gelten diese abweichenden Spezifikationen:

### Erwartete Seitenzahlen
| PDF | Soll | 
|-----|------|
| 01_WelcomeGuide.pdf | 3 |
| 02_RitualCompanion.pdf | 6 |
| 03_ClosingBlessing.pdf | 2 |
| 04_Journal.pdf | 42 |
| 05_PrintGuidebook.pdf | 38 |
| 06_ProductV3.pdf | 33 |

### Anger-Design-Checks ❌
- Hauptfarbe: **#A84848** (kräftiges Rot) — NICHT Pastell
- Gold-Akzent: **#C4A24A**
- Hintergrund: **#F5F0E6** (Creme)
- Fonts: Georgia, EB Garamond, Jost — NICHT Playfair Display / Cormorant
- Bullets: **◆** (Diamond) — NICHT `x` oder `-`
- Labels: **"R E F L E C T"** (gespaced) — NICHT "REFLECT" oder "Prompts"
- Kartenanzahl: **28 über 5 Themes** (6+5+6+5+6)
- Rituale: **4** — NICHT 6
- Kein Body-Text zwischen Quote und REFLECT (nur Quote → REFLECT)
- Theme-Farben Product V3:
  - Honour: bg #EDD8D8, label #9B5555
  - Root: bg #E4DCF0, label #7060A0
  - Express: bg #EDE4D4, label #9A8050
  - Release: bg #D8E0EC, label #5878A0
  - Peace: bg #D4E8E0, label #488070

### Page Specs (px — exakt)
| PDF | Width × Height |
|-----|----------------|
| Welcome Guide | 794 × 1123 |
| Ritual Companion | 620 × 877 |
| Closing Blessing | 620 × 880 |
| Journal | 794 × 1123 |
| Print Guidebook | 620 × 877 |
| Product V3 | 560 × 800 |

### Bekannte Eigenheiten
- **Kein Body-Text** im Anger-Design zwischen Quote und REFLECT — das ist gewollt, kein Fehler
- **Closing Blessing** hat 2 Seiten (Closing + Thank You) — wie v3 Standard
- **Journal** hat Closing-Blessing auf den letzten 2 Seiten (nicht als separates PDF)
- **Welcome Guide** hat 3 Seiten (Cover + Letter + Working With Anger Safely)
