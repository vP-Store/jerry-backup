# 13-Deck Batch Build — 2026-06-04

## Scope

Bulk konvertiert 13 v1→v3 Oracle Decks mit der HTML/CSS Engine. Ergebnis: 78 PDFs (6 pro Deck) ohne Fehler.

## Bestätigte Erkenntnisse

### v1 Quell-MDs funktionieren direkt mit html_build.py

Die v1 MDs verwenden:
- `**Card N — Title**` (doppel-Asterisk) — vom Parser akzeptiert ✅
- `1. text` (nummerierte Prompts) — vom Parser akzeptiert ✅
- `**Prompts:**` mit Doppelpunkt — vom Parser akzeptiert ✅
- `## THEME NAME` — vom Parser akzeptiert ✅

Alle 10 v1-only Decks (Perfectionism Healing, Trust After Betrayal, Transformation, Sleep & Dreams, Sacred Rest, Sacred Masculine, Soul Purpose, Relationship Healing, Self-Compassion, Shame & Guilt Release) wurden direkt aus ihren `fertig für claude/<Deck>/MDs/` Quellen gebaut. Keine manuelle Format-Konvertierung nötig.

### Fragmentierte v3 MDs werden korrekt verarbeitet

3 Decks (Inner Wisdom, Letting Go, Nature Connection) hatten teilweise v3 MDs in `Produkte v3/<Deck> — Product v3/`. Build mit `--source`/`--output` Flags funktioniert:
```bash
python3 vorlagen/html_build.py --deck "Deck" --source "Pfad/zu/MDs/" --output "Pfad/für/PDFs/"
```

### Keine neuen Chromium-Rendering-Issues

Die bestehenden Fixes (Inline-Styles, margin=0, strip_bold, clean_md) waren ausreichend. Kein neues Debugging nötig.

## Gebaute Decks

| # | Deck | Status | PDFs | Source |
|---|------|--------|------|--------|
| 1 | The Perfectionism Healing Oracle | Neu v1→v3 | 6/6 ✅ | v1 MDs |
| 2 | The Trust After Betrayal Oracle | Neu v1→v3 | 6/6 ✅ | v1 MDs |
| 3 | The Transformation Oracle | Neu v1→v3 | 6/6 ✅ | v1 MDs |
| 4 | The Sleep & Dreams Oracle | Neu v1→v3 | 6/6 ✅ | v1 MDs |
| 5 | The Sacred Rest Oracle | Neu v1→v3 | 6/6 ✅ | v1 MDs |
| 6 | The Sacred Masculine Oracle | Neu v1→v3 | 6/6 ✅ | v1 MDs |
| 7 | The Soul Purpose Oracle | Neu v1→v3 | 6/6 ✅ | v1 MDs |
| 8 | The Relationship Healing Oracle | Neu v1→v3 | 6/6 ✅ | v1 MDs |
| 9 | The Self-Compassion Oracle | Neu v1→v3 | 6/6 ✅ | v1 MDs |
| 10 | The Shame & Guilt Release Oracle | Neu v1→v3 | 6/6 ✅ | v1 MDs |
| 11 | The Inner Wisdom Oracle | Partial→v3 | 6/6 ✅ | v3 MDs |
| 12 | The Letting Go Oracle | Partial→v3 | 6/6 ✅ | v3 MDs |
| 13 | The Nature Connection Oracle | Partial→v3 | 6/6 ✅ | v3 MDs |

## Produkte v3/ nach dem Build

22 komplette Ordner, alle mit 6 PDFs + 6 MDs.
