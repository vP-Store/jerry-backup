# Welcome Guide Rebuild & Recovery Transcript (2026-06-05)

## Context
Scott wanted all Welcome Guide PDFs in ffc/ to match the reference design from `anger-resentment-html/01_WelcomeGuide.html`. The old design had:
- A5 statt A4 (Money Wound)
- "Oracle Oracle" Dopplung
- Generische/kurze Willkommensbriefe
- Keine Blobs (Dekorative Kreise)
- Keine dekorative Divider-Seite (Seite 3 = Content statt Design)

## Änderungen

### generate_deck_v5.py (Zeilen 128-155)
Die Welcome Guide Sektion wurde komplett neu geschrieben:
- **Cover**: Eyebrow "A   H e a l i n g   O r a c l e   D e c k", 2-zeiliger Titel (intelligenter Split: alles vor "Oracle" = line1, "Oracle" = line2), Blobs, Brand + "· Instant Digital Download"
- **Seite 2**: "W e l c o m e   L e t t e r" + Letter-Body + "B e g i n n i n g   Y o u r   P r a c t i c e" + 5 Steps mit runden Kreis-Badges (grid layout mit 26px circles)
- **Seite 3**: Dekorative Divider-Seite mit blaugrauen Blobs (#B8C0CC) + Footer. KEIN Content.
- Steps werden über `supp.get("steps", [])` aus supplemental-content.json geladen
- Steps-Titel aus `wc.get("steps_title", "Beginning Your Practice")`
- Closing Quote aus `wc.get("closing_quote", "...")`

### batch_v5_builder.py (parse_supplemental())
Verbesserte Extraktion aus Welcome Guide MDs:
- **WELCOME LETTER**: Extrahiert alle Absätze aus `## WELCOME LETTER` Sektion
- **Steps**: Extrahiert aus `## BEGINNING YOUR PRACTICE`. Unterstützt zwei Formate:
  - `**N. Title**` auf eigener Zeile + Beschreibung in nächster Zeile (bold multi-line)
  - `**N. Title:** description` (same-line mit Doppelpunkt)
- **Closing Quote**: Extrahiert aus `## FINAL WORDS` Sektion. Sucht zuerst nach `*italic line*`, Fallback auf letzte substantive Zeile.
- **Greeting**: Wird aus erstem `Dear X,` Paragraph extrahiert (nicht mehr Regex-only)

### Rebuild Scripts in roadmap/
| Script | Zweck |
|--------|-------|
| `rebuild_welcome.py` | Baut nur Welcome Guide für Decks mit v3-Quellen |
| `rebuild_ffc_only.py` | Baut Welcome Guide für ffc-only Decks |
| `rebuild_all_6_pdfs.py` | Baut ALLE 6 PDFs für v3-Quellen (vollständige Recovery) |
| `rebuild_remaining_v3.py` | Batch für noch fehlende v3-Source Decks |

## Disaster: 140 PDFs gelöscht
Ein Cleanup-Bug in `rebuild_welcome.py` hat bei 28 Decks die 5 nicht-Welcome PDFs gelöscht:
```python
for f in list(ffc_dir.glob("??_*.pdf")):
    if f.name != "01_WelcomeGuide.pdf": f.unlink(missing_ok=True)  # 🔴
```

### Recovery
1. **ffc-only Decks** (6 Stück): `shutil.copy2()` von `fertig für claude/<Deck>/PDFs/` oder `fertig für claude/<Deck>/`
2. **v3-Source Decks** (22 Stück): `batch_v5_builder.py` baut alle 6 PDFs aus den MDs in `Produkte v3/`
3. **Welcome Guide Update**: Generator in TEMP-Ordner bauen (nicht direkt in ffc/), nur 01_WelcomeGuide.pdf kopieren

## Lessons Learned
1. Generator hat `OUT.glob("*.pdf").unlink()` in Zeile 123-124 → löscht ALLE PDFs vor Bau. `OUT` darf nie ffc/ sein.
2. Nie `f.unlink()` mit `0?_*.pdf` Pattern — das matched Produktions-PDFs.
3. Locked Files nach Prozess-Kill: `rm -rf` via bash, warten, oder Reboot.
4. `fertig für claude/` dient als Backup für ffc-only Decks.
