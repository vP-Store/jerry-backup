# Adding a New API Service to the Credential Vault + Graph

## Overview

Every new API connection (Shopify, Stripe, Pinterest, etc.) follows this pattern:
1. Store the credentials in `D:\jerrys-brain\data\credentials\`
2. Add nodes + edges to the graph via `seed_credentials.py`
3. Rebuild the graph via `build.py`

## Step-by-Step Protocol

### Step 1: Discover or Obtain Credentials

Search the filesystem first:
- Desktop files (e.g. `claude shopify api.txt`)
- `second_brain/` files (e.g. `etsy-api-integration.md` pattern)
- `.env` files in project directories
- browser bookmarks / dev dashboard URLs the user shares
- CLI tools: `shopify auth login` for Shopify, `gh auth status` for GitHub

### Step 2: Test the Connection

For REST APIs (curl):
```bash
curl -s -w "\nHTTP_CODE:%{http_code}" \
  -H "X-Shopify-Access-Token: <token>" \
  "https://<store>.myshopify.com/admin/api/2024-01/shop.json"
```

When a CLI handles auth (Shopify CLI, gh CLI):
```bash
shopify store execute --store <store>.myshopify.com \
  --query 'query { shop { name id } }'
```

Expected: JSON with shop data. Errors → debug auth state or login again.

### Step 3: Create Credential Files

In `D:\\jerrys-brain\\data\\credentials\\`:

a) **Info file** (`<service>.md`):
   - All connection details, store info, API versions
   - CLI config (which CLI tool, version, auth account)
   - Complete store snapshot (products count, orders, themes, pages)
   - Sensitivity level marker

b) **Token file** (`<service>_token.json`):
   - Live tokens (access_token, refresh_token)
   - Service config (shop IDs, API versions)
   - Sensitive — do NOT hardcode into the Python script
   - Skip when CLI manages tokens internally (Shopify CLI stores in ~/.shopify/)

c) Update **README.md** with a new row for the service

### Step 4: Add Nodes to seed_credentials.py

Edit `D:\\jerrys-brain\\scripts\\seed_credentials.py`:

**Pattern A: REST/Token-based service:**
```python
add_node("cred_shopify", "Project",
    name="Shopify — vP-Store (vp-store.de)",
    description="Shopify Store: vP-Store. Basic Plan. EUR. 50+ Produkte.",
    store_url="https://vp-store.de",
    shopify_domain="kpx0e5-jn.myshopify.com",
    ...)

add_node("cred_shopify_info", "File",
    name="shopify.md",
    description="Shopify Verbindungsdaten + vollständiger Store-Status",
    path=os.path.join(CRED_DIR, "shopify.md"),
    sensitivity="🟡 Client-ID + API-Secret")

add_edge("credential_vault", "cred_shopify", "CONTAINS")
add_edge("cred_shopify_info", "cred_shopify", "BELONGS_TO")
```

**Pattern B: CLI-managed auth (Shopify CLI, gh CLI):**
- Skip token.json file (CLI stores tokens internally)
- Still create info .md file with CLI version, auth account, store domain
- Add `cli_version`, `auth_email` as node attributes

**Pattern C: Add Memory Facts as Concept nodes (always do this):**
```python
service_facts = [
    ("mem_service_nosales", "Service: 0 Bestellungen, €0 Umsatz seit Februar."),
    ("mem_service_products", "Service: ~50+ Produkte. Preise €7.99-65."),
    ("mem_service_devnotes", "Service: Wichtige technische Details."),
]
for mid, mdesc in service_facts:
    add_node(mid, "Concept", name=mdesc[:40]+"...", description=mdesc, category="shopify")
    add_edge(mid, "memory_vault", "BELONGS_TO")
```
This creates searchable Concept nodes linked to memory_vault — makes every
service discoverable via graph query even when you forget the node ID.

### Step 5: Rebuild the Graph

```bash
python3 D:/jerrys-brain/web/build.py
```

Verify: Open `brain.html` and search for the new service node.

### Step 6: Save Token to Memory (Hermes)

```python
memory(action="replace", target="memory",
    old_text="<old entry>",
    content="Etsy API v3 aktiv... | Shopify API: ...")
```

## OAuth Flow (When No Token Exists)

Some services (Shopify, Etsy original auth) use OAuth. The flow:

1. **User creates app** on the provider's dev dashboard to get client_id + client_secret
2. **Agent starts local callback server** on localhost:5001
3. **Agent opens OAuth URL in browser** — tell the user what's happening
4. **User authorizes** — since the browser is headless, guide the user to authorize manually if needed
5. **Exchange code for token** via POST to the provider's token endpoint

## Shopify-Specific Notes

- **Store:** vp-store-9898.myshopify.com, custom domain: vp-store.de
- **Admin API tokens** start with `shpat_` — if a token starts with `atkn_`, it's NOT a valid Admin API token
- **Custom App** (simplest): Shopify Admin → Settings → Apps → Manage → Create custom app → generates token directly
- **Dev Dashboard App** (for public/OAuth apps): https://dev.shopify.com/dashboard/205436199/apps/378408763393 — needs API key+secret for OAuth
- **OAuth redirect** needs to be registered in the app settings before it will work
- API calls use the myshopify.com domain even with a custom domain configured

## Error Recovery

| Error | Likely Cause | Fix |
|-------|-------------|------|
| 401 "Invalid API key or access token" | Wrong token, expired, or wrong store URL | Get fresh token from admin; check store URL |
| 301 redirect from myshopify.com | Custom domain configured | Use myshopify URL for API, custom domain for storefront |
| "atkn_" prefix token fails | Not a valid Admin API token format | Get `shpat_` token from Shopify Admin → Custom App |
| Can't register OAuth redirect | Need static public URL or tunnel | Use Custom App instead (no redirect needed) |
