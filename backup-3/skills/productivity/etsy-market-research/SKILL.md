---
name: etsy-market-research
title: Etsy Market Research & Product Strategy
description: >-
  Research Etsy competition, pricing, and product opportunities.
  Build master xlsx with product strategy across categories:
  Oracle Decks, Affirmation Cards, Workbooks, eBooks.
  Includes cross-selling strategy and product line planning.
category: productivity
triggers:
  - "neue produkte auf etsy"
  - "marktforschung etsy"
  - "master xlsx bauen"
  - "product expansion"
  - "research competition"
  - "was verkauft sich auf etsy"
  - "pricing strategie"
  - "preise recherchieren"
---

# Etsy Market Research & Product Strategy

## Trigger
Every time Scott asks about expanding the Etsy shop, researching new products, building a master xlsx, or checking competition.

## Overview
This skill covers the **strategic layer** of Etsy selling — researching what to sell, at what price, and how products relate to each other. The **technical listing workflow** (API drafts, browser upload) lives in the companion skill `etsy-draft-listing-automation`.

## Core Methodology: 4-Step Research Pattern

### Step 1 — Inventory Current Products
- Fetch all Etsy listings via API (see `etsy-draft-listing-automation` for token/curl)
- Extract: listing_id, title, price, state, url, tags, description
- Group by product line → each line has MINI/CORE/PREMIUM variants at $4.99/$9.99/$17.77
- Example: 10 Oracle Deck lines x 3 variants = 30 active listings

### Step 2 — Market Research per Category
Use web_search with these search patterns:

**For Affirmation Cards:**
site:etsy.com "affirmation cards printable" SEARCH_TERM
site:etsy.com "affirmationskarten" pricing
etsy market digital affirmation cards 2026 competition

**For Workbooks:**
site:etsy.com "shadow work journal" pricing
site:etsy.com "inner child workbook" bestseller
etsy workbook market spiritual healing 2026

**For eBooks:**
site:etsy.com "eBook" "anxiety" "healing" digital download
etsy printable therapy workbook competition 2026

For each category, extract:
- Total listings count (market size)
- Average price and median price (pricing anchor)
- Top-selling themes (what to build)
- Format conventions (page count, file types, sizes)
- Blue Ocean / saturation score
- Best-selling shops (who to study)

### Step 3 — Build Master xlsx with openpyxl
Create a comprehensive product master with these sheets:

| Sheet | Content | Header Color |
|-------|---------|-------------|
| Dashboard | Overview stats, key metrics, status | Gold #CDAF7D |
| Oracle Decks | All Etsy listings with IDs, prices, URLs | Blue #2196F3 |
| Affirmation Cards | Completed + planned decks, pricing | Green #4CAF50 |
| Workbooks (Ideen) | Concepts with page count, pricing, priority | Orange #FF9800 |
| eBooks (Ideen) | Concepts with page count, pricing, priority | Purple #9C27B0 |

Key xlsx conventions:
- dark_bg = PatternFill with fgColor='1a1a2e' for header rows
- Alternating row colors (white/light-gray) for readability
- freeze_panes = 'A2' on data sheets
- Conditional fills: light_green (completed), light_yellow (in progress)

### Step 4 — Product Line Strategy

#### 4 Product Types and Pricing

| Produkttyp | Einzelpreis | Bundle 3er | Bundle 5er | Seiten |
|-----------|-------------|-----------|-----------|--------|
| Oracle Decks | $4.99 / $9.99 / $17.77 | --- | --- | 33+ |
| Affirmation Cards (52 Ktn) | $4.99 | $9.99 | $14.99 | ~60 |
| Workbooks | $7.99-$8.99 | --- | --- | 50-80 |
| Kleine eBooks | $5.99-$7.99 | --- | --- | 20-30 |

#### Cross-Selling Strategy
Each product should reference its companion products:
- eBook body: "Vertiefe deine Reise mit dem [Deck Name] Oracle"
- Workbook body: "Perfekt in Kombination mit dem [Deck Name] Oracle Deck"
- Oracle Deck description: "Ergaenzend: [Thema] Workbook + eBook Bundle"

### Folder Structure Convention
```
~/Desktop/Rick Sanchez/Etsy Master/
  vpdeDigital_Product_Master.xlsx     -- DIE MASTER-DATEI
  _Research/
    01_Affirmation_Cards_Research.md
    02_Workbooks_Research.md
    03_eBooks_Research.md
    etsy_all_details.json             -- API-Rohdaten
  01_Oracle_Decks/                    -- PDFs fuer Etsy
  02_Affirmation_Cards/Ideen/produktideen.md
  03_Workbooks/Ideen/produktideen.md
  04_eBooks/Ideen/produktideen.md
```

