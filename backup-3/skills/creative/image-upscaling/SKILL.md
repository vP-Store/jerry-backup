---
name: image-upscaling
description: Upscale images using local Upscayl CLI (upscayl-bin.exe) on the RTX 3050 GPU. 4× KI-Upscaling for Wall Art, Etsy-Produkte, Oracle Deck images — anything that needs to go from web-size to print-ready.
version: 1.0.0
author: Jerry Smith (discovered during Wall Art session, June 2026)
tags: [upscaling, wall-art, images, etsy, local-gpu, image-processing]
---

# Image Upscaling

Upscale images **lokal auf der GPU** — kein API-Call, kein Token-Verbrauch, kein Internet nötig.

## Trigger
- "upscale", "hochskalieren", "4x", "größer machen"
- "Wall Art upscalen"
- "Bilder für Etsy vorbereiten"
- "aus 784x1168 druckfertig machen"

## Setup (einmalig)

Upscayl ist installiert unter `C:\Program Files\Upscayl\`. Das CLI-Binary:

```
C:\Program Files\Upscayl\resources\bin\upscayl-bin.exe
```

Models liegen unter:
```
C:\Program Files\Upscayl\resources\models\
```

Verfügbare Modelle (alle 4×):
| Model | Use Case |
|-------|----------|
| `ultrasharp-4x` | Wall Art, hohe Schärfe (Standard) |
| `high-fidelity-4x` | Originaltreu, weniger Schärfung |
| `remacri-4x` | Fotos, natürliche Texturen |
| `digital-art-4x` | Illustrationen, digitale Kunst |
| `ultramix-balanced-4x` | Ausgewogen, Allrounder |
| `upscayl-lite-4x` | Leicht, schnell |
| `upscayl-standard-4x` | Default von Upscayl |

## Basic CLI Usage

```bash
"/c/Program Files/Upscayl/resources/bin/upscayl-bin.exe" \
  -i "input.jpg" \
  -o "output.jpg" \
  -s 4 \
  -n ultrasharp-4x \
  -m "C:\Program Files\Upscayl\resources\models" \
  -f jpg \
  -g auto \
  -t 256 \
  -c 95
```

### Key Flags
| Flag | Bedeutung |
|------|-----------|
| `-i` | Input (Datei **oder** Verzeichnis — Batch!) |
| `-o` | Output (Datei oder Verzeichnis) |
| `-s` | Scale-Faktor (2, 3, 4) |
| `-n` | Model-Name |
| `-f` | Output-Format (jpg/png/webp) |
| `-g` | GPU-ID (auto = beste GPU) |
| `-t` | Tile-Size (256 für 4GB VRAM, 512 für 8GB+) |
| `-c` | JPG-Kompressionsqualität (0-100) |

## Wall Art Workflow (784×1168 → 3136×4672)

### Manuell
1. Bilder von Google Drive holen (beide Ordner durchsuchen, siehe Drive → Upscale → Save Pipeline)
2. In Input-Ordner downloaden: `C:\\Users\\kevin\\upscale-wall-art\\input\\`
3. Batch-Upscale:
   ```bash
   "/c/Program Files/Upscayl/resources/bin/upscayl-bin.exe" \
     -i "C:\\Users\\kevin\\upscale-wall-art\\input" \
     -o "C:\\Users\\kevin\\upscale-wall-art\\output" \
     -s 4 -n ultrasharp-4x \
     -m "C:\\Program Files\\Upscayl\\resources\\models" \
     -f jpg -g auto -t 256 -c 95
   ```
4. Ergebnisse nach `D:\\jerrys-brain\\wallart\\` kopieren

### Automatisch — WallArt Watchdog (Cronjob)
Ein no_agent-Cronjob läuft **täglich um 07:00** und macht alles automatisch:

1. Durchsucht BEIDE Drive-Ordner nach JPGs:
   - `Etsy_Spirituelle_WallArt_2026` (ID: `1WISTyX0L9XO7qqjGlcL_0ytwvcDPduvM`)
   - `Spiritual_Wall_Arts` (ID: `1AviBiNOqaYo82_VxNjM3XBkpAGAZXGdm`)
2. Vergleicht Dateinamen mit lokalen Dateien in `D:\\jerrys-brain\\wallart\\`
3. Nichts Neues → stille (keine Benachrichtigung)
4. Neue Bilder gefunden → Download → 4× Upscale → Kopieren → Benachrichtigung

**Cronjob-ID:** `e4fc6940c3fc` (no_agent=true, script: `wallart-watchdog.py`)
**Skript:** `C:\\Users\\kevin\\AppData\\Local\\hermes\\scripts\\wallart-watchdog.py`
**Workflow-Doku:** `D:\\jerrys-brain\\data\\second_brain\\wallart-workflow.md`

## Drive → Upscale → Save Pipeline

Für "hol die Wall Art von Drive" Workflow:
1. Beide Drive-Ordner per Parent-ID durchsuchen: `drive search "'<FOLDER_ID>' in parents" --raw-query --max 30`
2. Deduplizieren anhand des Dateinamens
3. Dateien mit lokalem Bestand in `D:\\jerrys-brain\\wallart\\` vergleichen — nur neue runterladen
4. Jedes neue Bild downloaden: `drive download <ID> --output <input-path>/<name>`
5. Batch-Upscale (s.o.)
6. Nach `D:\\jerrys-brain\\wallart\\` kopieren
7. Siehe `references/wall-art-session-june-2026.md` und `references/wallart-watchdog.md`

## Cost
- **0€** — 100% lokal
- GPU: NVIDIA RTX 3050 via Vulkan
- Kein API-Token, kein Abo, kein Internet nötig
- Nur Stromkosten für die Grafikkarte

## Pitfalls
- **Tile-Size**: Bei 4GB VRAM (RTX 3050) `-t 256` verwenden. `-t 512` verursacht `vkAllocateMemory failed`-Fehler
- **Batch-Modus**: `-i <Verzeichnis>` verarbeitet ALLE Bilder im Ordner — vorher leeren/aufräumen
- **Zeilenumbrüche**: In MSYS/bash `\` statt `^` für Multiline. In CMD `^`. Macht alles in eine Zeile wenn unsicher
- **Output-Format**: `-f jpg -c 95` für druckfertige JPGs. `-f png` für verlustfreie Qualität (aber ~3× größer)
- **Stille Fehler**: Die Vulkan `vkAllocateMemory failed -2` und `vkQueueSubmit failed -4` Warnungen sind **harmlos** auf der RTX 3050 — das Ergebnis ist trotzdem korrekt
- **Model-Pfad**: `-m` MUSS auf den Models-Ordner zeigen, sonst startet das Binary nicht
