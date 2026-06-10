---
name: etsy-draft-listing-automation
description: Etsy listing text-content generator for manual browser workflow. Prepares copy-paste-ready listing data (title, description, tags, price) for digital download products. API draft creation is structure-only (no file upload). See references/digital-files-limitation.md
---

# Etsy Listing Content Generator (German Shop)

> **⚠️ ZWEI GETRENNTE LIMITATIONEN (Stand Juni 2026):**
>
> **1. ✅ `listing_type` + `type` Fix (gelöst):** Der ursprüngliche API-Call hatte NUR `listing_type: "download"`. Etsy braucht aber BEIDE Felder — `listing_type: "download"` + `type: "download"`. Ohne `type` behandelt Etsy das Listing als physisches Produkt (verlangt Versandprofil, Gewicht). **Seit 2026-06-08: Beide Felder werden gesetzt → API erstellt korrekte digitale Drafts.**
>
> **2. ❌ Digital File Upload via API (ungelöst — API-Limit):** Etsy API v3 erlaubt KEINEN Upload von digitalen Dateien (PDFs, Zips). Das ist eine bekannte API-Beschränkung, kein Konfigurationsproblem. Dateien müssen manuell im Browser hochgeladen werden.
>
> Siehe `references/etsy-api-workflow.md` für den vollständigen API-Call mit beiden Feldern.

This skill prepares listing content for German digital download products on Etsy (Shop: vpdeDigital).
Der primäre Workflow: **Text-Inhalte generieren → Kevin pastet in den Browser → Kevin lädt Dateien hoch**.

## Prerequisites

- **API-Token:** `D:\\jerrys-brain\\data\\credentials\\etsy_token.json`
- **API-Credentials:** `D:\\jerrys-brain\\data\\credentials\\etsy_api.md`
- **Shop-ID:** 66093609, **Taxonomy:** 1138
- **Text-Datei** mit Title, Description, Tags, Price muss bereit sein

## Primary Workflow — Text Content Generation (für manuelle Browser-Erstellung)

Da API-Erstellte Drafts im Browser keine Digital-File-Upload-Sektion zeigen, ist der beste Workflow:

1. **Ich generiere** Title, Description, Tags, Price als fertigen Text
2. **Kevin öffnet** `https://www.etsy.com/your/shops/me/tools/listings/create` im Browser
3. **Kevin wählt** "Digitale Dateien" (oben, Karte anklicken)
4. **Kevin pastet** Title, Description, Tags, Price aus meiner Vorlage
5. **Kevin lädt** die PDFs hoch
6. **Kevin speichert** als Entwurf

Das erspart Kevin 80% der Tipparbeit — nur noch copy-paste + Datei-Upload.

## Erstellen eines API-Drafts (eingeschränkt)

> **⚠️ LIMITATION:** Ein API-erstellter Draft mit `listing_type: "download"` zeigt im Browser-Editor KEINE "Digitale Dateien"-Upload-Sektion. Du kannst nachträglich KEINE Dateien hinzufügen. Nur für physische Produkte oder reine Text-Struktur nutzen.
>
> Siehe `references/digital-files-limitation.md`.

### Step 1 — Token refreshen

Access tokens laufen nach 3600s ab. IMMER vorher refreshen (siehe `references/etsy-api-workflow.md`).

### Step 2 — Draft via API erstellen

Siehe `references/etsy-api-workflow.md` für den vollständigen API-Call mit curl.
Beide Felder setzen: `listing_type` und `type` auf `"download"`.

### Browser-Schritte (Kevin auf seinem Rechner)

Die folgenden Schritte führt Kevin manuell im Browser durch — DataDome blockt Browser-Automation von hier.

**Schritt 1 — Create Listing öffnen:**
`https://www.etsy.com/your/shops/me/tools/listings/create`
(NICHT `/sell/listings/new` — das gibt 404)

**Schritt 2 — "Digitale Dateien" auswählen** BEVOR irgendwas ausgefüllt wird.
Die dunkel umrandete Karte muss ausgewählt sein.

**Schritt 3-9 — Titel, Beschreibung, Tags, Kategorie, Preis ausfüllen:**
Ich generiere die fertigen Texte, Kevin pastet sie ein.

## Error Recovery

| Error | Cause | Fix |
|-------|-------|-----|
| API-Draft zeigt keine "Digitale Dateien"-Upload-Sektion | Etsy-API kann keine vollwertigen digitalen Drafts erstellen — selbst mit korrekten Feldern | Listing von Grund auf im Browser als "Digitale Dateien" erstellen. API nur für Text-Generierung. Siehe `references/digital-files-limitation.md` |
| Etsy behandelt Listing als physisch | `type` oder `listing_type` fehlt im API-POST | **Beide setzen:** `"listing_type": "download"` + `"type": "download"` |
| "Wann hergestellt?" Dropdown | Nicht via UI setzbar | JS: `sel.value='2020_2026'; sel.dispatchEvent(new Event('change', {bubbles:true}))` |
| "Kategorie" nicht gesetzt | Nicht bestätigt | Aus Top-Kategorien klicken |
| Preis leer | Falsches Dezimaltrennzeichen | Komma: 9,99 |
| Editor bleibt nach Speichern | Validierungsfehler | Rote Fehler-Links unten prüfen |
| 404 "Herrje!" | Falsche URL | `/your/shops/me/tools/listings/create` verwenden |
| 500 Internal Server Error on token refresh | Refresh token itself expired (happens after ~24h without re-auth) | Cannot refresh — must regenerate token via full OAuth flow. Run setup again with the etsy_token.json keystring:secret. See `references/etsy-token-refresh-and-data-fetching.md` |

## Quick Checklist (für manuelle Browser-Erstellung)

**Text-Vorbereitung durch API:**
- [ ] Titel generiert (max 140 Zeichen)
- [ ] Beschreibung mit Emojis generiert
- [ ] Alle 13 Tags generiert (je ≤20 Zeichen)
- [ ] Kategorie-ID 1138 notiert
- [ ] Preis (Komma!) und Stückzahl 999

**Kevin im Browser:**
- [ ] Create Listing aufgemacht
- [ ] "Digitale Dateien" ausgewählt (Karte)
- [ ] Meine Texte eingefügt
- [ ] PDFs hochgeladen
- [ ] Als Entwurf gespeichert
