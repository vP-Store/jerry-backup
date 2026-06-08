---
name: v5-batch-builder
description: "Batch-konvertiert v3 und v1 Product.md Dateien in v5 Anger-Design PDFs. Parst 28 Karten, 5 Themes, erstellt deck-content.json + supplemental-content.json, führt generate_deck_v5.py aus."
version: 1.0.0
author: Jerry (Hermes Agent)
---

# V5 Batch Builder

## Wann verwenden
Wenn Scott sagt: "mache alle auf unsere neuste version" oder "baue alle Decks neu".

## Standorte
- **Builder-Script**: `C:\Users\kevin\Desktop\Rick Sanchez\roadmap\batch_v5_builder.py`
- **ffc-Zielordner**: `C:\Users\kevin\Desktop\ffc\`
- **Generator-Vorlage**: `C:\Users\kevin\Desktop\Rick Sanchez\anger-resentment-system\generate_deck_v5.py`
- **CSS**: `C:\Users\kevin\Desktop\Rick Sanchez\anger-resentment-system\css\anger-design-system.css`
- **Hermes Python**: `C:\Users\kevin\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe`
- **Produktquellen**: `C:\Users\kevin\Desktop\Rick Sanchez\fertig für claude\Produkte v3\`

## Verwendung
```bash
cd "/c/Users/kevin/Desktop/Rick Sanchez/roadmap"
python3 build_remaining.py   # Baut nur fehlende/unvollständige Decks
# ODER für ein einzelnes Deck:
python3 -c "
from batch_v5_builder import build_product
from pathlib import Path
v3 = Path(r'C:\Users\kevin\Desktop\Rick Sanchez\fertig für claude\Produkte v3\Deck Name — Product v3')
build_product('Deck Name', v3)
"
```

## Wie es funktioniert
1. **v3 Parser**: Liest `## CONTENTS` Sektion für Theme-Namen und `### Card N — Title` für Karten
2. **v1 Parser**: Liest `## THEME NAME` für Themes, `**Card N**` oder `### Card N` für Karten
3. **6+ Theme Merge**: Falls >5 Themes, werden die letzten zwei automatisch gemerged
4. **Farben**: `THEME_COLORS` dict liefert thematisch passende Farben (nicht alle Rot)
5. **JSONs**: Erstellt `deck-content.json` + `supplemental-content.json` in `ffc/<Deck>/data/`
6. **Generator**: Modifiziert generate_deck_v5.py mit Deck-spezifischen Farben und JSON-Pfaden
7. **Render**: Playwright rendert jede Seite einzeln, PyMuPDF merged zu 6 PDFs (~3 Min/Deck)

## Ausgabe (6 PDFs pro Deck)
| Datei | Seiten | Inhalt |
|-------|--------|--------|
| 01_WelcomeGuide.pdf | 3 | Cover + Letter + Dekorative Divider-Seite |
| 02_RitualCompanion.pdf | 6 | Cover + 4 Rituale |
| 03_ClosingBlessing.pdf | 2 | Cover + Blessing |
| 04_Journal.pdf | 42 | 30 Tage + Journal-Pages |
| 05_PrintGuidebook.pdf | 38 | Print-Ready Karten |
| 06_ProductV3.pdf | 33 | Kompakte Karten |

