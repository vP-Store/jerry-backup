# Etsy API v3 OAuth Setup (PKCE Flow)

## Overview
Etsy's Open API v3 uses **PKCE OAuth** (Proof Key for Code Exchange). Unlike Pinterest's simple token generation, Etsy requires a code_verifier + code_challenge handshake.

## Prerequisites
- Existing Etsy App with API Key (keystring) + Shared Secret
- Redirect URI configured in the app (e.g. `https://localhost:3000`)
- Etsy seller account (vP-Store)

## OAuth Flow Step-by-Step

### 1. Generate PKCE Values (agent does this)

```python
import hashlib, base64, secrets

code_verifier = secrets.token_urlsafe(64)
code_challenge_hash = hashlib.sha256(code_verifier.encode("ascii")).digest()
code_challenge = base64.urlsafe_b64encode(code_challenge_hash).rstrip(b"=").decode("ascii")
```

**Important:** Save the `code_verifier` — it's needed in Step 5 to exchange for a token.

### 2. Build Authorization URL

```
https://www.etsy.com/oauth/connect
  ?response_type=code
  &redirect_uri=https://localhost:3000
  &scope=listings_r%20listings_w%20shops_r%20transactions_r
  &client_id=YOUR_API_KEY
  &state=roacle_etsy_connect
  &code_challenge=GENERATED_CODE_CHALLENGE
  &code_challenge_method=S256
```

**Scopes typically needed:**
| Scope | Purpose |
|-------|---------|
| `listings_r` | Read existing listings |
| `listings_w` | Create/update listings (required for bulk upload) |
| `shops_r` | Read shop info |
| `transactions_r` | Read sales data |

### 3. User Authorizes

- User opens the URL in browser (via terminal: `start msedge "https://..."`)
- Logs in to Etsy seller account
- Clicks "Grant access"
- Gets redirected to `https://localhost:3000/?code=XXXX...`

### 4. User Provides the Code

User copies the `code` parameter from the redirect URL and gives it to agent.

### 5. Agent Exchanges Code for Token (curl — VERIFIED WORKING)

**CRITICAL:** Use `Content-Type: application/x-www-form-urlencoded`, NOT JSON body. The Etsy token endpoint silently rejects JSON payloads.

```bash
curl -s -X POST "https://api.etsy.com/v3/public/oauth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=authorization_code" \
  -d "client_id=YOUR_API_KEY" \
  -d "client_secret=YOUR_SHARED_SECRET" \
  -d "code=THE_CODE_FROM_USER" \
  -d "code_verifier=THE_SAVED_CODE_VERIFIER" \
  -d "redirect_uri=https://localhost:3000"
```

**Response (success):**
```json
{"access_token":"xxx...","token_type":"Bearer","expires_in":3600,"refresh_token":"xxx..."}
```

**BEST PRACTICE — save output directly to file to avoid truncation:**
```bash
curl -s -X POST "https://api.etsy.com/v3/public/oauth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=authorization_code" \
  -d "client_id=YOUR_API_KEY" \
  -d "client_secret=YOUR_SHARED_SECRET" \
  -d "code=THE_CODE_FROM_USER" \
  -d "code_verifier=THE_SAVED_CODE_VERIFIER" \
  -d "redirect_uri=https://localhost:3000" \
  > /c/Users/kevin/Desktop/Rick\ Sanchez/inventory/etsy_token.json
```

**Token file location:** `C:\Users\kevin\Desktop\Rick Sanchez\inventory\etsy_token.json`

## Error: `invalid_grant` — "code has been used previously"

The OAuth code is **one-time use**. If the terminal output was truncated (showing only partial token), the code is still consumed. A second attempt with the same code always fails.

**Fix:** Run a fresh OAuth flow from Step 2. The same Pinterest app can be authorized multiple times — each re-auth generates a fresh code.

**Prevent:** Always pipe curl output directly to a file (see "BEST PRACTICE" above) so even if terminal truncates, the token is captured.

## Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `invalid_grant` | Code expired (5 min window) | Re-run auth flow |
| `invalid_request` | PKCE mismatch | Use same code_verifier from Step 1 |
| `redirect_uri_mismatch` | URL doesn't match app config | Check Redirect URI in Etsy dev app |
| 401 Unauthorized | Token expired | Use refresh_token for new access_token |

## API Authentication (all calls)

After obtaining a token, ALL Etsy API v3 calls require **two** headers:

