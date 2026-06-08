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
