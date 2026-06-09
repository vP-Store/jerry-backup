# WallArt Watchdog — Automatischer Cronjob

**Erstellt:** 8. Juni 2026 (2. WallArt-Session)
**Cronjob-ID:** `e4fc6940c3fc`
**Skript:** `C:\Users\kevin\AppData\Local\hermes\scripts\wallart-watchdog.py`
**Schedule:** Täglich 07:00 (0 7 * * *)
**Mode:** `no_agent=True` (reines Skript, kein LLM)

## Funktionsweise

1. **Drive-Suche:** Ruft alle JPGs aus beiden Drive-Ordnern ab
   - `Etsy_Spirituelle_WallArt_2026` (ID: `1WISTyX0L9XO7qqjGlcL_0ytwvcDPduvM`)
   - `Spiritual_Wall_Arts` (ID: `1AviBiNOqaYo82_VxNjM3XBkpAGAZXGdm`)
   - Via: `python google_api.py drive search "'<ID>' in parents" --raw-query --max 30`
2. **Vergleich:** Dateinamen mit `D:\jerrys-brain\wallart\` abgleichen
3. **Entscheidung:**
   - Keine neuen → stdout leer → stille (keine Nachricht)
   - Neue gefunden → Download → Upscale → Kopieren → Meldung

## Pipeline

```
Drive (JPGs) → input/ → Upscayl 4× → output/ → D:\jerrys-brain\wallart\
```

## Pfade

| Element | Pfad |
|---------|------|
| Input | `C:\Users\kevin\upscale-wall-art\input\` |
| Output | `C:\Users\kevin\upscale-wall-art\output\` |
| Ziel | `D:\jerrys-brain\wallart\` |
| Upscayl | `C:\Program Files\Upscayl\resources\bin\upscayl-bin.exe` |
| Models | `C:\Program Files\Upscayl\resources\models\` |

## Wichtige Details

- **Vergleich basiert auf Dateinamen** (nicht ID oder Hash) — funktioniert da Grok konsistente Namen generiert
- **Input-Ordner wird vor jedem Durchlauf geleert** — keine Altlasten
- **Output-Ordner wird nach Kopieren geleert** — keine Duplikate
- **Upscaling-Parameter:** 4×, ultrasharp-4x, tile 256, JPG 95%
- **Token-Refresh:** Nutzt den bestehenden OAuth-Refresh-Mechanismus via `google_api.py`

## Fehlerbehandlung

| Problem | Verhalten |
|---------|-----------|
| Google API Script nicht gefunden | Exit 1 (Fehlermeldung auf stderr) |
| Upscayl nicht gefunden | Exit 1 (Fehlermeldung auf stderr) |
| Keine Bilder auf Drive | Stiller Exit — kein Fehler |
| Upscayl Fehler (exit ≠ 0) | Fehler auf stderr, Exit 1 |
| Upscayl Timeout (10min) | Fehler auf stderr, Exit 1 |
| Download fehlschlägt | Überspringt das Bild |
