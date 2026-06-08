# Etsy Token File — Discovery (2026-06-07)

## Location

```
C:\Users\kevin\Desktop\Rick Sanchez\inventory\etsy_token.json
```

## Current State
## Current State (AFTER 2026-06-07 Fix)

```json
{
  "access_token": "1244715612.Aq641iNhrh1Ih15Iah9Sh6rMOyIZ7t8nDjBd5hxaPZJJ7PgIsPZQz-lwiNjGzkyeEjm0E20pXq8F3ykCSfZCXQig2",
  "token_type": "Bearer",
  "expires_in": 3600,
  "refresh_token": "1244715612.8tqI-3zTiBCljHUfIBBXhPoBX8HdfuJrjEJ-LO4ezn1Cg-0a0gjaSPKzSgZiLK6oooVDjlLsd7TuAqc4jZB-DbGV3",
  "user_id": null,
  "api_key": "j83vnud247ozqgtr7bngfurj:59wp21bybb",
  "draft_listings": [
    {"id": 4515461790, "version": "MINI", "shop_id": 66093609},
    {"id": 4515461796, "version": "CORE", "shop_id": 66093609},
    {"id": 4515461802, "version": "PREMIUM", "shop_id": 66093609}
  ]
}
```

## Resolution (2026-06-07)

The `api_key` was found in `C:\Users\kevin\Desktop\Rick Sanchez\second_brain\roacle\etsy-api-integration.md`.
The field is no longer null — it contains the colon-formatted keystring:secret for the `x-api-key` header.

### Credential Vault Location (official source of truth)

A copy of this token file plus the full API documentation is now stored at:

```
D:\jerrys-brain\data\credentials\
├── etsy_token.json     ← Copy (live token, regular refresh)
├── etsy_api.md         ← API Key + Shop-Config (keystring:secret)
└── README.md           ← Sicherheitshinweis
```

**IMPORTANT**: The D:\jerrys-brain\ location is the AUTHORIZED credential vault for Jerry's Brain.
Any new API tokens discovered or created MUST also be placed here. The original file under
`C:\Users\kevin\Desktop\Rick Sanchez\inventory\` is the source of truth for the Etsy token,
but `D:\jerrys-brain\data\credentials\` is the universal vault.

### Graph Integration

The credential vault is also seeded into Jerry's Brain graph via `seed_credentials.py`:
- `cred_etsy_api` Project node with shop_id, keystring, secret, shipping/taxonomy
- `cred_etsy_token` File node pointing to the json
- `cred_etsy_info` File node pointing to the API markdown
- `etsy_shop_vpde` Theme node (Shop ID 66093609)
- 8 Deck nodes (one per product on Etsy)
- Edges: CONTAINS, BELONGS_TO, OWNS_SHOP, SELLS, USED_BY

## Critical Gap: Missing `api_key` (RESOLVED)

~~The `api_key` field is `null`. Etsy API v3 requires:~~
~~`x-api-key: <keystring>:<shared_secret>`~~
~~Without the keystring, authenticated API calls cannot be made (401 errors).~~
~~The keystring is **not** in any .env file, Hermes config, or environment variable on this machine.~~

**RESOLVED**: api_key confirmed working. The token refreshes successfully (HTTP 200) and
authenticated shop queries return all 24 active listings.

## Known Shop Info

- **Shop ID**: 66093609 (vpdeDigital, EUR)
- **Shipping Profile ID**: 307487199295 (Digital Downloads)
- **Taxonomy ID**: 1138 (Home & Living > Spirituality & Religion > Divination Tools)
- **Draft Listings in Token**: 3 (MINI, CORE, PREMIUM — IDs 4515461790/1796/1802)
