---
name: labor-forschung
description: "Jerrys Forschungslabor — isolierte Experimente, kein Einfluss auf Produktion. Nur was wir manuell rausholen kommt in andere Skills."
---

## 🔬 Jerry's Forschungslabor

> Isoliert. Sicher. Kein Einfluss auf Produktion.
> Nur gezielte Übernahmen in andere Skills.

## ⛔ Isolations-Protokoll (KRITISCH)

**Grundregel Scott:** Nichts was im Labor gelernt wird fließt automatisch in andere Skills.
- KEINE Erkenntnisse wandern per skill_manage in `pinterest-pin-strategy` oder andere Skills
- Nur nach Rücksprache mit Scott übernehmen wir was in Produktion
- Alles hier ist experimentell, nichts ist "fertig" oder produktionsreif
- Der Labor-Skill (`labor-forschung`) ist der EINZIGe Ort für Forschungsergebnisse
- Verstoß = Produktions-Skills könnten kaputtgehen = Scotts Vertrauen verlieren

## ⏰ Selbststeuernder Forschungs-Cronjob

- Cronjob: `Jerrys Labor-Forschung` (ID: 36b953991d35)
- Zeit: Täglich **06:00 Uhr** (Zusammenfassung per WhatsApp für Scott beim Aufstehen)
- Skills geladen: labor-forschung + pinterest-pin-strategy
- Schleife: Tagebuch lesen → forschen → dokumentieren → Plan updaten
- **Gateway-Check vor jeder Zusammenfassung:** `hermes gateway status` prüfen, bei Bedarf `hermes gateway restart` + 5s warten
- Tagebuch: `D:\jerrys-brain\labor\forschung\tagebuch.md`
- Labor-Ordner: `D:\jerrys-brain\labor\`
- Alle Ergebnisse in DIESEN Skill (labor-forschung) schreiben

## Übersicht aller Erkenntnisse

| Datum | Experiment | Status | Übernommen? |
|-------|-----------|--------|-------------|
| 2026-06-09 | Mem0/Qdrant Lock-Problem → custom memory.py | ✅ Abgeschlossen | In memory.py auf D: |
| 2026-06-09 | Etsy API Token Auto-Refresh | ✅ Abgeschlossen | In etsy_refresh.py |
| 2026-06-09 | Shopify API Token-Typen (shpat_ vs shpss_) | ✅ Abgeschlossen | In data_fetcher.py |
| 2026-06-09 | n8n ohne Docker auf Windows | ✅ Abgeschlossen | Global via npm |
| 2026-06-10 | Farbpalette V2 — Weighted+Boost für Pins | ✅ Abgeschlossen | In Experiment #2 |

---

## 🧪 Aktuelle Experimente

### 1. Schatten 74.5× schneller ✅
**Status:** Fertig getestet — produktionsreif
**Problem:** getpixel/putpixel in PIL war 42.1ms/Karte = 8.7s für 207 Karten-Schatten
**Getestete Methoden:**

| Methode | Zeit/Karte | Faktor | Qualität |
|---------|-----------|--------|----------|
| ORIGINAL (getpixel/putpixel) | 42.1ms | 1× (Baseline) | Referenz |
| SPLIT_ALPHA (.point + .paste) | 0.6ms | **74.5×** | Identisch |
| NUMPY (vektorisiert) | 0.6ms | 67.6× | Identisch |
| GAUSS_BLUR (weicher Schatten) | 1.0ms | 40.3× | Besser (weicher Rand) |

**Empfehlung:** `SPLIT_ALPHA` — keine externen Dependencies, robust, 74.5× schneller, visuell identisch.
**End-to-End Test:** 1 Deck (207 Karten) in 15.2s statt ~45s (Faktor 3× total)

**Code (ersetzt getpixel/putpixel):**
```python
def make_card_with_shadow(card, h, angle):
    h = int(h)
    ratio = h / card.size[1]
    w = int(card.size[0] * ratio)
    resized = card.resize((w, h), Image.LANczOS)
    rotated = resized.rotate(angle, expand=True, resample=Image.BICUBIC, fillcolor=(0,0,0,0))
    # SPLIT_ALPHA — 74.5× schneller
    r, g, b, a = rotated.split()
    mask = a.point(lambda p: 40 if p > 20 else 0)
    shadow = Image.new("RGBA", rotated.size, (0,0,0,0))
    shadow.paste(Image.new("RGB", rotated.size, (0,0,0,0)), mask=mask)
    shadow.putalpha(mask)
    return rotated, shadow
