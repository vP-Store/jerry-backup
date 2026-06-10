# Wall Art Session — June 2026

## Discovery
Upscayl ist unter `C:\Program Files\Upscayl\` installiert. Das GUI-Programm bringt ein CLI-Binary mit:
`upscayl-bin.exe` im `resources/bin/` Ordner.

## CLI-Binary Details
- **Pfad**: `C:\Program Files\Upscayl\resources\bin\upscayl-bin.exe`
- **Models**: `C:\Program Files\Upscayl\resources\models\` (7 Modelle, alle 4×)
- **GPU**: NVIDIA RTX 3050 Laptop GPU (4GB VRAM)
- **API**: realesrgan-ncnn-vulkan (ESRGAN)
- **Kostenlos, Open Source, lokal**

## Erster Durchlauf (Test)
- Input: 784×1168 → Output: 3136×4672
- Model: ultrasharp-4x
- Tile-Size: 512 → `vkAllocateMemory failed` errors
- Fix: Tile-Size auf 256 geändert → sauberer Durchlauf

## Batch 1 — 5+8 WallArts (erste Session)
- 5 spirituelle Motive von Drive (Lunar Goddess, Priestess, Chakra, Inner Child, Sacred Geometry)
- ZIP mit 8 Affirmations-WallArts entdeckt und entpackt
- Alle 13 upscaled und nach `D:\jerrys-brain\wallart\` kopiert

## Batch 2 — 9 weitere WallArts (zweite Session, 8. Juni)
- Zweiter Ordner "Spiritual_Wall_Arts" auf Drive entdeckt (ID: `1AviBiNOqaYo82_VxNjM3XBkpAGAZXGdm`)
- 9 neue Motive: I Am Enough, Trust The Journey, Inner Peace, Divine Feminine, Healing, Radiate Light, Surrender And Receive, Self Worth, I Am Open to Infinite Possibilities
- Insgesamt **22 WallArts** im Zielordner

## WallArt Watchdog (Cronjob)
Nach der zweiten Session wurde ein automatischer Watchdog eingerichtet:
- **Cronjob:** `e4fc6940c3fc`, täglich 07:00, no_agent
- **Skript:** `wallart-watchdog.py` in Hermes scripts/
- Prüft beide Drive-Ordner und upscalt neue Bilder automatisch
- Siehe `references/wallart-watchdog.md` für Details

## Batch-Durchlauf (5 Bilder)
- Alle 5 Wall-Art-JPGs von Google Drive heruntergeladen
- Batch mit `-i <directory>` verarbeitet
- Output-Format JPG 95% (11-13 MB pro Bild statt ~42 MB als PNG)
- Alle fehlerfrei durchgelaufen

## Workflow Batch-Datei
Erstellt unter: `C:\Users\kevin\upscale-wall-art\upscale.bat`

## Ziel-Ordner
- Wall Art Fertig-Bilder: `D:\jerrys-brain\wallart\`
- Workflow-Doku: `D:\jerrys-brain\data\second_brain\wallart-workflow.md`
