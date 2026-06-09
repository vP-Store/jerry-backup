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

## Step 0 — Refresh OAuth Token (if access_token is expired)

Access tokens expire in 3600s (1h). Always refresh before creating a listing:

```bash
curl -s -X POST "https://api.etsy.com/v3/public/oauth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=refresh_token" \
  -d "client_id=<KEYSTRING>" \
  -d "refresh_token=<REFRESH_TOKEN>"
```

**Response (HTTP 200):**
```json
{
  "access_token": "1244715612.xxxxx...",
  "token_type": "Bearer",
  "expires_in": 3600,
  "refresh_token": "1244715612.yyyy..."
}
```

Save both new tokens to `etsy_token.json`.

## Step 1 — Parse ETSY_LISTINGS_ALL_VERSIONS.txt

Look for file pattern `Etsy Versions/ETSY_LISTINGS_ALL_VERSIONS.txt` with `===VERSION_START===` blocks.

Each block contains: `VERSION_ID`, `TITLE`, `DESCRIPTION`, `PRICE_EUR/USD`, `TAGS`, `FILES_INCLUDED`.

## Step 2 — Create Draft

```bash
curl -s -X POST "https://api.etsy.com/v3/application/shops/66093609/listings" \
  -H "x-api-key: j83vnud247ozqgtr7bngfurj:59wp21bybb" \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "TEST DRAFT - Oracle Deck Digital Download",
    "description": "...",
    "price": 4.29,
    "quantity": 999,
    "who_made": "collective",
    "when_made": "made_to_order",
    "listing_type": "download",
    "type": "download",
    "taxonomy_id": 1138,
    "shipping_profile_id": 307487199295,
    "tags": ["oracle", "tarot", "digital"],
    "should_auto_renew": false
  }'
```

**Success (HTTP 201):** Returns `listing_id`, `state: "draft"`, `listing_type: "download"`.

**🚨 CRITICAL:** Both `listing_type: "download"` AND `type: "download"` must be in the JSON body. Missing either one → Etsy treats as physical product (requires weight, shipping profile validation).

**🚨 Price format:** Use decimal numbers (4.29), NOT cents/divisor format. Etsy API accepts both.

## Step 3 — Verify Draft

```bash
curl -s "https://api.etsy.com/v3/application/listings/<LISTING_ID>" \
  -H "x-api-key: j83vnud247ozqgtr7bngfurj:59wp21bybb" \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

Check: `listing_type` must be `"download"`, `state` must be `"draft"`.

## Step 4 — Upload Images

```python
POST /v3/application/shops/{shop_id}/listings/{listing_id}/images
Multipart: image=<file> + rank=1|2|3
```

## Step 5 — Digital Files (ZIP + Video)

**API limitation:** Etsy API v3 does NOT support uploading digital files or videos. Must use browser automation or manual upload on Etsy.com.

## Verification

```bash
# Read single listing (GET, not under /shops/ path!)
curl -s "https://api.etsy.com/v3/application/listings/<LISTING_ID>" \
  -H "x-api-key: j83vnud247ozqgtr7bngfurj:59wp21bybb" \
  -H "Authorization: Bearer <ACCESS_TOKEN>"

# List shop listings (paginated)
curl -s "https://api.etsy.com/v3/application/shops/66093609/listings" \
  -H "x-api-key: j83vnud247ozqgtr7bngfurj:59wp21bybb" \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

**Verify these fields in the response:**
- `listing_type` → must be `"download"`
- `state` → must be `"draft"` (not `"active"`)
- `price.amount` / `price.divisor` → check EUR correct
- `shipping_profile_id` → may be `null` until digital files are uploaded

## Critical Rules

| Rule | Why |
|------|-----|
| **NEVER activate draft before digital files uploaded** | Listing goes live without products |
| Once activated → cannot return to "draft" | Only "edit" or "inactive" |
| Both `listing_type` + `type` = "download" | Missing one → Etsy treats as physical |
| **API draft shows NO "Digitale Dateien" upload section in browser** | Even with correct fields, Etsy UI hides the file upload area. Kevin uploads files manually. |
| Refresh token every hour | Access token expires in 3600s |
| `x-api-key: keystring:secret` with COLON | Without colon → "Shared secret required" |
| API DELETE requires `listings_d` scope | Token with `listings_w` alone cannot delete drafts |
