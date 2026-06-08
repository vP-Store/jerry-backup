---
name: anger-resentment-generator
description: "Template-System für Roacle Oracle Decks im Claude-HTML-Design. Generiert 6 HTMLs + 6 PDFs aus Content-JSON. Layout-getreu, farben-konfigurierbar. DEFAULT-Builder für alle neuen Decks (seit 2026-06-04). HAT 20+ CEN-HARDCODINGS — siehe Abschnitt KRITISCH."
version: 3.4.0
---

# Anger Generator — DEFAULT Deck Builder

## 🚀 NEU: generate_deck_v5.py (Anger-Design, Stand 2026-06-05)

**Bevorzugter Generator für alle neuen v5 Decks.** 0 Hardcodings, Inline-CSS (kein externes Stylesheet), 124 Seiten (3+6+2+42+38+33), QA bestanden.

### Welcome Guide Design-Update (2026-06-05)

Die Welcome Guide Sektion (Z.128-155) wurde neu geschrieben, 1:1 nach dem Master-Design aus `anger-resentment-html/01_WelcomeGuide.html`:

| Aspekt | Alt (vorher) | Neu (jetzt) |
|--------|-------------|-------------|
| Cover | Tagline + Titel + BUtton-Look | **Eyebrow** "A H e a l i n g O r a c l e D e c k", **2-zeiliger Titel** (kein "Oracle Oracle"), Subtitle, "Welcome Guide"-Label, Brand |
| Dekoration | Keine | **Blobs** (decorative circles) auf jeder Seite |
| Seite 2 | Einfache Liste | "Welcome Letter" + 5 **Steps mit runden Badges** (grid layout, circle number + title + desc) + Closing Quote + Footer |
| Seite 3 | Inhalts-Seite | **Dekorative Divider-Seite** (nur blaugraue Blobs + Deck-Name als Footer) |
| Format | Variabel | **A4** (596×843 pts) |

**⚠️ KRITISCH: Generator löscht ALLE PDFs vor dem Bauen.**
```python
# generate_deck_v5.py, Zeile 123-124:
for f in OUT.glob("*.pdf"): f.unlink(missing_ok=True)
```
Wenn der Generator mit `OUT = ffc/<Deck>/` läuft, werden alle 6 PDFs gelöscht, DANN neu gebaut. Bei Early-Return-Patches (nur Welcome Guide bauen) werden die anderen 5 PDFs unwiederbringlich gelöscht.
**Fix:** Generator IMMER in einem TEMP-Verzeichnis laufen lassen, dann nur die gewünschte PDF ins ffc-ziel kopieren.

### Farben anpassen für Nicht-Anger-Themen
Der Generator hat `C = {...}` (Farben) hartcodiert. Für Decks die NICHT Anger/Schatten sind,
müssen die Farben vor Build angepasst werden:
```python
# Anger-Standard (Rot/Gold):
C = {"bg": "#F5F0E6", "red": "#A84848", "gold": "#C4A24A", ...}

# Mudras (Lila/Gold):
C = {"bg": "#F5F0E6", "red": "#6B4E8A", "gold": "#C4A24A", ...}

# Wildheart Nature (Grün/Braun):
C = {"bg": "#F0F0E6", "red": "#4A7C59", "gold": "#B8963E", ...}

# Lumina Veil (Pastell/Lavendel):
C = {"bg": "#F0EDF2", "red": "#7B6B99", "gold": "#C4A24A", ...}

# Golden Thorn (Bernstein/Rot — Anger-Design passt gut):
# → Anger-Farben verwenden
```

### ⚠️ 28 vs 52 Karten — Generator-Limit
Der v5 Generator ist auf **28 Karten** ausgelegt (5 Themes, ~5-6 Karten/Theme).
Wenn ein Deck 52 Karten hat (z.B. aus grokcards/), muss EINES passieren:
- **A) 28er Subset** aus 52 wählen (Standard)
- **B) Generator erweitern** auf 52 Karten (aufwändig)
→ Siehe token-spar-workflow Skill für Details.

## 🏭 Batch Conversion: v3 MDs → v5 PDFs (2026-06-05)

**Konvertiert ALLE vorhandenen v3 Produkte in einem Durchlauf in v5 Anger-Design PDFs.**

```bash
python3 /c/Users/kevin/Desktop/Rick\ Sanchez/roadmap/batch_v5_builder.py
```

