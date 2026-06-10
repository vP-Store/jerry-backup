# Shopify Direct HTTP API — Dashboard Data Queries

Alternative to the `shopify CLI` for programmatic data access (dashboards, cron jobs, scripts).
Uses the Admin API access token directly via HTTP requests — no CLI binary needed.

## Token Discovery

The Admin API token is stored in the Shopify CLI config, NOT the `shpss_...` API secret:

```bash
# Find the access token (Windows)
cat ~/AppData/Roaming/shopify-cli-store-nodejs/Config/config.json
```

The config contains:
- `accessToken`: `shpat_...` ← **This** is what you use for HTTP requests
- The `shpss_...` string in `shopify.md` is the **API client secret** (OAuth), NOT the access token

**Never use `shpss_...` as `X-Shopify-Access-Token`** — it returns HTTP 401 "Invalid API key or access token."

## GraphQL Query via HTTP (no CLI)

```python
import json, urllib.request

SHOP = "kpx0e5-jn"          # myshopify subdomain (without .myshopify.com)
TOKEN = "shpat_..."          # from Config/config.json above
API_VERSION = "2024-07"

url = f"https://{SHOP}.myshopify.com/admin/api/{API_VERSION}/graphql.json"
headers = {
    "X-Shopify-Access-Token": TOKEN,
    "Content-Type": "application/json",
}

def graphql(query):
    data = json.dumps({"query": query}).encode()
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode())
```

## Common Dashboard Queries

### All Products (with variants and prices)

```graphql
{
  products(first: 50) {
    edges {
      node {
        id
        title
        status
        totalInventory
        variants(first: 5) {
          edges {
            node { id title price inventoryQuantity }
          }
        }
        priceRangeV2 {
          minVariantPrice { amount currencyCode }
          maxVariantPrice { amount currencyCode }
        }
      }
    }
  }
}
```

### Store Stats (counts)

```graphql
{ orders(first: 1) { totalCount } }
{ customers(first: 1) { totalCount } }
{ products(first: 1) { totalCount } }
```

Note: `totalCount` on `products` may return 0 even when products exist (API quirk).
Use the products list query for accurate counts.

## REST API — Simpler for Product CRUD

For creating/reading products, the REST API is simpler than GraphQL:

```python
BASE = f"https://{SHOP}.myshopify.com/admin/api/{API_VERSION}"
HEADERS = {"X-Shopify-Access-Token": TOKEN, "Content-Type": "application/json"}

# All products (paginated)
req = urllib.request.Request(f"{BASE}/products.json", headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    products = json.loads(resp.read().decode()).get("products", [])
```

REST accepts everything (options, variants, prices, SKUs, `requires_shipping`) in one call.
GraphQL's `productCreate` does NOT accept `variants` or `options` arguments.

## Pitfall: `totalCount` returns 0 for Products

When querying `{ products(first:1) { totalCount } }`, the result may be `0` even when
products exist (50 in this store). This is a known API inconsistency. Use the full
products list and count client-side for accurate numbers.

## Caching Pattern

For dashboard use, cache API responses to avoid rate limits:

```python
CACHE_TTL = 300  # 5 minutes

def cached_query(name, fetcher_fn):
    cache_path = Path(f"cache/{name}.json")
    if cache_path.exists() and time.time() - cache_path.stat().st_mtime < CACHE_TTL:
        return json.loads(cache_path.read_text())
    data = fetcher_fn()
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(data, indent=2))
    return data
```
