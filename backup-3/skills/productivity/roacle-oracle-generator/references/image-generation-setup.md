# Image Generation mit Grok (Rick's Workflow)

## Stand und Setup
- **Einziger funktionierender Backend:** Grok Imagine (`grok -m grok-composer-2.5-fast`)
- FAL/Flux ist NICHT konfiguriert (kein `FAL_KEY`)
- Grok läuft via Terminal, nicht via Hermes `image_generate` Tool

## Rick's Workflow für Karten-Bilder

### Prompt-Struktur
Jeder Prompt enthält ALLES was auf die Karte soll:

```
Pastel feminine watercolor oracle card, NOT photorealistic.
Soft flowing watercolors, gentle pastel pinks and lavenders,
warm golden light, dreamy and tender atmosphere.

TEXT ON CARD — large title, then affirmation, then 4 numbered prompts:

Card N — Title
Affirmation: Text here.

Prompts:
1. First prompt
2. Second prompt
3. Third prompt
4. Fourth prompt
```

### Wichtige Regeln
1. **Style IMMER:** "pastel feminine watercolor, NOT photorealistic" — nie fotorealistisch
2. **Text auf dem Bild:** Grok kann Text gut renderen — Titel gross, Affirmation, 4 Prompts lesbar. Prompt nicht zu lang — bei 4 langen Prompts wird Text zu klein. Kürze aufs Wesentliche.
3. **Rate Limit:** GENAU 1 Bild pro Minute (sleep 60s zwischen Aufrufen)
4. **Output:** 896×1280px JPEG → umbenennen nach `.png`
5. **Dateiname:** `card_01.png` bis `card_NN.png` im `images/` Ordner
6. **Pfad:** ABSOLUTEN Pfad angeben — `C:\Users\kevin\Desktop\Rick Sanchez\Jerry\images\card_XX.png`
   ⚠️ ACHTUNG: Subagenten speichern sonst in `C:\Users\kevin\images\` statt im Jerry/images Ordner!

### Kommando
```bash
grok -m grok-composer-2.5-fast -p "prompt text here"
```
Hinweis: funktioniert im Subagenten-Docker, ABER NICHT lokal in Windows git-bash (dort erkennt grok -m nicht).

### Batch-Delegation

Wegen `delegate_task` Timeout (600s) müssen 28 Karten in **Batches** generiert werden:

| Batch-Grösse | Geschätzte Dauer | Passt ins 600s Limit? |
|-------------|-----------------|----------------------|
| 3 Karten | ~8-10 min | ✅ |
| 4 Karten | ~12-14 min | ⚠️ knapp |
| 5 Karten | ~15-18 min | ❌ zu lang |

**Empfehlung: 3 Karten pro Batch** (sicher innerhalb 600s).

Jeder Batch: `delegate_task` mit toolsets=["terminal","file"] und Ziel-Pfad in context.

### Dauer
- ~80-120 Sekunden Generierung pro Bild + 60s Wartezeit = ~2-3 min pro Karte
- 3 Karten pro Batch ≈ 8-10 Minuten
- 28 Karten insgesamt ≈ 10 Batches ≈ 80-100 Minuten

### Tatsächliche Timing-Daten (Self-Compassion Test 2026-06-02)
- card_01: 1.4 MB, 896×1280, 45s gen + 60s wait = ~2min
- card_02: 353 KB, 896×1280, ~2min
- card_07: 1.8 MB, 896×1280, ~3min
- card_08: 1.7 MB, 896×1280, ~2min
- card_09: 2.0 MB, 896×1280, ~2min
- card_10: 254 KB, 896×1280, ~2min
- card_11: 268 KB, 896×1280, ~2min

Karten variieren stark in Dateigrösse (250KB-2MB) je nach Komplexität des generierten Artworks.

### Bild-Auflösung
- 896 × 1280 Pixel (3:4 Seitenverhältnis)
- 250 KB - 2.0 MB Dateigrösse
- Wird als `.jpg` im Grok-Cache generiert → nach `.png` umkopieren

### Prompt-Bestandteile (müssen ALLE im Prompt sein)
1. **Style-Anweisung** (pastel watercolor, NOT photorealistic, etc.)
2. **Karten-Titel** (fett, gross)
3. **Affirmation** (darunter)
4. **Alle 4 Prompts** (nummeriert 1-4)

### Tipp: Prompt nicht zu lang
Grok kommt mit langen Prompts klar, aber extrem lange Texte (4 lange Prompts) können zu klein werden. Lieber die Prompts aufs Wesentliche kürzen für die Darstellung.
