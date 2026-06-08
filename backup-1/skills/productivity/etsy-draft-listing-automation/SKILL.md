---
name: etsy-draft-listing-automation
description: Creates unpublished Etsy draft listings for German digital download products. Automates browser navigation, field filling, tag entry, category selection, price setting, and draft saving. Use for any Etsy listing creation task — even if the user just says "mach das Listing" or "Etsy Entwurf erstellen".
---

# Etsy Draft Listing Creator (German Shop)

> **⚠️ API-Methode bevorzugen (wenn möglich):** Siehe `references/etsy-api-workflow.md` — schneller, kein Browser nötig. Diese Skill hier = Browser-Fallback.

This skill automates creating an unpublished draft listing on a German-language Etsy shop for digital download products. Was originally adapted from `Desktop/etsy/etsy-draft-listing.skill`.

## Prerequisites

- **Token file:** `inventory/etsy_token.json` (see `references/token-file-discovery.md` for the file's current state and missing api_key gap)
- User must already be logged into Etsy (cannot enter passwords)
- An SEO text file must be ready with: Title, Description, Tags, Price
- Browser tools must be available

## Step 1 — Navigate to Create Listing

```
browser_navigate("https://www.etsy.com/your/shops/me/tools/listings/create")
```

⚠️ The URL `/sell/listings/new` returns a 404 "Herrje!" error. Always use `/your/shops/me/tools/listings/create`.

Wait 2 seconds, then confirm the editor loaded ("Neuer Artikel" heading visible).

## Step 2 — Select Article Type FIRST

Select "Digitale Dateien" BEFORE filling anything — this changes which fields are shown.

```
browser_snapshot → find "Digitale Dateien" → browser_click
```

Confirm the dark-bordered "Digitale Dateien" card is selected.

## Step 3 — Fill Title

Max 140 characters. Verify character counter.

```
browser_click on Titel field
browser_type "<SEO title (max 140 chars)>"
```

## Step 4 — Fill Description

Paste full description with emoji formatting.

```
browser_click on Beschreibung textarea
browser_type "<full description with emojis>"
```

## Step 5 — Fill Tags

Max 13 tags, each ≤20 characters. Add one at a time:

```
browser_click on Tags input
browser_type "<tag>"
browser_press "Enter"
```

Repeat for all 13. Confirm "Alle 13 verwendet" appears.

## Step 6 — Select Category

Use "Top-Kategorien" — faster than searching.

Look for "Tarot" or relevant category option. Confirm category path appears.

## Step 7 — Set "Wann wurde es hergestellt?" (JavaScript trick)

This dropdown is unreliable via UI. Use JavaScript:

```javascript
const sel = Array.from(document.querySelectorAll('select'))
  .find(s => Array.from(s.options).some(o => o.value === 'made_to_order'));
if (sel) {
  sel.value = '2020_2026';
  sel.dispatchEvent(new Event('change', { bubbles: true }));
  sel.dispatchEvent(new Event('input', { bubbles: true }));
}
```

Run via browser_console. Confirm "2020 - 2026" appears.

## Step 8 — Fill "Wie es hergestellt wird" radio buttons

Three groups — all must be set:

1. "Wer hat es gemacht?" → **"Ich war's"** radio
2. "Was ist es?" → **"Ein fertiges Produkt"** radio
3. "Wie wird dieser digitale Inhalt erstellt?" → **"Von mir geschaffen"** radio

Take a screenshot to confirm all three filled.

## Step 9 — Set Price and Quantity

**Price:** Use COMMA as decimal separator (9,99 not 9.99 — German locale)
**Quantity:** 999 (digital items are unlimited)

## Step 10 — Save as Draft

Click "Als Entwurf speichern". Wait 4 seconds.

**Success:** URL changes to `/your/shops/me/tools/listings` (listings overview).
**Failure:** Error message "Bitte behebe die folgenden Fehler" in red at bottom.

## Step 11 — Confirm Draft and Extract Listing ID

Filter by "Entwurf" status. Find the draft listing with correct title.

Click gear icon → "Bearbeiten" → Extract numeric ID from URL:
`https://www.etsy.com/your/shops/me/listing-editor/edit/<LISTING_ID>`

Public listing URL: `https://www.etsy.com/listing/<LISTING_ID>`

## Error Recovery

| Error | Cause | Fix |
|-------|-------|-----|
| "Wann wurde es hergestellt?" | Dropdown not set | Use JS method in Step 7 |
| "Kategorie" | Category not confirmed | Click from Top-Kategorien list |
| Preis field empty | Wrong decimal separator | Use comma: 9,99 |
| Page still shows editor | Validation errors | Check red error links at bottom |
| 404 "Herrje!" | Wrong URL | Use `/your/shops/me/tools/listings/create` |

## Quick Checklist

- [ ] Digitale Dateien selected
- [ ] Titel filled (max 140 chars)
- [ ] Beschreibung filled
- [ ] Alle 13 Tags gesetzt
- [ ] Kategorie selected from top-categories
- [ ] "Wann hergestellt?" = 2020 - 2026 (via JS)
- [ ] "Ich war's" selected
- [ ] "Ein fertiges Produkt" selected
- [ ] "Von mir geschaffen" selected
- [ ] Preis = 9,99 (comma!)
- [ ] Stückzahl = 999
