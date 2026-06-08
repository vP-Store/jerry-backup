---
name: batch-tools
title: Batch Tools — Token-effiziente Bulk-Operationen
description: >
  Ein Python-Skript das alle Bulk-Operationen in EINEM Prozess bündelt.
  Statt 3× terminal() für 3 Decks → 1× terminal() mit batch-tools.py.
  Spart ~60-80% Token-Overhead bei Massenoperationen.
category: roacle
---

# Batch Tools — Token-Sparer

## Warum?

Statt:
```
terminal: python3 scripts/pdf2pngs.py -d "deck1"
terminal: python3 scripts/pdf2pngs.py -d "deck2"
terminal: python3 scripts/pdf2pngs.py -d "deck3"
```

Ein Aufruf:
```
terminal: python3 scripts/batch-tools.py pngs "deck1" "deck2" "deck3"
```

**Token-Ersparnis:** ~70% weniger (1 Call statt 3, kein Zwischen-Output)

## Verfügbare Aktionen

| Aktion | Beschreibung | Beispiel |
|--------|-------------|----------|
| `build` | Baue PDFs für 1+ Decks (prüft auf "OK: Product v3.pdf") | `batch-tools.py build "Deck A" "Deck B"` |
| `pngs` | PNG-Snapshots generieren | `batch-tools.py pngs short1 short2 short3` |
| `copy` | MDs von projekte/ → fertig/ | `batch-tools.py copy short1 short2` |
| `proofread` | Proofreader für 1+ Decks | `batch-tools.py proofread short1 short2` |
| `list` | Alle Decks anzeigen | `batch-tools.py list` |
| `all` | pipeline: proofread+build+pngs | `batch-tools.py all short1 short2` |
| `inventory-update` | Update CSV Status | `batch-tools.py inventory-update` |
| `local-qa` | PyMuPDF-QA (ersetzt Vision-LLM) | `batch-tools.py local-qa "Deck Name"` |

## Companion Scripts (0 Tokens)

| Script | Funktion | 
|--------|----------|
| `scripts/local_qa.py` | PyMuPDF-QA: Seitenzahlen, **-Leaks, Overflow, Closing-Struktur, Journal-Kohärenz. Ersetzt Beth's Vision-QA komplett. |

## Namens-Auflösung

Akzeptiert sowohl Short-Names (`mother-wound`) als auch Full-Names (`The Mother Wound Healing Oracle`) oder Fragmente (`mother`).

## Pipeline-Modus

`batch-tools.py all "mother-wound" "inner-peace"` macht automatisch:
1. Proofreader ✅
2. Build PDFs ✅
3. PNGs generieren ✅

In EINEM Durchlauf, EINEM terminal-Call.

## ⛔ KRITISCHE SICHERHEITSREGEL: Nie Dateien in ffc/ löschen

**2026-06-05: Ein Cleanup-Bug hat 28 × 5 PDFs = 140 PDFs gelöscht.**  
Ursache: Der Generator (`generate_deck_v5.py`, Zeile 123-124) führt `OUT.glob("*.pdf").unlink()` **BEVOR** er neu baut. Wenn `OUT = ffc/<Deck>/` gesetzt ist (z.B. für Early-Return-Welcome-Only-Build), löscht diese Zeile ALLE 6 PDFs. Der Welcome Guide wird als einziger neu gebaut → 5 PDFs unwiederbringlich weg.

**Sicherer Workflow für partielles Rebuild:** Siehe `references/safe-partial-rebuild.md` — immer Temp-Verzeichnis für Generator-Output, dann nur die neue PDF via `shutil.copy2()` nach ffc/ kopieren. Niemals `OUT` auf ffc/ setzen. Niemals Early-Return-Patches auf Generator mit `OUT=ffc/`.

**MECHANISMUS:**
```python
# generate_deck_v5.py, Zeile 123-124 — LÖSCHT ALLE PDFS im OUT-Verzeichnis:
for f in OUT.glob("*.pdf"): 
    f.unlink(missing_ok=True)  # 🔴 Auch die, die nicht neu gebaut werden!
```

**Regeln:**
1. **Niemals `f.unlink()` verwenden um irgendwas in ffc/ zu löschen.** Temp-Dateien (beginnend mit `_`) sind die einzigen, die via `f.name.startswith('_')` sicher gelöscht werden können.
2. **Generator OUTPUT (`OUT`) NIE auf `ffc/<Deck>/` setzen.** Immer auf ein TEMP-Verzeichnis → dann nur die gewünschte PDF via `shutil.copy2()` rüberkopieren.
3. **Early-Return-Patches sind EXTREM gefährlich.** Wenn der Generator `OUT.glob("*.pdf")` im Zielverzeichnis aufruft, löscht er alle vorhandenen PDFs. Der Patch baut nur 1 PDF neu → die anderen 5 sind weg.
4. **Sicherer Weg:** Generator in Temp-Verzeichnis laufen lassen, dann per `shutil.copy2()` nur die neue PDF nach ffc/ kopieren. Die anderen 5 bleiben unberührt.
5. **Restore aus Backup** → `fertig für claude/<Deck>/PDFs/` oder `fertig für claude/<Deck>/` enthalten Original-PDFs. Keine Batch-Builder-Quelle.
6. **`fix_damage.py` (roadmap/)** — Recovery-Script falls trotzdem passiert: Baut alle 6 PDFs neu (vollständiger Generator) und stellt die gepatched Welcome Guide wieder her.

## Bekannte Bugs & Workarounds

### build() zeigte "❌ Build failed" obwohl PDFs da sind — GEFIXT 2026-06-04

**Historisch (vor Fix):** Der `build()`-Checker in `scripts/batch-tools.py` (Zeile 93) prüfte auf `"OK: Product v1.pdf"`, aber `html_build.py` generiert `"OK: Product v3.pdf"`. Der Build lief trotzdem korrekt durch.

**Fix angewendet:** Zeile 93 von `"OK: Product v1.pdf"` auf `"OK: Product v3.pdf"` geändert. Funktioniert jetzt korrekt.

### inventory-update() überspringt Decks ohne pdfs_html/

Das `build()`-Script in `scripts/batch-tools.py` prüft auf `"OK: Product v3.pdf"`. Wenn ein Build mit `--source`/`--output` Flags (z.B. für Produkte v3/ Ordner) läuft, ist die Ausgabe nicht in pdfs_html/. Manuelle Status-Updates im CSV nötig.

## Wann NUTZEN (Pflicht)

- **IMMER** bei 2+ Decks mit gleicher Operation
- `build`, `pngs`, `copy`, `proofread` → immer batch-tools.py
- Nur bei 1 Deck: direktes terminal() ist OK (kein Overhead)

Regel: Wenn du "for deck in ..." denkst → batch-tools.py statt Schleife.