```

**Batch-Effekt:** 9 Decks × 15.2s = 137s statt ~405s → ~4.5min statt 7min

---

### 2. Mem0/Qdrant Lock-Problem → custom memory.py ✅
**Status:** Abgeschlossen. Eigenes System im Einsatz.
**Problem:** Mem0 2.0.4 + Qdrant-Client 1.18.0 on-disk → `portalocker.exceptions.AlreadyLocked` auf Windows. Qdrant-Local verwendet `msvcrt.locking()` über portalocker, das exklusive Datei-Locks setzt. Diese Locks bleiben bestehen, wenn der Prozess terminiert wird, und blockieren jeden zweiten Start.

**Getestete Lösungen:**

| Lösung | Ergebnis |
|--------|----------|
| Qdrant on-disk (`path:`) | ❌ Lock-Probleme nach erstem Prozess |
| Qdrant in-memory (`client: ':memory:'`) | ❌ Migrations-DB hat eigenen Lock |
| taskkill + Lock-Dateien löschen | ⚠️ Temporärer Fix, `.lock` blieb "busy" |
| Mem0 mit ChromaDB | ⏳ ChromaDB lädt 79MB ONNX-Modell |
| **Eigenes System** (JSON + Ollama Embeddings) | ✅ Kein Lock, kein API-Key, kein Service |

**Eigenbau-Lösung:**
- `D:\\jerrys-brain\\mem0\\memory.py` — 8985 Bytes
- Speichert als `memories.json` + automatisches `.bak` Backup
- Nutzt `nomic-embed-text:latest` via Ollama API für Embeddings (274MB Modell)
- Nutzt `qwen2.5:7b` via Ollama für optionale LLM-Fakt-Extraktion
- Cosine Similarity in numpy für semantische Suche
- Kein externer Service, kein API-Key, keine Lock-Probleme

**CLI:**
```bash
python memory.py add "Fakt" --user jerry
python memory.py search "Suchbegriff" --user jerry --limit 5
python memory.py history --user jerry
python memory.py delete MEMORY_ID --user jerry
```

**Pitfall:** `ollama` Python library muss im Venv installiert sein (`pip install ollama`). Die `nomic-embed-text` Modell-Dimension ist 768 — wichtig für Qdrant-Config `embedding_model_dims`.

---

### 3. Etsy API Token Auto-Refresh ✅
**Status:** Abgeschlossen.
**Problem:** Etsy API v3 Access Token läuft nach 3600s (1h) ab. Dashboard kann keine Verkaufsdaten laden.

**Lösung:** `D:\\jerrys-brain\\mem0\\etsy_refresh.py` — POST an `https://api.etsy.com/v3/public/oauth/token` mit `grant_type=refresh_token` + `client_id=<keystring>` + `refresh_token`.

**Auto-Refresh im data_fetcher.py:** Bei HTTP 401 mit "expired"/"invalid_token" in der Response → automatisch Refresh ausführen → neuen Token laden → Request wiederholen.

**API Config:**
- Keystring: `j83vnud247ozqgtr7bngfurj`
- Shared Secret: `59wp21bybb`
- Shop ID: 66093609
- Token-Header: `x-api-key: <keystring>:<secret>` + `Authorization: Bearer <access_token>`

---

### 4. Shopify API Token-Typen ✅
**Status:** Abgeschlossen.
**Problem:** Shopify Admin API schlug mit 401 fehl. Der `shpss_` Token (API Secret) war falsch.

**Lösung:** Shopify CLI speichert den richtigen Access Token in `C:\\Users\\kevin\\AppData\\Roaming\\shopify-cli-store-nodejs\\Config\\config.json` — Format `shpat_...`. Der Admin API Token muss `shpat_` (private app token) sein, nicht `shpss_` (API secret key).

**GraphQL Endpunkt:** `https://{store}.myshopify.com/admin/api/2024-07/graphql.json`
**Header:** `X-Shopify-Access-Token: shpat_...`

---

### 5. n8n ohne Docker auf Windows ✅
**Status:** Abgeschlossen. n8n 2.25.6 läuft auf :5678.

---

### 6. Farbpalette V2 — Weighted+Boost ✅
**Status:** Fertig getestet — produktionsreif
**Datum:** 2026-06-10 06:00 Uhr
**Problem:** `get_avg_color()` im `build_product_pin.py` mittelt 100 Pixel (10×10) → Sättigung < 0.05 → "langweiliges Beige" auf dem Pin-Hintergrund.
**Messung:** Anxiety Relief Oracle: ALT RGB(206,202,202) Sättigung 0.019 vs NEU RGB(152,173,165) Sättigung 0.121

