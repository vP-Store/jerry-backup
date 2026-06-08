# Upscayl CLI (upscayl-bin.exe) Referenz

**Gefunden:** 2026-06-08 (Session: Wall Art Upscaler)
**Binary:** `C:\Program Files\Upscayl\resources\bin\upscayl-bin.exe`
**Models:** `C:\Program Files\Upscayl\resources\models\`
**System:** Windows 10, NVIDIA RTX 3050 Laptop GPU (4GB VRAM), git-bash

## Nutzung

```
upscayl-bin -i infile -o outfile [options]
```

### Flags

| Flag | Bedeutung | Default | Notes |
|------|-----------|---------|-------|
| `-h` | Hilfe | — | |
| `-i` | Input (Datei ODER Verzeichnis) | — | Directory = Batch-Modus |
| `-o` | Output (Datei ODER Verzeichnis) | — | Muss zu -i passen |
| `-s` | Scale-Faktor | 4 | 2, 3, oder 4 |
| `-n` | Model-Name | realesrgan-x4plus | s.u. verfügbare Modelle |
| `-m` | Model-Pfad | ./models | Absoluter Pfad empfohlen |
| `-f` | Output-Format | png | png, jpg, webp |
| `-t` | Tile-Size | 0 (auto) | 256 = stabil auf RTX 3050 |
| `-g` | GPU | auto | 0,1,2 für multi-GPU |
| `-c` | Kompression | 0 | 0-100 (nur JPG) |
| `-j` | Threads | 1:2:2 | load:proc:save |
| `-x` | TTA Mode | off | Besser aber langsamer |
| `-v` | Verbose | off | Debugging |

## Verfügbare Modelle

Alle 4× Scale. Liegen als `.bin` + `.param` Paar.

| Model-Datei | Am besten für |
|-------------|---------------|
| `ultrasharp-4x` | **Wall Art**, Poster, maximale Schärfe |
| `high-fidelity-4x` | Originaltreu, Foto-ähnlich |
| `remacri-4x` | Fotos, natürliche Texturen |
| `digital-art-4x` | Illustrationen, digitale Kunst |
| `ultramix-balanced-4x` | Allround, ausgewogen |
| `upscayl-lite-4x` | Schnell, weniger Details |
| `upscayl-standard-4x` | Standard (wenn unsicher) |

## Batch-Kommando (ganzer Ordner)

```bash
upscayl-bin.exe -i input_dir -o output_dir -s 4 -n ultrasharp-4x -m models_path -f png -t 256
```

Verarbeitet alle PNG, JPG, JPEG, WEBP im Eingabeordner.

## Vollständiger Befehl (Windows)

```cmd
"C:\Program Files\Upscayl\resources\bin\upscayl-bin.exe" ^
    -i "C:\pfad\zu\input" ^
    -o "C:\pfad\zu\output" ^
    -s 4 ^
    -n ultrasharp-4x ^
    -m "C:\Program Files\Upscayl\resources\models" ^
    -f png ^
    -g auto ^
    -t 256
```

## Auflösungsziele

| Input | 4× Output | Use Case |
|-------|-----------|----------|
| 1024×1024 | 4096×4096 | Oracle Card (A4 300 DPI) |
| 784×1168 | 3136×4672 | Wall Art Poster (40×60cm) |
| 1080×1920 | 4320×7680 | Social → Print |

## Fehlerbehebung

### `vkAllocateMemory failed -2`
HARMONLOSE WARNING wenn das Bild trotzdem erscheint. Tritt auf bei VRAM-Spitzen.
Fix: `-t 256` setzen (kleinere Tiles = weniger VRAM pro Schritt).

### `vkQueueSubmit failed -4`
Wie oben — VRAM-Knappheit. Gleicher Fix.

### Bild erscheint nicht in output/
Dann war es ein echter Fehler. Prüfe mit `-v` (verbose) und `echo %errorlevel%`.

## Pfad-Hinweise

- **git-bash:** `"/c/Program Files/Upscayl/resources/bin/upscayl-bin.exe"` (in Anführungszeichen)
- **cmd.exe:** `"C:\Program Files\Upscayl\resources\bin\upscayl-bin.exe"`
- **Model-Pfad immer absolut** angeben, da das Binary sonst `./models` relativ zum CWD sucht