## Marketplace Reference Data (Stand Juni 2026)

### Affirmation Cards
- 68,423 listings, 601 shops, 95% digital
- Average $5.37, Median $4.44
- Top themes: Self-Love, Badass/Sassy, Anxiety, Money, Kids
- Marktluecke: Deutsche Digital-Downloads (kaum Konkurrenz, nur 986 Ergebnisse)
- Format: 30-100 Karten, PDF, A4 zum Ausschneiden

### Workbooks
- Bestseller: Shadow Work (19.4k reviews, 311k sales)
- Sweet spot: 50-80 Seiten, $7.99
- Format: PDF in 3 Groessen (A4, US Letter, A5) + hyperlinked
- Top themes: Shadow Work, Inner Child, Anxiety, Anger, Boundaries

### eBooks
- Sweet spot: 20-30 Seiten, $5.99-$7.99
- Do NOT use EPUB - Etsy ist 95%+ PDF
- Workbooks outsell pure ebooks 3:1
- Hybrid-Strategie: Etsy PDF -> spaeter Amazon KDP EPUB

## Multi-Source Research Merging

When research comes from **multiple agents** (e.g., Grok's Drive file + own web research + API data), merge the best of each source:

### From Grok / AI Partners (Drive XLSX)
- Extract the **20 unique themes** (ignore copy-paste duplicates)
- Keep: SEO keywords, price suggestions, theme names, target audience
- Discard: Template descriptions ("Embark on a compassionate journey..."), repeated rows
- Always verify pricing against real Etsy data — Grok's prices tend to be 10-20% higher than market median

### From Own Web Research
- Etsy API listings provide real market data (actual listings, prices, URLs)
- Web search provides competitor names, review counts, sales volumes
- This is the **authoritative layer** — use it to validate/correct AI partner data

### Merge Pattern
1. Start with API data (what YOU already sell)
2. Add AI partner's theme suggestions (what you COULD sell)
3. Cross-reference pricing with web research (what it SHOULD cost)
4. Build final xlsx with priority ratings (Hoch/Mittel/Niedrig)

## Google Drive Integration for Research

Research xlsx files and visual references are shared via Google Drive (service.vpstore@gmail.com).

### Setup
- Token: `C:\Users\kevin\AppData\Local\hermes\google_token.json`
- Client secret: `C:\Users\kevin\AppData\Local\hermes\google_client_secret.json`
- API script: `C:\Users\kevin\AppData\Local\hermes\skills\productivity\google-workspace\scripts\google_api.py`
- Set shorthand: `GAPI="python /c/Users/kevin/AppData/Local/hermes/skills/productivity/google-workspace/scripts/google_api.py"`

### Common Operations
```bash
# Search files
$GAPI drive search "filename keyword" --max 10

# Download to local
$GAPI drive download FILE_ID --output "/c/path/to/file.xlsx"

# List folder contents
$GAPI drive search "mimeType='application/vnd.google-apps.folder'" --raw-query --max 20

# Download all images from a folder reference
$GAPI drive download IMAGE_ID --output "/c/path/to/image.jpg"
```

### Important: Windows Path Note
On this Windows setup, the google-workspace skill scripts live under `AppData\Local\hermes\skills\` — NOT under `~/.hermes/` or `$HOME/.hermes/`. Always use the full AppData path in the GAPI shorthand.

## Workbook Layout Specifications (from Visual References)

When building workbooks, use these specifications derived from the design reference images:

### Format & Dimensions
| Element | Spec |
|---------|------|
| Page size | **A5 Portrait** (784×1168px, ~190 DPI) |
| Cover | 784×1168px, illustrated, ~330KB JPEG |
| Inside pages | 784×1168px, ~200-300KB each |
| iPad/device mockup | Landscape 1168×784px |
| Double-page spread | Landscape 1168×784px |

### Page Types in a Workbook
1. **Cover** — Illustrated title page, product name + theme
2. **Inside Prompt Page** — Journal prompts with writing space
3. **Detailed Prompt Page** — Longer exercises, guided reflection
4. **30-Day Tracker** — Daily checkboxes, mood/habit tracking grid
5. **Weekly Reflection** — Week overview + highlights + insights
6. **Meditation Reflection Spread** — Double-page for meditation/journaling
7. **Section Divider** — Chapter break with title + decorative element
8. **Ritual/Self-Care Page** — Step-by-step ritual guide + reflection

### Color Palette
- **Primary:** Warm cream/beige (RGB 235-250 range)
- **Accent:** Soft pastel (muted pinks, lavenders, sage greens)
- **Text:** Dark warm gray (not pure black)
- **Style:** Feminin, weich, hell — no dark mode, no saturated colors

### File Format
- Print version: PDF (A5)
- Digital version: Hyperlinked PDF for GoodNotes/Notability
- Bonus: Fillable PDF with form fields for tablet users

### Section Structure (per workbook)
```
1. Welcome & How to Use
2. Section 1: [Theme] Foundations (with dividers)
3. Daily/Weekly Prompts
4. 30-Day Tracker
5. Reflection Pages
6. Rituals & Practices
7. Closing / Integration
```

## Delegation Pattern for Parallel Research

Use `delegate_task` with parallel `tasks` array (up to 3 concurrent):

```python
tasks = [
    {"goal": "Research AFFIRMATION CARDS on Etsy...", "toolsets": ["web"]},
    {"goal": "Research WORKBOOKS on Etsy...", "toolsets": ["web"]},
    {"goal": "Research EBOOKS on Etsy...", "toolsets": ["web"]},
]
```

Each subagent gets `["web"]` toolsets only — they search, extract, and return summaries. Merge results manually after all 3 return.

## High Conversion Guide Integration (from Grok's Drive file)

When a `High_Conversion_Guide_Spiritual_Products.xlsx` is available (from Google Drive), merge its insights:

### Key Sheets to Reference

| Sheet | Content | How to Use |
|-------|---------|------------|
| Conversion_Checklist | 42-point pre-launch QA | Run through before every new listing goes live |
| Listing_Optimization | Title formula + description template + photo order | Copy the exact structure for every listing |
| SEO_Keywords | 7 theme-specific keyword sets | Extract 13 Etsy tags per product from here |
| Pricing_Bundles | Bundle pricing rules ($7.99-$16.99 workbooks) | Set WB pricing at $9.99, bundles at 20-30% discount |
| Visual_Mockup_Guide | Pastel palette, watercolor, iPad mockups | Matches the Visual References images exactly |
| Mistakes_to_Avoid | 9 common conversion killers | Check every listing against this list |

### Conversion Checklist (Critical Items)

**Always verify before upload:**
- Title 140+ chars with primary + secondary keywords
- First 2-3 sentences hook with emotional benefit
- "What's included" bullet list in description
- 13 relevant Etsy tags (broad + long-tail mix)
- 8-10 high-quality photos per listing
- First photo = lifestyle/cover mockup (NOT plain cover)
- iPad/GoodNotes mockup included (critical in 2026)
- Language: gentle, trauma-informed, compassionate
- Bundle options visible (workbook + cards at 20-30% off)

### Listing Title Formula
```
[Main Benefit/Theme] + [Format] + [Key Features] + [Keywords]
```
Example: "Inner Child Healing Workbook | 80+ Gentle Prompts, Rituals & Trackers | Printable GoodNotes"

### Description Structure (6 paragraphs)
1. **Hook** (emotional benefit + who it's for + transformation promise)
2. **What's Inside** (bullet list of exact contents)
3. **How to Use + Formats** (Printable + GoodNotes)
4. **Perfect For** (empaths, sensitive women, healers...)
5. **Bundle / Cross-sell** (pairs with matching Oracle Deck)
6. **Gentle CTA** ("Take it at your own pace. Add to cart...")

### Pricing Rules
- Never under $6.99 for workbooks (signals low quality)
- End with .99 (psychology)
- Show crossed-out original price
- Test $1-2 variations
- Bundles: 20-35% discount feels like "no-brainer"

### Language DOs and DON'Ts
| DO use | DON'T use |
|--------|-----------|
| gentle, compassionate | fix your broken, destroy your ego |
| at your own pace, safe space | tough love, overcome your flaws |
| trauma-informed | harsh shadow work language |
| instant digital download | (omitting format info) |
| Printable + GoodNotes optimized | (only mentioning printable) |

## Jerry's Brain Dashboard Maintenance

Jerry's Brain Dashboard is a Streamlit app running on **port 8501**:
- Script: `D:\jerrys-brain\dashboard\dashboard.py`
- Data fetcher: `D:\jerrys-brain\dashboard\data_fetcher.py`
- Launch via: `D:\jerrys-brain\01_Dashboard.bat`
- Graph server (port 5000): `D:\jerrys-brain\web\serve.py`

### Common Issues & Fixes

| Symptom | Cause | Fix |
|---------|-------|-----|
| Port 8501 not responding | Streamlit not started | `cd /d/jerrys-brain/dashboard && start /min "" "D:\jerrys-brain\dashboard\venv\Scripts\streamlit.exe" run dashboard.py --server.port 8501 --server.headless true` |
| Port 5000 not responding | Graph HTTP server down | `start /min "" pythonw D:\jerrys-brain\web\serve.py` |
| JSONDecodeError on startup | Empty cache file | Clear cache: `echo "{}" > /d/jerrys-brain/dashboard/cache/shopify_stats.json` (and similarly for other cache files) |
| "Dashboard lädt nicht" | Check both ports, clear cache, restart Streamlit | Run `01_Dashboard.bat` or restart both services manually |
| Etsy data not showing | Token expired + refresh failed (HTTP 500) | The refresh_token itself expires. Regenerate via OAuth: `curl -X POST "https://api.etsy.com/v3/public/oauth/token" -d "grant_type=refresh_token" -d "client_id=<KEY>" -d "refresh_token=<TOKEN>"` |
| Shopify data showing 0 products | Shopify store (vp-store.de) has NO Oracle Decks live — only 57 clothing items | This is expected. The "Digitale Produkte" collection exists but is empty. |

### Cache Architecture
- Path: `D:\jerrys-brain\dashboard\cache\`
- TTL: 300s (5 minutes)
- Files: `etsy_receipts.json`, `etsy_shop.json`, `shopify_products.json`, `shopify_stats.json`
- Empty cache files cause JSON decode errors on startup
- Fix: `echo "{}" > cache/filename.json` for each empty file

### Python Environment
- Dashboard uses its own venv: `D:\jerrys-brain\dashboard\venv\Scripts\`
- NOT the mem0 venv, NOT the global python
- Streamlit path: `D:\jerrys-brain\dashboard\venv\Scripts\streamlit.exe`

## User Preferences (Scott)

- **"Drive" means Google Drive** — immer. Wenn Scott "Drive" sagt, meint er Google Drive (service.vpstore@gmail.com), nicht lokale Laufwerke. Nie nachfragen.
- **Antwort-Stil** (Scott): Kurz, direkt, visuell. Keine langen Erklärungen. Tabellen und Emojis sind gut.
- **Sofort handeln** — nicht erst "soll ich?" fragen. Lieber machen und dann zeigen.
- **Englische Titel für Etsy** — Produkte auf Englisch listen (größerer Markt), aber deutschsprachige Affirmation Cards als Nischen-Chance sehen.
- **Einverständnis vor Build** — bei neuen Produktlinien (Workbooks, eBooks) erst Research vorlegen, dann nach Build-Freigabe fragen.

## Pitfalls
- Do NOT bundle market research with listing creation -- use etsy-draft-listing-automation for API steps
- Etsy API token expires every 3600s -- refresh before any data fetch; after ~24h the refresh_token itself may 500
- The master xlsx lives on the Desktop under Etsy Master/ -- not in jerrys-brain
- Pricing must use comma decimal (9,99) for Etsy Germany, but dot (4.99) in API JSON
- Workbook research repeatedly found the same 5 dominant shops (CounsellorCronan, MyLunarSoul, JournalsWithDragons, KOREHealing, MaliyaStudio) -- they set price expectations
- Grok's research files often have copy-paste duplicates (20 unique themes x10 = "200" products) — always deduplicate before using
- When downloading from Google Drive, use the full Windows AppData path for GAPI, not $HOME/.hermes
- Vision_analyze may fail (401) on this setup — use PIL/Image as fallback for image analysis
- Dashboard cache can get corrupted (empty JSON) — always check before debugging further
- When using `background=true` for Streamlit, set `notify_on_complete=false` — it's a long-lived server, not a bounded task

## References
- references/affirmation-cards-market-research.md -- Full Etsy market data for affirmation cards
- references/workbook-market-research.md -- Full Etsy market data for workbooks
- references/ebook-market-research.md -- Full Etsy market data for small eBooks
- references/workbook-visual-specs.md -- A5 layout specifications from reference images