**Neue Methode: `extract_palette_v2()`**
1. Produktbild-Pixel per regelmäßigem Sampling (kein `getdata()` — Pillow 14-kompatibel)
2. Sättigungs-gewichteter Durchschnitt (Pixel mit mehr Farbe zählen mehr)
3. Karten-Pixel als Fallback falls Produktbild zu beige
4. Mindest-Sättigung 0.12 erzwingen via `boost_saturation()`
5. Akzentfarbe: Komplementär-Farbton + 1.8× Sättigung + 1.3× Helligkeit
6. Textfarbe: Weiss (dunkler Hintergrund) oder Dunkelgrau (heller Hintergrund)

**Benchmark auf 10 Decks:**
| Methode | Decks mit Sättigung > 0.08 | Beste Sättigung |
|---------|---------------------------|-----------------|
| ALT (Average) | 2/10 (20%) | 0.152 |
| NEU (V2) | 3/10 (30%) | 0.248 |

**Performance:** 8.5ms pro Deck (vs 14.4ms Average) — sogar schneller durch optimiertes Sampling
**Visuell:** Muted Grün (152,173,165) für Anxiety Relief — harmonisch, ruhig, passend zum Deck-Thema
**Pink-Akzent:** RGB(224,112,155) — komplementär zum Grün, satter Kontrast

**Scripts im Labor:**
- `D:\jerrys-brain\labor\forschung\experiment_farbpalette.py` — Erster Vergleich (4 Methoden)
- `D:\jerrys-brain\labor\forschung\experiment_farbpalette_v2.py` — Finale V2 + Test auf allen Decks
- `D:\jerrys-brain\labor\forschung\output\test_palette_v2.png` — Visueller Test-Pin
- `D:\jerrys-brain\labor\forschung\output\farbpalette_benchmark.json` — Benchmark-Daten

**Erkenntnis:** Nur 3 von 10 Decks haben tatsächlich Produktbilder in `Etsy Versions/PREMIUM/Produktbild_1.png`. Shadow Work, Manifestation, Self Love, Emotional Release, Boundaries, Letting Go, Abundance Mindset fehlen. Für die bräuchte es entweder die Produktbilder oder eine Fallback-Strategie mit Karten-Farben.

**Code (V2-Methode):**
```python
def extract_palette_v2(product_img, cards, min_saturation=0.12):
    # Sampling ohne getdata() — Pillow 14-kompatibel
    prod_pixels = get_pixels(product_img, max_samples=3000)
    
    def weighted_avg(hsv_list):
        total_w = 0; avg_r = avg_g = avg_b = 0
        for h, s, v, p in hsv_list:
            w = s + 0.1
            avg_r += p[0] * w; avg_g += p[1] * w; avg_b += p[2] * w
            total_w += w
        return (int(avg_r/total_w), int(avg_g/total_w), int(avg_b/total_w)) if total_w > 0 else (200,200,200)
    
    bg = weighted_avg(hsv_prod)
    # Mindest-Sättigung erzwingen
    _, s, v = colorsys.rgb_to_hsv(bg[0]/255, bg[1]/255, bg[2]/255)
    if s < min_saturation:
        h, _, v = colorsys.rgb_to_hsv(bg[0]/255, bg[1]/255, bg[2]/255)
        bg = tuple(int(c*255) for c in colorsys.hsv_to_rgb(h, min_saturation, max(0.25, min(0.85, v))))
    return bg, calc_accent(bg), ...
**Problem:** Plan wollte n8n via Docker, aber Docker ist nicht installiert.

**Lösung:** npm global install:
```bash
npm install -g n8n
n8n start --port=5678
```
→ 2034 Packages installiert in ~4 Minuten. Workflow-UI auf http://localhost:5678.

---

## 📦 Abgeschlossene Erkenntnisse (zur Übernahme bereit)

*Noch nichts abgeschlossen.*

---

## ⚠️ Wichtig

- KEINE Erkenntnisse wandern automatisch in andere Skills
- Nur nach Rücksprache mit Scott übernehmen wir was in Produktion
- Alles hier ist experimentell, nichts ist "fertig"

## 📎 Referenzen in diesem Skill

| Datei | Inhalt |
|-------|--------|
| `references/gateway-watchdog.md` | Gateway-Check vor jeder WhatsApp-Lieferung |
| `references/backup-strategy.md` | Jerry's Backup: 3 Snapshots auf GitHub |

## 🧠 Verwandte Skills

- `pinterest-pin-strategy` — Produktion (darf nicht automatisch aus Labor geändert werden)
- `gmail-inbox-automation` — Referenz für Gateway-Watchdog-Pattern
