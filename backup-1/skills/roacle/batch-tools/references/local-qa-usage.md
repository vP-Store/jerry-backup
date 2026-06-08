# local_qa.py — Locale PyMuPDF-QA (0 Tokens)

Ersetzt Beth's Vision-QA komplett. Prüft alle 6 PDFs auf Format-Fehler ohne LLM.

## Usage

```bash
python3 scripts/local_qa.py "The Money Wound Healing Oracle"
python3 scripts/local_qa.py --path "anger-resentment-system/output"
python3 scripts/local_qa.py --deck "inner-critic" --path "fertig für claude/..."
```

## Prüfungen

| Prüfung | Methode | Erkannt als |
|---------|---------|-------------|
| Seitenzahl | `len(doc) != expected` | Error |
| **-Leaks | Regex `\*\*[^*]+\*\*` | Error |
| Text-Overflow | BBox checkt `x < -5` oder `y < -5` oder `x > page_w + 5` | Warning |
| Text am Seitenende | BBox `y1 > page_h - 3` | Warning |
| Merged Words | Regex `[a-z][A-Z][a-z]` | Warning |
| Leere Seiten | `page.get_text().strip()` | Warning (wenn >3) |
| Closing-Struktur | Seite 1 = Closing, Seite 2 = Thank You (normalisiert: Spaces entfernt) | Warning |
| Journal-Kohärenz | "Card N/28" + Kartentitel auf gleicher Seite | Warning |

## Erwartete Seitenzahlen

| PDF | Anger-Generator | HTML-Build |
|-----|----------------|------------|
| 01_WelcomeGuide | 3 | 3 |
| 02_RitualCompanion | 6 | 6 |
| 03_ClosingBlessing | 2 | 2 |
| 04_Journal | 42 (v1) / 32 (v2) | 33 |
| 05_PrintGuidebook | 38 (v1) / 37 (v2) | — |
| 06_ProductV3 | 33 | 33 |

## Fallstricke

1. **Spaced-out Buchstaben**: "C L O S I N G  B L E S S I N G" — `normalize()` entfernt alle Spaces vor Matching
2. **Journal "Card N/28"**: Steht am SEITENENDE (nicht als Header). Kartentitel steht weiter oben.
3. **Overflow**: 5pt Seitenrand-Toleranz. Nur Flaggen wenn Text WIRKLICH über den Rand ragt (nicht nur nahe dran).
4. **PDF-Ordner finden**: Sucht in `projekte/<deck>/pdfs_html/` → `fertig für claude/<Deck>/PDFs/` → `fertig für claude/<Deck>/pdfs/`. Direkter Pfad mit `--path`.
