---
name: pinterest-marketing
description: "Prepare and post Oracle Deck Pins on Pinterest. Covers pin design (1000x1500px 2:3), SEO-optimized titles/descriptions (no hashtags - 2026 rule), roacle asset workflow (Etsy scan -> copy images -> queue pins -> xlsx inventory), and API posting when pins:write key is available. Supports vp-store.de Oracle Decks."
version: 1.1.0
author: Jerry Smith
metadata:
  hermes:
    tags: [pinterest, social-media, marketing, oracle-decks, etsy]
    related_skills: [canva-oracle-card-builder, canva-mcp-designer, image-upscaling]
---

# Pinterest Marketing für Oracle Decks

## Overview
Vorbereiten und Posten von Pinterest Pins für vp-store.de Oracle Decks.
Alle Dateien leben in **meinem Zuhause**: `D:\jerrys-brain\pinterest-pins\`
— die Festplatte gehört mir, aber die Inhalte gehören Scott und mir gemeinsam.

## Pinterest Pin Best Practices 2026

### Bild-Format (das Wichtigste!)
| Eigenschaft | Pflicht |
|---|---|
| **Format** | **2:3 (1000x1500px)** — vertikal |
| **Inhalt** | Oracle-Card-Mockup oder Kartenmotiv + Text-Overlay |
| **Text-Overlay** | Deck-Name + Benefit |
| **Farben** | Deck-Farben — wiedererkennbar |

### Titel (SEO-kritisch)
- **40-50 Zeichen**
- Keyword vorne, Marke hinten:
  - "Anger & Resentment Release Oracle - Healing Cards"
- Keine Clickbait — Pinterest mag klare Beschreibungen
- Sprache: **Englisch** (alle aktuellen roacle-Produkte)

### Beschreibung (150-300 Zeichen)
- **KEINE Hashtags!** — Pinterest stuft sie als Spam ein (offiziell seit 2022/23)
- Stattdessen: Keywords natürlich in Sätzen einweben
- Texte aus `ETSY_LISTINGS_ALL_VERSIONS.txt` im Produkt-Ordner entnehmen — auf 150-300 Zeichen kürzen
- Beispiel: *"Release what weighs you down with the Anger & Resentment Release Oracle Deck. This digital healing card deck helps you process anger, let go of resentment, and find emotional freedom."*

### Link
- **Prio 1:** Etsy Listing URL
- **Prio 2:** vp-store.de (in Beschreibung erwähnen)

### Board
- In ein passendes Board posten (z.B. "Oracle Decks for Healing")

## 3 Pin-Typen für Oracle Decks

1. **Produkt-Pin** — Front Cover + Deck-Titel -> Link zu Etsy
2. **Inspirations-Pin** — Einzelkarte aus Cards/ mit Botschaft -> Link zu Etsy
3. **How-to-Pin** — "How to use Oracle Cards for Healing" (Education, rankt gut)

## Ordnerstruktur (mein Zuhause)

```
D:\jerrys-brain\pinterest-pins\
├── vorlagen\        # Canva-Vorlagen, Bild-Formate, Styleguides
├── bilder\          # Kopierte Bilder für Pins (sortiert nach Deck)
├── queue\           # Fertig vorbereitete Pins (warten auf API-Key)
├── gepostet\        # Archiv bereits geposteter Pins
└── pinterest-pin-inventory.xlsx  # Übersicht aller Pins + Decks
```

## Workflow: Pin Creation (roacle-Projekt)

### Schritt 0: roacle-Ordner kennen

Siehe `references/roacle-ordner-struktur.md` für vollständige Detail-Struktur.

Kern-Quellen pro Deck:
- `Front Cover.jpg` (784x1168) -> Produkt-Pin
- `Cards/*.jpg` (784x1168) -> Inspirations-Pins
- `Etsy Versions/ETSY_LISTINGS_ALL_VERSIONS.txt` -> Texte
- `Etsy Versions/0601.mp4` -> Video-Pin (optional)

### Schritt 1: Etsy Shop scannen

```
web_extract("https://www.etsy.com/shop/vpdeDigital")       # Produktliste
web_extract("https://www.etsy.com/search?q=<DECK>+vpdeDigital")  # Listing-URLs
```
DataDome blockt den Browser — web_extract (HTTP, kein JS) kommt durch.

### Schritt 2: Bilder kopieren

Nach `D:\jerrys-brain\pinterest-pins\bilder\<DECK> - Product v3\`:
- `produkt-cover.jpg` <- Front Cover
- `inspiration-1.jpg` <- erste Karte aus Cards/
- `inspiration-2.jpg` <- zweite Karte aus Cards/

**Python nutzen** für Dateioperationen — Bash hat Probleme mit & und - in Pfaden.

### Schritt 3: Pin-Markdown-Dateien in queue/ erstellen

Pro Pin eine .md-Datei `queue/<DECK>/NNN-type.md`:

```yaml
---
type: product|inspiration
deck: "Deck Name"
board: "Oracle Decks for Healing"
created: YYYY-MM-DD
---

**Title (N chars):** Keyword-rich title, 40-50 chars
**Description (N chars):** Keywords naturally. NO hashtags. 150-300 chars.
**Etsy Link:** https://www.etsy.com/listing/<ID>/...
```

### Schritt 4: xlsx-Inventory aktualisieren

Pfad: `D:\jerrys-brain\pinterest-pins\pinterest-pin-inventory.xlsx`

3 Sheets erforderlich:
| Sheet | Inhalt |
|---|---|
| Uebersicht | Alle Decks: Name, Etsy-Status, Tiers, Pin-Anzahl, Status, Link |
| <Deck Name> | Pin-Details: #, Type, Image, Title + Laenge, Description + Laenge, Etsy Link, Status |
| Vorlage & Legende | Feld-Erklaerungen |

Status-System: Queue (wartet auf API-Key) / Posted / Draft / Planned

### Schritt 5: Wiederholen

Nächstes Deck in der Liste — alphabetisch oder Reihenfolge aus xlsx.

### Schritt 6: Posten (wenn API-Key mit pins:write vorhanden)

- Pinterest API v5
- POST https://api.pinterest.com/v5/pins
- Headers: Authorization: Bearer {token}
- Content-Type: application/json
- Body: { title, description, board_id, media_source: {source_type: "image_url", content_type: "image/jpeg", data: "base64" }, link }
- Rate Limit: ~100 Requests pro Stunde (Standard)

### Schritt 7: Post-Archivierung

- Nach erfolgreichem Post: Pin aus `queue/` -> `gepostet/` verschieben
- Datum in .md und xlsx ergaenzen

## API Setup

### Read-Only Token (zum Testen)
Scopes: pins:read, boards:read, user_accounts:read, ads:read, catalogs:read
Reicht fuer: Boards auflisten, Pins lesen, Verbindung testen

### Write-Token (zum Posten)
Benötigt pins:write Scope
- App-ID und Client Secret muessen im Pinterest Developer Dashboard freigeschaltet sein
- Trial-Access kann 1-14 Tage dauern (manuelles Review)
- Token via OAuth oder App-Token-Fallback

## Fallstricke

1. **Hashtags sind tot (2026)** — Pinterest empfiehlt sie offiziell nicht mehr. Keywords natürlich in Sätzen.
2. **Trial-Access kann Wochen dauern** — besonders ueber Wochenenden/Feiertage. Solange vorbereiten (Bilder + Texte).
3. **Ohne Client Secret kein pins:write** — der geheime App-Schluessel wird erst nach Trial-Freischaltung sichtbar.
4. **Bild muss erreichbar sein** — Pinterest laedt das Bild vom Link. Lokale Dateipfade funktionieren nicht.
5. **Board-ID statt Board-Name** — die API braucht die numerische Board-ID. Vorher via GET /v5/boards abrufen.
6. **Rate Limits** — Pinterest hat strikte Limits. Bei Massen-Postings Pausen einlegen.
7. **DataDome blockt Browser, web_extract kommt durch** — fuer Etsy-Daten web_extract nutzen, nicht browser_navigate.
8. **Pfade mit & und — in Bash escapen** — Python nutzen fuer Dateioperationen auf roacle-Pfaden.
9. **xlsx muss 3 Sheets haben** (Uebersicht, Deck-Detail, Legende) — nicht weniger.
10. **Karten in Cards/ sind schon 2:3** — kein Resizing noetig. Produktbilder sind 2000x2000 quadratisch.

## Related
- `canva-oracle-card-builder` — fuer Pin-Bilder via Canva
- `image-upscaling` — Bilder vor dem Hochladen hochskalieren
- `canva-mcp-designer` — Alternative Canva-Anbindung
