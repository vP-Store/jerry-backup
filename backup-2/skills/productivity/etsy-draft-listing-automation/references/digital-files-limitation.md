# Etsy API — Digital Files Upload Limitation

> Discovery session: June 8, 2026

## Core Finding

**API-created drafts CANNOT have digital files added via the Etsy browser editor.**

Even with both `listing_type: "download"` AND `type: "download"` set correctly in the API POST body, the resulting draft does NOT show the "Digitale Dateien" upload section in the browser editor.

## Why It Matters

1. You cannot switch a listing from "physical" to "digital" after creation
2. An API-created draft marked as `listing_type: "download"` still doesn't give you the digital-files upload UI
3. Therefore, the API can only create the text structure (title, description, price, tags) — not a functional digital product
4. Digital products with actual files must be created from scratch in the browser as "Digitale Dateien"

## Verified Behavior

| Action | Result |
|--------|--------|
| API POST mit `listing_type: "download"` + `type: "download"` | Draft erstellt, `listing_type: "download"` im Response ✅ |
| Browser: Draft öffnen | Keine "Digitale Dateien" Upload-Sektion ❌ |
| Browser: Listing-Typ ändern | Nicht möglich — kann nicht von physisch auf digital wechseln ❌ |
| Browser: Von Null "Digitale Dateien" auswählen | Upload-Sektion erscheint sofort ✅ |

## Konsequenz für Workflow

**API drafts sind nur für physische Produkte sinnvoll.** Für digitale Produkte:
- API kann Text-Inhalte generieren (zum Copy-Pasten)
- Das eigentliche Listing muss im Browser als "Digitale Dateien" von Grund auf erstellt werden
- Oder: Kevin macht alles manuell (seine Präferenz ab Juni 2026)
