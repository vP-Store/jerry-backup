---
name: pinterest-pin-strategy
description: "Vollständige Pinterest Pin Production Pipeline für Oracle Decks. Strategie (2026) + technischer Build (lokal, kein Token). 10 Etsy Decks, 44 Pins erstellt."
---

# Pinterest Pin Strategy & Production Pipeline

> Stand: Juni 2026 — Alle Produkte Englisch. Keine Hashtags!

## 📐 Pin-Format

| Eigenschaft | Wert |
|---|---|
| **Bildformat** | **2:3 (2000×3000px)** — vertikal, PNG verlustfrei |
| **Dateiformat** | **PNG** (kein JPEG — Pixelbildung/Artefakte vermeiden) |
| **Auflösung** | Volle Auflösung, nie runterskalieren |

## 📝 SEO (Englisch)

- **Titel:** 40–50 Zeichen, Keyword vorne
- **Beschreibung:** 150–300 Zeichen, **KEINE Hashtags** (Pinterest stuft als Spam ein)
- **Keywords natürlich in Sätzen** einweben
- **Link:** Prio 1 = Etsy Listing, Prio 2 = vp-store.de (in Beschreibung erwähnen)

## 🔧 Product Pin — Technischer Build

Erzeugt: 2000×3000 PNG mit Karten-Fächer-Hintergrund

### Komponenten
1. **Produktbild in der Mitte** (aus `PREMIUM/Produktbild_1.png`)
2. **6 Reihen Karten-Fächer** (3 oben + 3 unten)
3. **Einheitliche Kartenhöhe:** 195px
4. **Hintergrundfarbe:** Dominante Farbe aus dem Produktbild

### Reihen-Konfiguration
```
Oben:
  Reihe 1 (hinten):  y=125,  Winkel -65° bis +65°,  gap=50px
  Reihe 2 (mitte):   y=260,  Winkel -48° bis +48°,  gap=62px
  Reihe 3 (vorn):    y=398,  Winkel -28° bis +28°,  gap=76px
Unten:
  Reihe 3 (vorn):    y=2602, Winkel +28° bis -28°,  gap=76px
  Reihe 2 (mitte):   y=2740, Winkel +48° bis -48°,  gap=62px
  Reihe 1 (hinten):  y=2875, Winkel +65° bis -65°,  gap=50px
```

### Natürliche Verteilung
- Variable Schrittweite (±25%)
- Zufälliger Winkel-Versatz (±2°)
- Zufälliger y-Versatz (±6px)
- Karten zufällig aus 29 gewählt (keine direkten Wiederholungen — gleiche Karten nebeneinander sieht künstlich aus)

### Häufige Build-Fehler

| Problem | Ursache | Lösung |
|---------|---------|--------|
| **Gestretchte Bilder** | Center-Crop von quadratisch (2000x2000) auf 2:3 (1000x1500) | **Letterbox-Ansatz:** Canvas 2000x3000 mit dominanter Hintergrundfarbe, Bild mittig platzieren. Nie croppen! |
| **Verpixelte Qualität** | JPEG-Kompression + Runterskalieren | **PNG verlustfrei speichern, volle Auflösung behalten** — Ausgabe 2000x3000 PNG |
| **Künstlicher Fächer** | Alle Karten gleicher Winkel, gleicher Abstand | Zufalls-Versatz ±2° bei Winkeln, ±25% bei Schrittweite, ±6px y-Versatz |
| **Hintergrund durchscheinend** | Zu wenige Karten, zu grosser Abstand | **Dicht packen:** Reihe 1 (hinten) gap=50px, Reihe 3 (vorn) gap=76px. ~200+ Karten total |
| **Bildinhalte abgeschnitten** | Crop statt Letterbox | **Nie croppen!** Quadratische Produktbilder immer in Letterbox setzen |

## 🧠 Workflow-Regel: Keine Rückfragen bei Go

Wenn Scott "mach es / mach fertig" sagt: **Keine Fragen, keine Zwischenberichte.**
Alles in einem Durchlauf erledigen, erst melden wenn der gesamte Job abgeschlossen ist.
Bei Batch-Jobs (alle Decks): automatisiert und ohne Einzel-Rückfragen durchziehen.

## ⚠️ Eiserne Regeln

1. **Niemals Originaldaten löschen/überschreiben** — immer kopieren, Kopie bearbeiten
2. **Niemals JPEG für Endprodukte** — nur PNG verlustfrei
3. **Volle Auflösung behalten** — nicht runterskalieren
4. **Kein Token-Verbrauch** — alles lokal mit PIL/Pillow

## 📁 Ordnerstruktur

```
D:\jerrys-brain\pinterest-pins\
├── queue/<Deck-Name>/<NNN>-<typ>-pin/
│   ├── pin.png / pin.jpg / pin.mp4      ← Bild/Video
│   └── pin.json                          ← Metadaten (title, desc, link, board)
├── bilder/                                ← Rohbilder (Kopien)
├── pinterest-pin-inventory.xlsx           ← Inventar aller Pins
├── build_product_pin.py                   ← Einzel-Script (python build_product_pin.py "Deck Name")
└── batch_build_all.py                     ← Batch für alle Decks
```

## 🎯 Pin-Typen pro Deck

1. **Produkt-Pin** (001) — 2000×3000 PNG mit Karten-Fächer
2. **Inspiration-Pin** (002) — Einzelkarte aus Cards/
3. **Inspiration-Pin** (003) — Einzelkarte aus Cards/
4. **Video-Pin** (004) — mp4 aus Etsy Versions/ (falls vorhanden)

## 📦 Batch Build

```bash
python build_product_pin.py "The Anxiety Relief Oracle"    # Einzeln
python batch_build_all.py                                   # Alle 9 Decks
```

Beide Scripts: `D:\jerrys-brain\pinterest-pins\`

## 🔬 Labor-Forschung

Details im Skill `labor-forschung`. Cronjob (ID: 36b953991d35) täglich **06:00** — Zusammenfassung per WhatsApp mit Gateway-Check.

## 🧠 Quellen

- Roacle-Kopie: `D:\jerrys-brain\data\roacle-kopie\roacle alles - Kopie\<Deck> — Product v3\`
- Etsy Shop: vpdeDigital — alle Produkte Englisch
- 29 Karten pro Deck (Cards/ Ordner), 3 Produktbilder pro Tier (MINI/CORE/PREMIUM)
- 10 Decks live auf Etsy, insgesamt 44 Pins in der queue