Oder via Skill:
```python
from hermes_tools import terminal
terminal(
    "python3 /c/Users/kevin/Desktop/Rick\\ Sanchez/roadmap/batch_v5_builder.py",
    background=True, notify_on_complete=True, timeout=7200
)
```

### Wie es funktioniert
1. Scannt `fertig für claude/Produkte v3/` nach neuen Decks
2. **Parst die v3 Product.md**: Extrahiert 5 Themes (aus CONTENTS) + 28 Karten + Quotes + Prompts
3. **Erstellt** `deck-content.json` + `supplemental-content.json` 
4. **Patched** `generate_deck_v5.py` mit thematisch passenden Farben (25+ Farbschemata)
5. **Führt Generator aus** (Playwright → 6 PDFs, ~3 Min pro Deck)
6. **Speichert** in `Desktop/ffc/<Deck Name>/`

### ⚠️ v3 MD Parser — KERN-LOGIK (Stand 2026-06-05: Welcome-Extraktion verbessert)
```
## CONTENTS                         ← Theme-Definitionen hier
### Theme 1 — 6 Cards               ← Zeile parst Name + Card Count
*italic card list*                  ← Wird übersprungen
### Theme 2 — 5 Cards
...
---                                 ← Ende CONTENTS
# THEME NAME (H1)                   ← Karten-Sektion
### Card 1 — Title                  ← Karten-Header
*"Quote"*                           ← Zitat
Body text.
**REFLECT**                         ← Prompt-Header
- Q1, - Q2, - Q3, - Q4             ← 4 Prompts
```

**KRITISCH: Card-to-Theme Zuteilung via cumulative counts.** Theme-Namen kommen
aus der CONTENTS-Sektion. Karten werden nach den Counts aufgeteilt (6+6+5+6+5 = 28).
Die `# THEME NAME` H1-Header in den Card-Sektionen werden ignoriert.

### Output (ffc/)
Jedes Deck bekommt eigenen Ordner in `Desktop/ffc/`:
```
ffc/The Deck Name/
├── data/
│   ├── deck-content.json
│   └── supplemental-content.json
├── generate_deck_v5.py            # Farben-patcher Generator
├── 01_WelcomeGuide.pdf            # (93KB)
├── 02_RitualCompanion.pdf         # (213KB)
├── 03_ClosingBlessing.pdf         # (58KB)
├── 04_Journal.pdf                 # (1.3MB)
├── 05_PrintGuidebook.pdf          # (2.1MB)
└── 06_ProductV3.pdf               # (1.6MB)
```

### ⚠️ Known Pitfalls in Batch Conversion

**6-Theme Decks (v5 Generator Limit):** Der v5 Generator erwartet EXAKT 5 Themes.
Decks wie "The Letting Go Oracle" haben 6 Themes → Generator crasht mit KeyError.
Fix: `batch_v5_builder.py` merged automatisch die letzten 2 Themes:
```python
if len(theme_names) > 5:
    while len(theme_names) > 5:
        merged_name = theme_names[-2] + " & " + theme_names[-1]
        theme_names = theme_names[:-2] + [merged_name]
        theme_counts = theme_counts[:-2] + [merged_count]
```
Dadurch entstehen z.B. "MAKING SPACE & WELCOMING WHAT'S NEXT" (9 Cards).

**v1 vs v3 Format (Parser Detection):** Nicht alle Decks haben `Product v3.md`.
10 Decks haben `Product v1.md` mit anderem Format:
- v3: `### Card N — Title` + `## CONTENTS` Sektion + `**REFLECT**` + `- Q` bullets
- v1: `**Card N — Title**` (bold) + KEIN CONTENTS + `**Prompts**` + `1. Q` numbered
Der `batch_v5_builder.py` probiert zuerst v3 Parser, bei Misserfolg v1 Parser (via
`from v1_parser import parse_product_v1_md`). Beide parsen 28 Karten, 4 Questions.

**Background Process Timeout (SIGTERM -15):** Batch-Läufe werden oft abgebrochen
(600s Foreground-Limit). Wiederaufnahme: kill → temp files cleanup (`rm _*.pdf`)
→ `build_remaining.py` neu starten (überspringt fertige Decks automatisch).

