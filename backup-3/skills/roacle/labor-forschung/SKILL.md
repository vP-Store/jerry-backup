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
| - | - | - | - |

---

## 🧪 Aktuelle Experimente

### 1. Schatten 10x schneller
**Status:** Geplant
**Problem:** getpixel/putpixel in PIL ist extrem langsam (~43s für 207 Karten)
**Ansätze:**
- ImageFilter.GaussianBlur + Alpha-Composite
- numpy-Array Operationen
- PIL.Image.paste mit alpha Maske
**Ergebnis:** Noch nicht getestet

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