```bash
-H "x-api-key: YOUR_API_KEY:YOUR_SHARED_SECRET"
-H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**BOTH are required.** The `x-api-key` must be in `keystring:secret` format (not just the keystring). If you pass only the keystring, Etsy returns:
```json
{"error": "Shared secret is required in x-api-key header."}
```

**Example — get user info:**
```bash
curl -s -H "x-api-key: KEY:SECRET" -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  "https://openapi.etsy.com/v3/application/users/me"
```

**Example — get shop listings:**
```bash
curl -s -H "x-api-key: KEY:SECRET" -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  "https://openapi.etsy.com/v3/application/shops/{shop_id}/listings?limit=50"
```

## API Quirks

### Listing Type is IMMUTABLE after creation

You **cannot** change `listing_type` (physical → download) via PATCH. The API returns 200 but the field stays unchanged:

```python
# This DOES NOT WORK — listing_type remains physical
requests.patch(f"/shops/{shop_id}/listings/{lid}", json={"listing_type": "download"})
```

**Workaround:** Delete and recreate the listing with the correct type. Etsy requires this at creation time.

### Uploading Digital Files

**⚠️ NOTE: The Etsy API v3 does NOT support uploading digital files programmatically.** The endpoint `POST /v3/application/shops/{shop_id}/listings/{listing_id}/digital-files` returns 404 for all listings (even active ones with `type=download`). Digital files (ZIPs, PDFs) must be added through the Etsy web interface at `etsy.com/your/listings` or via browser automation (login + navigate + upload).

Each listing can have multiple digital files. A listing with `type=download` but **zero digital files** sells as a product with nothing to download — this is a common issue with existing listings.
- Returns 200 + file array if files exist
- A listing with `type=download` but no digital files sells as a digital product with nothing to download

### Checking All Listings for Issues

Use the `/shops/{shop_id}/listings` endpoint to get all listings, then iterate to check each:
- `is_digital` field may be `None` even for download-type listings
- `listing_type`: `"download"` = digital listing, `"physical"` = physical goods
- Always check `/digital-files` for each listing to confirm files exist

## Creating Draft Listings (Digital Downloads)

### Required Parameters

When creating a digital download listing on Etsy, these parameters are **all required**:

| Parameter | Value | Notes |
|-----------|-------|-------|
| `title` | String (max 255 chars) | Should describe contents + PDF/digital nature |
| `description` | String | Full HTML/markdown-style description |
| `price` | Number (float) | In shop's currency (EUR for vP-Store) |
| `quantity` | 999 | Unlimited digital copies |
| `who_made` | `"collective"` | Shop policy — required |
| `when_made` | `"made_to_order"` | Digital = made_to_order |
| `listing_type` | `"download"` | Must be "download" for digital |
| **`type`** | **`"download"`** | **CRITICAL: BOTH `listing_type` AND `type` must be set to `"download"`. Just `listing_type` alone is silently ignored and the API treats it as physical.** |
| `taxonomy_id` | **1138** | Home & Living > Spirituality & Religion > Divination Tools |
| `shipping_profile_id` | **307487199295** | The "Digital Downloads" profile for shop vP-Store |
| `tags` | Array of strings (max **13**) | One tag per entry, no commas within tags |
| `should_auto_renew` | `false` | Don't auto-renew drafts |

### Creating the Listing (Python requests)

```python
import requests

shop_id = 66093609  # vP-Store
auth_key = "YOUR_API_KEY:YOUR_SHARED_SECRET"
headers = {
    "x-api-key": auth_key,
    "Authorization": f"Bearer {access_token}"
}

listing_data = {
    "title": "Anxiety Relief Oracle Deck — Calming Digital Cards | Instant Download PDF",
    "description": "Full description text here...",
    "price": 4.29,
    "quantity": 999,
    "who_made": "collective",
    "when_made": "made_to_order",
    "listing_type": "download",
    "type": "download",                    # ← BOTH required!
    "taxonomy_id": 1138,                   # Divination Tools
    "shipping_profile_id": 307487199295,   # Digital Downloads
    "tags": ["oracle deck", "anxiety relief", "digital oracle", ...],  # max 13
    "should_auto_renew": False,
}

r = requests.post(
    f"https://openapi.etsy.com/v3/application/shops/{shop_id}/listings",
    headers=headers,
    json=listing_data
)

if r.status_code in (200, 201):
    lid = r.json()["listing_id"]
    print(f"Draft created: https://www.etsy.com/listing/{lid}")
```

### Common Creation Errors

| Error | Cause | Fix |
|-------|-------|------|
| `"A shipping_profile_id is required for physical listings"` | `type` not set or wrong | Add `"type": "download"` alongside `listing_type` |
| `"Missing input parameter: [taxonomy_id]"` | taxonomy_id missing | Add `1138` or lookup correct taxonomy |
| `"A readiness_state_id is required for physical listings"` | `type` field missing | The API treats it as physical despite `listing_type: "download"` |
| Tags silently truncated | Over 13 tags | Cap at 13, Etsy silently drops extras |

### Listing State

New listings are created as **`draft`** state. They are NOT visible to customers until activated via the Etsy web interface (Listings Manager → Activate).

### Uploading Digital Files

### Uploading Digital Files

**⚠️ NOTE: The Etsy API v3 does NOT support uploading digital files programmatically.** The endpoint `POST /v3/application/shops/{shop_id}/listings/{listing_id}/digital-files` returns 404 for all listings (even active ones with `type=download`). Digital files (ZIPs, PDFs) must be added through the Etsy web interface at `etsy.com/your/listings` or via browser automation (login + navigate + upload).

Each listing can have multiple digital files. A listing with `type=download` but **zero digital files** sells as a product with nothing to download — this is a common issue with existing listings.

### Product Images

### Uploading Digital Files

**⚠️ NOTE: The Etsy API v3 does NOT support uploading digital files programmatically.** The endpoint `POST /v3/application/shops/{shop_id}/listings/{listing_id}/digital-files` returns 404 for all listings (even active ones with `type=download`). Digital files (ZIPs, PDFs) must be added through the Etsy web interface at `etsy.com/your/listings` or via browser automation (login + navigate + upload).

Each listing can have multiple digital files. A listing with `type=download` but **zero digital files** sells as a product with nothing to download — this is a common issue with existing listings.

## Refreshing the Token

```python
refresh_payload = {
    "grant_type": "refresh_token",
    "client_id": API_KEY,
    "client_secret": SHARED_SECRET,
    "refresh_token": EXISTING_REFRESH_TOKEN,
}
response = requests.post(token_url, json=refresh_payload)
new_tokens = response.json()
```