## Welcome Guide Design (2026-06-05) 🆕
Das Welcome Guide Layout wurde 1:1 nach dem Master-Referenz-HTML (`anger-resentment-html/01_WelcomeGuide.html`) umgebaut:
- **Seite 1 — Cover**: Eyebrow "A   H e a l i n g   O r a c l e   D e c k", 2-zeiliger Titel (Deck-Name + "Oracle" als zweite Zeile), Subtitle, "W e l c o m e   G u i d e" Label, Brand + "· Instant Digital Download". Dekorative Blobs (große Kreise, #C8B49A) oben-rechts und unten-rechts.
- **Seite 2 — Letter + Practice**: "W e l c o m e   L e t t e r" eyebrow, Letter-Body (14px italic), "B e g i n n i n g   Y o u r   P r a c t i c e" header, 5 Steps mit runden Kreis-Badges (26px, #C8B49A, weiße Zahl). Dekorative Blobs (#C8B49A) oben-rechts und unten-links. Footer = Deck-Name.
- **Seite 3 — Dekorative Divider**: Nur blaue Blobs (#B8C0CC) + Footer. KEIN Content!
- **Format**: A4 (596×843 pts/794×1123px)
- **Design-System**: Cream #F5F0E6 Hintergrund, #2E1E18 Text, Georgia/Serif Font

### Welcome Guide Code in generate_deck_v5.py
Der Welcome Guide wird in `generate_deck_v5.py` (Zeilen ~128-155) als 3 separate Inline-HTML-Seiten gebaut:
- `s1` = Cover mit 2 Blobs + 2-zeiliger Titel (intelligenter Split: "Oracle" als zweite Zeile)
- `s2` = Letter + Steps + 2 Blobs + Footer
- `s3` = Dekorative Divider mit 2 blauen Blobs + Footer
Die `render()`-Funktion rendert jede Seite via Playwright einzeln, merge per PyMuPDF.

## Bekannte Probleme
- **6 Themes**: Letting Go, Inner Wisdom, Sleep & Dreams etc. haben 6 Themes im CONTENTS. Auto-merge auf 5 durch merge der letzten beiden.
- **v1 Format**: 10 Decks haben Product v1.md statt v3.md. Anderes Format: `## THEME_NAME`, `**Card N**`/`### Card N`, `**Prompts**`, nummerierte 1.-4.
- **Playwright Timeout**: ~3 Min pro Deck. Bei 20+ Decks → sequentiell bauen in Batches von 3 (build_batch.py N).
- **Locked Files**: Windows kann Ordner sperren. Bei "Device or resource busy" → Python-Prozesse killen.
- **Hardcodierte Anger/Resentment Texte**: generator hatte 10+ Stellen (`The Anger &amp;&lt;br&gt;Resentment Release`, `Dear One Carrying Anger,`, `Working With Anger Safely`, `Draw a card when you feel anger rising`, `You have carried this long enough...`, etc.). Batch-Builder patcht ALLE automatisch via patch_generator_text.py. Fix-Liste in patch_generator_text.py. Nach Fix ALLE Decks neubauen!
- **v1 Card Format Auto-Detect**: batch_v5_builder.py checkt ob v3 Parser funktioniert (0 themes) → fällt auf v1 Parser zurück.

## ⛔ KRITISCHE SICHERHEITSREGEL: Nie Dateien in ffc/ löschen (2026-06-05)
**Ein Cleanup-Bug hat 28 × 5 PDFs = 140 PDFs gelöscht.** Die Cleanup-Zeile `for f in ffc_dir.glob("??_*.pdf"): f.unlink()` war fatal, weil sie ALLE bestehenden PDFs löschte.

### Ursachen-Faktoren (alle drei müssen zusammenkommen für den Disaster-Fall):
1. **Eigener Cleanup-Code**: `f.unlink()` in Rebuild-Skripten, die nicht nur Temp-Dateien (`_*`) sondern auch `0?_*.pdf` Treffer löschen.
2. **Generator-interner Cleanup**: `generate_deck_v5.py` Zeile 123-124: `OUT.glob("*.pdf").unlink()` löscht ALLE PDFs im Output-Verzeichnis VOR dem Bauen. Wenn man mit Early-Return patcht (nur 1 PDF bauen), werden die anderen 5 nicht wiederhergestellt.
3. **Kein Temp-Verzeichnis**: Wenn `OUT = ffc_dir` (das Produktionsverzeichnis), arbeitet der Generator direkt in den Live-Daten.

### Regeln:
1. **Niemals `f.unlink()` verwenden um 0?.pdf Dateien zu löschen.** Nur temp-Dateien (beginnend mit `_`) sind sicher: Filter via `f.name.startswith('_')`.
2. **Generator `OUT` muss IMMER ein TEMP-Verzeichnis sein**, nicht `ffc/<Deck>/`. Nie direkt in ffc/ schreiben lassen. Nur die fertige PDF via `shutil.copy2()` rüberkopieren.
3. **Bei Early-Return-Patches** (Generator patchen um nur 1 PDF zu bauen): Die `OUT.glob("*.pdf").unlink()` Zeile läuft VOR dem patchierten Build → löscht ALLE existierenden PDFs → nur 1 wird neu gebaut. IMMER in TEMP-Ordner bauen.
4. **Restore aus Backup**: `fertig für claude/<Deck>/PDFs/` oder `fertig für claude/<Deck>/` enthalten Original-PDFs. `shutil.copy2()` zum Zurückkopieren.

### Backup-Standorte
Für ffc-only Decks (keine v3 Product.md Quelle):
- `fertig für claude/The <Name>/PDFs/` — Enthält 6 v5 PDFs
- `fertig für claude/The <Name>/` — Enthält 6+ PDFs + ggf. JSONs

Welche Decks sind ffc-only? Emotional Neglect Healing, Golden Thorn, Lumina Veil, Money Wound Healing, Shadow Self Healing, Wildheart Animal Spirit (kein Order in Produkte v3/)

Für v3-Source Decks (haben Product.md in Produkte v3/):
- `fertig für claude/Produkte v3/<Name> — Product v3/` — Enthält die Quell-MDs
- Batch Builder kann aus diesen MDs alle 6 PDFs neu bauen

### Korrekter Rebuild-Workflow für nur 1 PDF (z.B. Welcome Guide):
```python
# ✅ RICHTIG — Immer in TEMP-Ordner bauen
import shutil, subprocess
from pathlib import Path

TMP = Path("/c/Users/kevin/Desktop/ffc/.tmp_build")
TMP.mkdir(parents=True, exist_ok=True)
data_dir = TMP / "data"
data_dir.mkdir()

# Generator patchen: OUT = TMP, DATA = data_dir
# Generator patchen: Early-Return nach Welcome Guide

result = subprocess.run([HERMES_PY, str(gen_path)], timeout=120, cwd=str(TMP))

# Nur die gewünschte PDF kopieren
pdf_src = TMP / "01_WelcomeGuide.pdf"
if pdf_src.exists():
    shutil.copy2(str(pdf_src), str(ffc_dir / "01_WelcomeGuide.pdf"))

# Temp aufräumen
shutil.rmtree(str(TMP))
```

### Locked Files nach Prozess-Kill
Nachdem ein Batch-Prozess gekillt wurde (SIGTERM/-15), können Python-Prozesse Dateihandles in ffc/ offen halten.
- `rm -rf` via bash schlägt fehl: "Permission denied" / "Device or resource busy"
- Workaround: Kurz warten (~30s) bis Windows Handle-Timeout abläuft
- Wenn bash `rm -rf` auch fehlschlägt: Prozess-Handles sind noch aktiv. `process(action='kill')` + warten
- Extremfall: Reboot nötig
- Vorsorge: Batch-Prozesse nie killen während Journal/Guidebook-Rendering (längste Phase)

## Parser-Updates (2026-06-05)
### parse_supplemental() — Deck-spezifische Welcome Texte
`batch_v5_builder.py` parse_supplemental() wurde verbessert (2026-06-05):
- **WELCOME LETTER paragraphs**: Extrahiert jetzt alle Absätze aus `## WELCOME LETTER` Sektion (vorher nur Regex-Greeting)
- **Steps aus BEGINNING YOUR PRACTICE**: Extrahiert nummerierte Schritte aus `## BEGINNING YOUR PRACTICE` (vorher generische 4 Steps)
- **Closing Quote**: Extrahiert aus `## FINAL WORDS` Sektion
- **Steps Format**: Unterstützt `**N. Title**` auf eigener Zeile + Beschreibung in nächster Zeile (bold multi-line). Auch `**N. Title:** description` (same-line mit Doppelpunkt)

### Rebuild Scripts (2026-06-05) 🆕
Zwei Recovery-Skripte in `~/Desktop/Rick Sanchez/roadmap/`:
- `rebuild_welcome.py` — Baut nur Welcome Guide für Decks mit v3-Quellen (nutzt generate_deck_v5.py + patcht Early-Return)
- `rebuild_ffc_only.py` — Baut Welcome Guide für ffc-only Decks (keine v3-Quellen)
- `rebuild_all_6_pdfs.py` — Baut ALLE 6 PDFs für v3-Quellen Decks
- `rebuild_remaining_v3.py` — Baut nur noch fehlende v3-Source Decks im Batch

Alle Rebuild-Skripte nutzen dieselbe generate_deck_v5.py als Vorlage mit Deck-spezifischen Farben und Pfaden.