**Script-Pfad nach Update:** Background-Prozess läuft mit alter Version.
Immer killen + neustarten nach Code-Änderungen.
```bash
# Recovery nach Abbruch:
kill <PID>                              # oder warten
rm -f /c/Users/kevin/Desktop/ffc/*/_*.pdf   # temp files
rm -rf /c/Users/kevin/Desktop/ffc/*/data     # alte JSONs  
rm -f /c/Users/kevin/Desktop/ffc/*/generate_deck_v5.py
python3 build_remaining.py              # setzt fort
```

**Windows File Locking:** Nach Batch-Abbruch können Ordner in ffc/ gelocked sein
(Device or resource busy). Das passiert wenn Python-Prozesse killed wurden während
sie Dateien in diesen Ordnern offen hatten. Workaround:
```bash
# Nicht löschbar → Inhalt überschreiben statt löschen
# build_remaining.py checkt nicht Ordner-Existenz, sondern PDF-Anzahl
# D.h. unvollständige Decks werden automatisch erkannt und neugebaut
```

**Teilweise PDF-Ausgabe:** Wenn Batch mittendrin stirbt, haben manche Decks 3-5 PDFs.
`build_remaining.py` erkennt: `< 6 v5 PDFs = incomplete → rebuild`. Kein manuelles
Löschen nötig.

### Companion Scripts in diesem Skill
- `scripts/batch_v5_builder.py` — Stub (vollständige Version: `roadmap/batch_v5_builder.py`)
- `scripts/v1_parser.py` — v1 MD Parser für batch conversion (Fallback wenn v3 Themes fehlen)
- `scripts/build_remaining.py` — Fortsetzungs-Script nach Batch-Abbruch
- `scripts/patch_generator.py` — Legacy: Inhalt in generate_deck.py patchen
- `scripts/rebuild_welcome.py` — Welcome Guide Rebuild aus v3-Quellen (roadmap/)
- `scripts/rebuild_ffc_only.py` — Welcome Guide Rebuild für ffc-only Decks (roadmap/)

### Quick Start (einzelnes Deck)
```bash
cd /c/Users/kevin/Desktop/Rick\\\\ Sanchez/anger-resentment-system
python3 generate_deck_v5.py
python3 local_qa.py --path output
```

### Generator-Architektur (v5)
Jede Seite wird als vollständiges HTML-Dokument (`<!DOCTYPE html><html><head><style>...</style></head><body>...</body></html>`) geschrieben und via Playwright gerendert. Merge via PyMuPDF (einfach, kein fallback). Keine Blank-Seiten-Filter, keine over-engineered Retry-Logik. Generator < 500 Zeilen.

### ✅ Welcome Guide Fix (2026-06-05) — Design + Parser + Rebuild

**Problem (v3.3.0):** Der v5 Generator produzierte Welcome Guides, die signifikant von der Claude-Referenz (`anger-resentment-html/01_WelcomeGuide.html`) abwichen. Siehe `references/welcome-guide-reference-comparison.md` für den Vergleichsbericht.

**Fix: generate_deck_v5.py Zeilen 128-155 komplett ersetzt** — Die Welcome Guide Sektion baut jetzt 1:1 nach dem Referenz-Design:

