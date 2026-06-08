# Disaster Recovery — ffc PDF Deletion (2026-06-05)

## Incident

`rebuild_welcome.py` hatte eine Cleanup-Zeile die ALLE nicht-Welcome PDFs in ffc/ löschte:

```python
for f in list(ffc_dir.glob("??_*.pdf")):
    if f.name != "01_WelcomeGuide.pdf": f.unlink(missing_ok=True)  # DAS WAR DER BUG
```

Betroffen: 28 Decks × 5 gelöschte PDFs (02_RitualCompanion bis 06_ProductV3).

## Root Cause 1 — Cleanup Bug

Die `f.unlink()` Zeile war GEDACHT als Cleanup für temp PDFs, aber das Glob-Muster `??_*.pdf` matchte AUCH die regulären PDFs (`02_RitualCompanion.pdf`, etc.). Der `if f.name != "01_WelcomeGuide.pdf"` Filter liess nur die Welcome PDF übrig.

**Sicherheitsregel:** Niemals `f.unlink()` verwenden um irgendwas in ffc/ zu löschen. Temp-Dateien (die mit `_` beginnen) sind sicher via `f.name.startswith('_')`. Alles andere nur überschreiben, nie löschen.

## Root Cause 2 — Generator Cleanup

`generate_deck_v5.py` Zeile 123-124:
```python
for f in OUT.glob("*.pdf"): f.unlink(missing_ok=True)
```

Wenn der Generator mit `OUT = ffc/<Deck>/` läuft (via Batch-Builder), löscht diese Zeile IMMER alle 6 PDFs, BEVOR neue gebaut werden. Bei Early-Return-Patches (nur Welcome Guide bauen) werden die anderen 5 PDFs nicht neu erstellt.

**Fix:** Generator IMMER mit `OUT = temp_dir` laufen lassen, dann nur die benötigte PDF nach ffc/ kopieren. Nie den Generator direkt in ffc/ schreiben lassen.

## Recovery Path

1. **Quelle prüfen:** `fertig für claude/<Deck>/PDFs/` oder `fertig für claude/<Deck>/` enthalten Original-PDFs für die meisten Decks
2. **Alle 6 PDFs restaurieren:**
   ```python
   import shutil
   src_dir = Path(r'fertig für claude/<Deck>/PDFs')   # oder direkt fertig für claude/<Deck>/
   dst_dir = Path(r'ffc/<Deck>/')
   for pdf in sorted(src_dir.glob('0?_*.pdf')):
       shutil.copy2(str(pdf), str(dst_dir / pdf.name))
   ```
3. **Welcome Guide neu bauen** (wenn neues Design gewünscht): Generator in TEMP-Dir mit `OUT = temp_dir` laufen lassen, dann nur `01_WelcomeGuide.pdf` rüberkopieren
4. **Verifikation:** `len(list(dst_dir.glob('0?_*.pdf'))) == 6`

## Betroffene Scripts

| Script | Bug | Status |
|--------|-----|--------|
| `roadmap/rebuild_welcome.py` | `ffc_dir.glob("??_*.pdf")` unlink löschte alle PDFs ausser Welcome | 🔴 GEFIXT durch temp-dir approach |
| `roadmap/rebuild_ffc_only.py` | Gleicher Bug | 🔴 GEFIXT |
| `roadmap/rebuild_all_6_pdfs.py` | Nutzt batch_v5_builder → kein Early-Return-Bug (baut alle 6) | ✅ |

## Prävention

- **Generator nie direkt in ffc/ schreiben** — immer temp dir + shutil.copy2
- **Cleanup nur auf `_*` Files** (underscore-prefixed = temp files)
- **Restore aus fertig für claude/ <Deck>/PDFs/** als first resort
