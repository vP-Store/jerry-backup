# Safe Partial PDF Rebuild in Production Directories

## Das Problem

Der Generator (`generate_deck_v5.py`) löscht beim Start **ALLE PDFs** im OUT-Verzeichnis:

```python
# generate_deck_v5.py, Zeile 123-124 — versteckte Zerstörung:
for f in OUT.glob("*.pdf"):
    f.unlink(missing_ok=True)  # Löscht auch PDFs die NICHT neu gebaut werden!
```

Wenn `OUT = ffc/<Deck>/` gesetzt ist (z.B. für "nur Welcome Guide neu bauen"), löscht diese Zeile **alle 6 bestehenden PDFs** — und der Patch baut nur 1 nach → 5 PDFs weg.

## Sicherer Workflow: Nur 1 PDF ersetzen

### Richtig (sicher):

```
1. Generator in TEMP-Verzeichnis laufen lassen (nicht ffc/)
2. Nur die neue PDF via shutil.copy2() nach ffc/ kopieren
3. Die anderen 5 PDFs bleiben unberührt
```

```python
import shutil, tempfile
from pathlib import Path

ffc_deck = Path("C:/Users/kevin/Desktop/ffc/The Deck Name")

# 1. Backup existing PDFs (02-06) falls nötig
for i in range(2, 7):
    src = ffc_deck / f"0{i}_*.pdf"
    # shutil.copy2(src, backup_dir)

# 2. Generator in TEMP dir laufen lassen
tmp = Path(tempfile.mkdtemp())
# Erstelle DATA/SUPPLEMENT im tmp, setze OUTPUT=tmp
# subprocess.run([HERMES_PY, str(gen_path)], cwd=tmp)

# 3. Nur die neue PDF rüberkopieren
shutil.copy2(tmp / "01_WelcomeGuide.pdf", ffc_deck / "01_WelcomeGuide.pdf")

# 4. Temp cleanup
shutil.rmtree(tmp)
```

### Falsch (NIEMALS):

```python
# ❌ Generator OUTPUT auf ffc/<Deck>/ setzen
# ❌ Generator per Early-Return-Patch nur 1 PDF bauen lassen
# → Startup-Cleanup löscht ALLE 5 anderen PDFs
```

## Warum Early-Return-Patches gefährlich sind

`patch_generator_text.patch_generator_code()` wird **VOR** deinem Patch ausgeführt und kann den Code so verändern, dass dein `.replace()` nicht mehr matched. Der Patch schlägt **still** fehl:

```python
# Dein Patch:
gen_code = gen_code.replace(
    '    if build("Welcome Guide"...',
    '    _ONLY_WELCOME = True\n    if build("Welcome Guide"...'
)
# Wenn patch_generator_text die Zeile geändert hat → kein Match → kein Patch
# Generator läuft UNVERÄNDERT → baut alle 6 PDFs → oder löscht alle...
```

**Sicherheitsregel:** Prüfe IMMER ob der Patch wirklich im Code gelandet ist:
```python
assert '_ONLY_WELCOME' in gen_code, "Patch fehlgeschlagen!"
```

## Workflow: Bestehendes Deck aktualisieren

Wenn du ein einzelnes PDF in einem ffc-Deck ersetzen willst:

1. **Backup erstellen** → `shutil.copy2(wp, ffc_deck / ".backup.pdf")`
2. **Generator in Temp** → OUTPUT = temp dir, nicht ffc/
3. **Nur das eine PDF kopieren** → `shutil.copy2(tmp / "01_xxx.pdf", ffc_deck / "01_xxx.pdf")`
4. **Prüfen** → `fitz.open(str(ffc_deck / "01_xxx.pdf")).page_count`
5. **Temp löschen** → `shutil.rmtree(tmp)`
6. **Backup löschen** → `(ffc_deck / ".backup.pdf").unlink()`

## Recovery nach versehentlichem Löschen

Bei vollständigem Verlust aller PDFs (Generator hat alle gelöscht):

1. `fix_damage.py` in `roadmap/` — baut ALLE 6 PDFs neu (voller Generator, ~4 Min)
2. Anschliessend Welcome Guide separat neu bauen (sicherer Workflow oben)
3. Oder: Aus Original-Quelle neu generieren via `batch_v5_builder.py`