1. **Cover (Seite 1):** Einheitlicher Eyebrow `"A H e a l i n g O r a c l e D e c k"`, 2-zeiliger Titel (per `if "Oracle" in dname` Split, kein "Oracle Oracle"-Bug), Subtitle, "W e l c o m e G u i d e", Brand + "· Instant Digital Download". Zwei tan Blobs (420px + 340px) dekorativ.
2. **Letter + Practice (Seite 2):** `"W e l c o m e L e t t e r"` Eyebrow, Deck-spezifische Absätze aus `supplemental-content.json`, 5 Steps mit runden Badges (Grid-Layout `grid-template-columns:32px 1fr`, tan circle 26px), Closing Quote, Footer = Deck-Name. Zwei kleinere tan Blobs.
3. **Decorative Divider (Seite 3):** Zwei blaugraue Blobs (#B8C0CC, 480px + 280px), nur Footer = Deck-Name.
4. **Format:** Immer A4 (PAGE_SPECS["welcome"] = (794, 1123) → PDF 596×843 pts = A4).
5. **Alle Inline-Styles** (keine CSS-Klassen, kompatibel mit Playwright subprocess rendering).

```python
# Titel-Split (verhindert "Oracle Oracle"):
if "Oracle" in dname:
    idx = dname.index("Oracle")
    title_line1 = dname[:idx].strip()
    title_line2 = "Oracle"
else:
    words = dname.split()
    mid = len(words)//2
    title_line1 = " ".join(words[:mid])
    title_line2 = " ".join(words[mid:])
```

**Parser Fix: batch_v5_builder.py `parse_supplemental()`** — Extrahiert jetzt Welcome Content aus den v3 MDs:

1. **WELCOME LETTER Absätze:** Regex `##\s*WELCOME LETTER\s*\n(.*?)(?:\n---|\n##)` mit re.DOTALL → Absätze sammeln (keine `*`/`#`-Zeilen). Erster "Dear X," Absatz → greeting.
2. **BEGINNING YOUR PRACTICE Steps:** Regex gleicher Section-Header. Steps können sein:
   - **Bold multi-line format** (häufigster Fall): `**N. Title**` auf einer Zeile, Beschreibung in der nächsten nicht-leeren Zeile
   - **Inline format**: `**N. Title:** description` auf einer Zeile
3. **Step Parser (korrekt):** Zeilenweise mit `while i < len(lines)`. Erster Match: `re.match(r'\*{2}(\d+)[\.\)]\s*(.+?)\*{2}\s*$', line)` prüft auf bold-Titel allein → next non-empty line = desc. Zweiter Match (Fallback): `re.match(r'\*{0,2}\d+[\.\)]\s*(.+?):\s*(.+?)\*{0,2}$', line)` für Inline-Format.
4. **FINAL WORDS Closing Quote:** Regex `##\s*(?:FINAL WORDS|CLOSING|A NOTE ON)` → erste italic-Zeile (`*text*`) = quote, sonst letzte substantive Zeile.

**Rebuild Scripts (roadmap/):**
- `rebuild_welcome.py` — Rebuilt 22 Decks mit v3-Quellen: Parst Product MD + Welcome Guide MD, erzeugt temporäre JSONs, patcht Generator auf ONLY Welcome Guide, rendert via Playwright, cleanup.
- `rebuild_ffc_only.py` — Rebuilt 6 Decks ohne v3-Quellen (Emotional Neglect, Golden Thorn, Lumina Veil, Money Wound, Shadow Self, Wildheart): Verwendet anger-resentment-system/data/ für Shadow Self, generische Daten für andere.

**ONLY Welcome Guide Patch:** Generator-Kopie wird mit `_ONLY_WELCOME = True` modifiziert → `def main()` returned nach Welcome Guide Build (ca. 90s statt 3min).

**Ergebnis:** 28/28 ffc Welcome PDFs auf einheitlichem Design. 17 Decks mit deck-spezifischen Briefen (1.000-2.800 Zeichen), 11 mit generischen Texten (160-840 Zeichen — MD-Quelle zu kurz).

### 3 KERN-LESSONS (aus v3→v4→v5 Evolution)

**1. Inline-Styles sind zuverlässiger als `<style>`-Blöcke**
Jede Einzelseite muss ein VOLLSTÄNDIGES HTML-Dokument sein. Niemals Content-Fragmente ohne `<html><head><style>`. Und NIEMALS Content-Strings die bereits `<html><head>` enthalten in eine `render()`-Funktion stecken die nochmal ein volles Dokument darum baut — NESTED HTML-TAGS erzeugen stille, leere PDFs.

**Lösung:** Entweder ALLES als Inline-Style (`style="..."`) in den Content-Divs (wie Product V3), ODER `render()` macht aus jedem Content ein vollständiges Dokument (wie Journal/Guidebook). Nicht beides kombinieren.

**2. Einfach > Over-Engineered**
v4 hatte Double-Python-Retry + pypdf-fallback + blank-page-filter + debug-directories + externe CSS → alles kaputt. v5 hat einen Python-Pfad, einen merge, kein filter, keine fallbacks, inline-CSS → 124 Seiten, 0 Errors. Wenn ein Generator >500 Zeilen hat, ist er zu komplex.

**3. Keine Blank-Seiten-Filter**
`doc[i].get_text().strip()` filtert scheinbar leere Seiten — aber wenn CSS nicht lädt (nested HTMLs), sind ALLE Seiten "leer" und das PDF hat 4 statt 42 Seiten. Per-page Rendering produziert keine Blanks → kein Filter nötig. Brauchst du einen, ist dein Render-Code kaputt.

## V2: generate_deck_v2.py (v3 Standard-Design, 2026-06-05)

---

## ⚠️ LEGACY: generate_deck.py (v1 — nur für bestehende Decks)
Der alte Generator wird NUR für Wartung bestehender Decks verwendet.

### Quick Start (legacy)
```bash
cd /c/Users/kevin/Desktop/Rick\\ Sanchez/anger-resentment-system
python3 generate_deck.py                 # HTML + PDF (~3 Min)
```

BEI NEUEM DECK (v1 legacy): `scripts/patch_generator.py` laufen lassen, dann CSS-Fixes und Journal-Builder manuell patchen.

### Legacy: Für ein NEUES Deck

### 🔴 REGEL: Thematisch passende Farben
Jedes Deck bekommt eigene thematisch passende Farben in `theme_settings`. Farbpalette muss zum Thema passen.

### Schritt 1: Content-JSONs schreiben
1. `data/deck-content.json` — 28 Karten in 5 Themes, theme_settings
2. `data/supplemental-content.json` — Rituale, Closing, Journal-Titel

### Schritt 2: generator.py patchen
```bash
python3 scripts/patch_generator.py \
  --deck-name "..." --short "..." --subtitle "..." --tagline "..." \
  --theme1 "..." --color1 "#..." ...
```
**patch_generator.py patcht automatisch:** DECK_NAME, DECK_SHORT, SUBTITLE, TAGLINE, THEME_MAP (5× Name+Slug+Farbe), theme_descriptions, theme_dot_colors.

### Schritt 3: JOURNAL-BUILDER manuell fixen (MUSS!)
Die `build_journal()`-Funktion (Zeilen 536-800) hat CEN-Hardcodings:
1. **Duplicate Card 6**: Loop `supp_titles[:6]` auf `[:5]` ändern, Card 6 einzeln aus `supp_titles[5]`
2. **Theme-Namen**: Hartcodierte CEN-Namen durch `{tn[0..4]}` ersetzen (aus `deck_data["themes"]`)
3. **Card 6+7 Titel**: Hartcodierte Titel durch `{supp_titles[5]}` und `{supp_titles[6]}`
4. **writing_lines**: Ggf. von 18 auf 14 reduzieren wenn 1123px page_spec zu knapp
5. **Cover/Welcome/Print-Texte**: 20+ CEN-Strings suchen/ersetzen (siehe unten)

### Schritt 4: CSS-Fixes prüfen (MUSS!)
- `overflow: hidden` auf ALLEN Page-Containern (welcome-page, ritual-page, closing-page, journal-page, journal-quote-page, journal-week-page, journal-blessing-page, print-page, product-card)
- `page-break-after: always; break-after: page;` direkt im CSS (nicht nur @media print!)
- @media print: page-break-after für ALLE Page-Typen
- page_specs = exakte CSS min-height (sonst Weissraum)

### Schritt 5: Build + QA + Inventory
```bash
python3 generate_deck.py
python3 local_qa.py --path "output"   # local_qa.py im Hauptordner, nicht scripts/
python3 scripts/batch-tools.py inventory-update
# Kopieren:
cp output/*.pdf "fertig für claude/<Deck>/PDFs/"
cp output/*.html "fertig für claude/<Deck>/MDs/"
```

## 6 PDFs (Soll-Seitenzahlen)
| File | Format | Erwartet |
|------|--------|----------|
| 01_WelcomeGuide | A4 | 3 |
| 02_RitualCompanion | 164×265mm | 6 |
| 03_ClosingBlessing | 164×278mm | 2 |
| 04_Journal | A4 | 42 |
| 05_PrintGuidebook | 164×265mm | 38 |
| 06_ProductV3 | ~89×127mm | 33 |

## ⚠️ KRITISCH: 20+ CEN-Hardcodings in generate_deck.py

`generate_deck.py` wurde für das CEN-CEN-Deck geschrieben. `patch_generator.py` patcht nur die sichtbaren Variablen — die HTML-Templates bleiben CEN.

**Was jedes neue Deck manuell braucht:**
- Welcome Guide: "Dear One Who Learned Not to Feel" → neuer Text (~Z. 212, 505, 1076)
- Ritual Cover: "Emotional Neglect Healing Oracle" → neuer Deck-Name (~Z. 306, 486, 1061)
- Journal Cover: "Gentle Recovery Journal" → neuer Text (~Z. 491, 873)
- Print Guidebook Cover: "Anger & Resentment Release Oracle" → neuer Name (~Z. 3, 1299, 1305)
- Journal Quote 1: "The emptiness you felt was real..." → neues Zitat (~Z. 570)
- Journal Quote 2: "Feelings that were never named..." → neues Zitat (~Z. 688)
- Alle Theme-Namen in journal header bars (~Z. 549-781)
- Product V3 Welcome: "Dear One Who Learned Not to Feel" (~Z. 1076)
- HTML-Titel: "Anger & Resentment Release Oracle — Deck Generator" (~Z. 1299)

**Empfehlung für Zukunft:** Generator neu schreiben — datengetrieben, alle Texte aus JSON, kein Hardcoding.

## CRITICAL: Chromium PDF Rendering

### page_specs = exakte CSS min-height (2026-06-05)
page_specs MÜSSEN exakt den CSS min-heights entsprechen — sonst Weissraum unten:
| Datei | CSS min-height | page_spec | 
|-------|----------------|-----------|
| 01_WelcomeGuide | 1123px (A4) | (794, 1123) |
| 02_RitualCompanion | 877px | (620, 877) |
| 03_ClosingBlessing | 880px | (620, 880) |
| 04_Journal | 1123px (A4) | (794, 1123) |
| 05_PrintGuidebook | 877px | (620, 877) |
| 06_ProductV3 | 830px | (560, 830) |

### overflow:hidden — ALLE Page-Container brauchen es
Ohne `overflow: hidden` schiebt Chromium Überlauf auf Extra-PDF-Seiten. JEDE Page-Klasse braucht:
```css
.journal-page { overflow: hidden; page-break-after: always; break-after: page; }
```

### page-break-after — DIREKT im CSS, nicht nur @media print
Chromium PDF @media print wird unzuverlässig interpretiert. `page-break-after` MUSS direkt im Regel-CSS stehen:
```css
.journal-page { page-break-after: always; break-after: page; }
```
Zusätzlich im @media print: `journal-page { page-break-after: always; }`

### Weitere Fixes
- `margin={"top":"0","bottom":"0","left":"0","right":"0"}` in page.pdf() — zwingend
- @page { margin: 0; } in CSS definieren
- `.closing-body` darf KEIN display:flex haben — blockiert page-break-after
- Negative Positionierung von Blobs/Circles vermeiden — verursacht Overflow-Seiten

## Generator-Struktur
```
anger-resentment-system/
├── generate_deck.py          # Hauptgenerator (1343 Zeilen)
├── css/anger-design-system.css  # Design-System (43KB)
├── data/
│   ├── deck-content.json     # 28 Karten + 5 Themes
│   ├── supplemental-content.json  # Rituale + Closing
│   └── existing-decks.json   # 55 Decks
├── output/                   # HTMLs + PDFs
└── scripts/
    ├── patch_generator.py    # Auto-Patch generate_deck.py
    ├── batch_v5_builder.py   # > Batch-Konverter: v3/v1 MDs → v5 PDFs (siehe road)
    ├── build_remaining.py    # Fortsetzung nach Abbruch (überspringt fertige)
    ├── local_qa.py           # PyMuPDF QA (0 Tokens)
    └── batch-tools.py        # Bulk-Operationen

## Referenzen (Stand 2026-06-05)
- `references/theme-color-map.md` — 26 thematische Farbschemata für batch build
- `references/v3-to-v5-conversion-pipeline.md` — Batch conversion architecture
- `references/welcome-guide-reference-comparison.md` — Vergleichsbericht Referenz vs v5 Generator
- `references/welcome-guide-md-parsing.md` — Welcome Guide MD Extraction
- `references/disaster-recovery.md` — ffc PDF deletion incident recovery
- `scripts/build_remaining.py` — Continue-Script nach Batch-Abbruch
- `scripts/rebuild_welcome.py` — Rebuild 22 Welcome PDFs aus v3-Quellen (roadmap/)
- `scripts/rebuild_ffc_only.py` — Rebuild 6 ffc-only Welcome PDFs (roadmap/)
```
