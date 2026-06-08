# Etsy API v3 — Draft Listing Workflow

> **Prefer this over browser automation.** API is faster, more reliable, no navigation issues.

## Prerequisites

- **Token file:** `inventory/etsy_token.json` (source of truth)
- **Backup / Vault:** `D:\jerrys-brain\data\credentials\etsy_token.json` (Jerry's Brain credential vault)
- **API Info:** `D:\jerrys-brain\data\credentials\etsy_api.md` (keystring:secret + shop config)
- **Auth header:** `x-api-key: j83vnud247ozqgtr7bngfurj:59wp21bybb` (colon-format)
- **Shop ID:** 66093609 (vpdeDigital, EUR)
- **Shipping profile:** 307487199295 (Digital Downloads)
- **Taxonomy ID:** 1138 (Home & Living > Spirituality & Religion > Divination Tools)

## Step 1 — Parse ETSY_LISTINGS_ALL_VERSIONS.txt

Look for file pattern `Etsy Versions/ETSY_LISTINGS_ALL_VERSIONS.txt` with `===VERSION_START===` blocks.

Each block contains: `VERSION_ID`, `TITLE`, `DESCRIPTION`, `PRICE_EUR/USD`, `TAGS`, `FILES_INCLUDED`.

## Step 2 — Create Draft

```python
POST /v3/application/shops/{shop_id}/listings
{
    "title": "...",
    "description": "...",
    "price": 4.29,           # EUR, decimal
    "quantity": 999,
    "who_made": "collective",
    "when_made": "made_to_order",
    "listing_type": "download",    # CRITICAL: both required!
    "type": "download",            # CRITICAL: both required!
    "taxonomy_id": 1138,
    "shipping_profile_id": 307487199295,
    "tags": ["tag1", ...],         # max 13
    "should_auto_renew": False
}
```

## Step 3 — Upload Images

```python
POST /v3/application/shops/{shop_id}/listings/{listing_id}/images
Multipart: image=<file> + rank=1|2|3
```

## Step 4 — Digital Files (ZIP + Video)

**API limitation:** Etsy API v3 does NOT support uploading digital files or videos. Must use browser automation or manual upload on Etsy.com.

## Verification

```python
# Read single listing (NOT under /shops/ path!)
GET /v3/application/listings/{listing_id}

# List shop listings
GET /v3/application/shops/{shop_id}/listings
```

## Critical Rules

| Rule | Why |
|------|-----|
| **NEVER activate draft before digital files uploaded** | Listing goes live without products |
| Once activated → cannot return to "draft" | Only "edit" or "inactive" |
| Both `listing_type` + `type` = "download" | Missing one → Etsy treats as physical |
| Refresh token every hour | Access token expires in 3600s |
| `x-api-key: keystring:secret` with COLON | Without colon → "Shared secret required" |
