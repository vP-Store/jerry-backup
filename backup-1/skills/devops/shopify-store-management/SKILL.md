---
name: shopify-store-management
description: "Manage Shopify stores via CLI (shopify CLI v3): auth, GraphQL queries, product/order/theme management, store audits."
version: 1.0.0
author: Jerry (orchestrator)
platforms: [windows, macos, linux]
metadata:
  tags: [shopify, ecommerce, graphql, cli, store-audit]
created_by: agent
---

# Shopify Store Management

Manage Shopify stores using the `shopify` CLI v3 (`@shopify/cli`). Covers authentication, store binding, GraphQL queries, and store inventory/product management.

## Prerequisites

- `@shopify/cli` installed (via npm: `npm install -g @shopify/cli`)
- Shopify account (Partner or store owner)

## Auth Flow

### 1. Account Login (Interactive)

The Shopify CLI v3 uses interactive terminal UI (oclif/Ink). It **does not work** when run through a subagent or non-interactive shell — the user must run this directly in their own terminal:

```bash
shopify auth login
```

This opens a browser OAuth flow. Choose the Shopify account email.

### 2. Store Auth (API Token)

After account login, bind a specific store with required Admin API scopes:

```bash
shopify store auth --store <store>.myshopify.com --scopes read_products,write_products,read_themes,write_themes,read_orders,read_customers,read_content,write_content
```

The store myshopify.com domain can be found at: Settings → Store → Store domain.
Scopes depend on what operations you need. Common set: `read_products,write_products,read_themes,write_themes,read_orders,read_customers,read_content,write_content`.

### 3. Verify

```bash
shopify store execute --store <store>.myshopify.com --query 'query { shop { name id } }'
```

## GraphQL Queries — Store Audit

All queries use the form: `shopify store execute --store <store>.myshopify.com --query '<query>'`

### Shop Info

```graphql
query { shop { name id email myshopifyDomain primaryDomain { url } plan { displayName partnerDevelopment } createdAt } }
```

### Products (paginated, 50 per page)

```graphql
query { products(first:50) { edges { node { id title handle status totalInventory variants(first:5) { edges { node { id title price sku inventoryQuantity } } } } } pageInfo { hasNextPage } } }
```

**Pagination:** Use the cursor from the last edge's `cursor` field:
```graphql
query { products(first:50, after:"<cursor>") { ... } }
```

### Collections

```graphql
query { collections(first:20) { edges { node { id title handle description productsCount { count } } } } }
```

**NOTE:** `productsCount` is a `Count` type (not scalar) — use `productsCount { count }`.

### Orders

```graphql
query { orders(first:10) { edges { node { id name displayFulfillmentStatus displayFinancialStatus totalPriceSet { shopMoney { amount currencyCode } } createdAt } } pageInfo { hasNextPage } } }
```

### Customers

```graphql
query { customers(first:10) { edges { node { id displayName email numberOfOrders amountSpent { amount currencyCode } } } pageInfo { hasNextPage } } }
```

**NOTE:** Use `amountSpent { amount currencyCode }` not `totalSpent` or `amount` directly.

### Themes

```graphql
query { themes(first:10) { edges { node { id name role createdAt } } } }
```

Roles: `MAIN` (published/live), `UNPUBLISHED`.

### Pages

```graphql
query { pages(first:20) { edges { node { id title handle publishedAt } } } }
```

### Blogs & Articles

```graphql
query { blogs(first:10) { edges { node { id title handle articles(first:10) { edges { node { id title publishedAt } } } } } } }
```

## Digital Products — CRITICAL Limitations

### Digital Downloads App has NO Public API

The **Shopify Digital Downloads app** (free, built-in) does **not** expose a public API or GraphQL mutations for attaching files to variants. This means:

- ✅ **You CAN** create products, variants, descriptions, tags, collections, and images programmatically
- ✅ **You CAN** upload files to Shopify's file storage (as product media)
- ❌ **You CANNOT** attach PDF/ZIP files to the Digital Downloads app per variant via API
- ❌ **You CANNOT** set digital delivery configuration programmatically

**Workflow for digital products:**
1. Create product with variants and images (via REST API — see below)
2. Upload product images (via REST API or admin UI)
3. **Manually** go to Shopify Admin → Products → select product → variant → Digital Downloads section → upload files per variant
4. The Digital Downloads app handles delivery automatically once files are attached

### Product Images — Upload via REST API

After creating a product, you can upload and assign images:

```python
# Step 1: Upload image binary to Shopify
import urllib.request, json

with open(\"product_image.png\", \"rb\") as f:
    img_data = f.read()

# Create the image (base64 or via URL)
image_data = {
    \"image\": {
        \"attachment\": img_data.hex(),  # base64 also works, hex is simpler
        \"filename\": \"product_image.png\",
        \"variant_ids\": [VARIANT_ID],  # optional: assign to specific variant
    }
}

req = urllib.request.Request(
    f\"{BASE}/products/{PRODUCT_ID}/images.json\",
    data=json.dumps(image_data).encode(),
    headers=HEADERS, method=\"POST\"
)
with urllib.request.urlopen(req) as resp:
    result = json.loads(resp.read().decode())
    print(f\"Image created: {result['image']['id']}\")
```

You can also reference images by URL:
```python
image_data = {\"image\": {\"src\": \"https://example.com/image.png\"}}
```

### File Uploads to Shopify Storage

For digital delivery files (PDFs/ZIPs) that will later be attached in the Digital Downloads app UI, upload them to Shopify's Files section first:

```python
# Step 1: Request staged upload URL
staged_data = {
    \"file\": {
        \"filename\": \"product_file.zip\",
        \"mimetype\": \"application/zip\",
        \"resource\": \"file\",  # or \"product_image\" for images
    }
}
req = urllib.request.Request(
    f\"{BASE}/staged_uploads.json\",
    data=json.dumps(staged_data).encode(),
    headers=HEADERS, method=\"POST\"
)
with urllib.request.urlopen(req) as resp:
    upload_info = json.loads(resp.read().decode())
    # Returns upload URL and parameters

# Step 2: Upload the actual file to the staged URL (PUT to CDN)
import requests  # use requests for multipart upload
# Follow the upload_info parameters to POST the file

# Step 3: Create the file resource
# file_data = {\"file\": {\"id\": upload_info[\"staged_upload\"][\"id\"]}}
```

**Note:** Files uploaded this way appear in Shopify Admin → Settings → Files. The Digital Downloads app can then reference them when manually attaching.

## REST API — Product Creation with Variants

For **creating products with variants** (e.g. 1 product, multiple option values like MINI/CORE/PREMIUM), the REST API is **much simpler** than the GraphQL API. The `productCreate` GraphQL mutation in recent API versions does not accept `variants` or `options` arguments.

### 1. Find the Admin API Access Token

After `shopify store auth`, the token is stored in the CLI config:

```bash
# Windows
cat ~/AppData/Roaming/shopify-cli-store-nodejs/Config/config.json
```

Look for `"accessToken": "shpat_..."` under the store's session entry. This is a full Admin API token with the scopes you authorized.

### 2. Create a Product with Variants (REST)

```python
import json, urllib.request

SHOP = "your-store"  # e.g. "kpx0e5-jn"
TOKEN = "shpat_..."  # from config above
API_VERSION = "2024-10"
BASE = f"https://{SHOP}.myshopify.com/admin/api/{API_VERSION}"

HEADERS = {
    "X-Shopify-Access-Token": TOKEN,
    "Content-Type": "application/json",
}

product_data = {
    "product": {
        "title": "Product Name",
        "body_html": "<p>Description</p>",
        "product_type": "Oracle Deck",
        "tags": "oracle, digital",
        "published": True,
        "options": [
            {"name": "Version", "values": ["MINI", "CORE", "PREMIUM"]}
        ],
        "variants": [
            {"option1": "MINI",   "price": "4.99",  "sku": "PROD-MINI",   "inventory_management": None, "requires_shipping": False},
            {"option1": "CORE",   "price": "9.99",  "sku": "PROD-CORE",   "inventory_management": None, "requires_shipping": False},
            {"option1": "PREMIUM","price": "17.77", "sku": "PROD-PREMIUM","inventory_management": None, "requires_shipping": False},
        ],
    }
}

req = urllib.request.Request(
    f"{BASE}/products.json",
    data=json.dumps(product_data).encode(),
    headers=HEADERS, method="POST"
)
with urllib.request.urlopen(req) as resp:
    result = json.loads(resp.read().decode())
    print(f"Created: {result['product']['id']}")
```

**Key fields for digital products:**
- `inventory_management: null` — Shopify doesn't track stock for digital downloads
- `requires_shipping: false` — no physical fulfillment
- `published: true` — visible on store immediately

### 3. Add Product to a Collection (REST)

```python
collect_data = {
    "collect": {
        "product_id": PRODUCT_ID,
        "collection_id": COLLECTION_ID,  # e.g. 682407461196
    }
}
req = urllib.request.Request(
    f"{BASE}/collects.json",
    data=json.dumps(collect_data).encode(),
    headers=HEADERS, method="POST"
)
```

### 4. Delete a Product (REST)

```python
req = urllib.request.Request(
    f"{BASE}/products/{PRODUCT_ID}.json",
    headers=HEADERS, method="DELETE"
)
```

**Finding collection IDs:** Query via GraphQL: `query { collections(first:20) { edges { node { id title handle } } } }`

## GraphQL Mutations

To run mutations (not just queries), use `--allow-mutations`:

```bash
shopify store execute --store <store>.myshopify.com --allow-mutations --query 'mutation { ... }'
```

### Complex Mutations on Windows (git-bash)

On Windows git-bash, inline `--query '...'` containing curly braces `{}`, colons `:`, or special characters causes shell parsing errors. **Always use `--query-file` for mutations:**

```bash
# Write mutation to a .graphql file
cat > /tmp/mutation.graphql << 'EOF'
mutation {
  productCreate(product: { title: "My Product" productType: "Digital Download" status: DRAFT }) {
    product { id title }
    userErrors { field message }
  }
}
EOF

# Execute via --query-file
shopify store execute --store kpx0e5-jn.myshopify.com --allow-mutations --query-file /tmp/mutation.graphql
```

### Python subprocess on Windows

When calling `shopify` from Python `subprocess.run` on Windows:

- **`shopify` resolves to `shopify.cmd`** (a batch file), NOT a binary executable
- **Without `shell=True`**, `subprocess.run(['shopify', ...])` fails with `WinError 193` ("not a valid Win32 application")
- **Fix:** Use `subprocess.run(cmd_string, shell=True)` where `cmd_string` is a single string

```python
# ✅ CORRECT — string form with shell=True (Windows)
result = subprocess.run(
    'shopify store execute --store kpx0e5-jn.myshopify.com --allow-mutations --query-file "/tmp/q.graphql"',
    capture_output=True, text=True, timeout=60, shell=True
)

# ❌ WRONG — list form, fails with WinError 193 on Windows
result = subprocess.run(['shopify', 'store', 'execute', ...], shell=False)
```

### Creating Products with Variants (GraphQL)

**Step 1: Create product with options (NOT variants inline)**

```graphql
mutation {
  productCreate(product: {
    title: "The Example Oracle"
    handle: "the-example-oracle"
    descriptionHtml: "<p>Description</p>"
    productType: "Digital Download"
    vendor: "Roacle"
    tags: ["oracle", "digital-download"]
    status: DRAFT
    productOptions: [
      {
        name: "Version"
        values: [{name: "MINI"}, {name: "CORE"}, {name: "PREMIUM"}]
      }
    ]
    collectionsToJoin: ["gid://shopify/Collection/682407461196"]
  }) {
    product { id title handle }
    userErrors { field message }
  }
}
```

**CRITICAL:** `productOptions.values` must be `[OptionValueCreateInput!]` — objects with `{name: "..."}` — NOT plain strings like `["MINI", "CORE"]`. The API returns `"invalid value"` error if you pass strings.

**Step 2: Create variants via `productVariantsBulkCreate`**

```graphql
mutation {
  productVariantsBulkCreate(
    productId: "gid://shopify/Product/..."
    variants: [{
      price: "3.99"
      optionValues: [{optionName: "Version", name: "MINI"}]
      inventoryItem: {requiresShipping: false, tracked: false, sku: "DECK-MINI"}
      inventoryQuantities: [{
        locationId: "gid://shopify/Location/..."
        availableQuantity: 9999
      }]
    }]
    strategy: REMOVE_STANDALONE_VARIANT
  ) {
    productVariants { id title price }
    userErrors { field message }
  }
}
```

**Key fields for digital products:**
- `inventoryItem.requiresShipping: false` — marks variant as digital
- `inventoryItem.tracked: false` — no stock tracking needed
- `inventoryQuantities[].availableQuantity` — NOT `quantity` (wrong field)
- `strategy: REMOVE_STANDALONE_VARIANT` — replaces the default variant from productCreate

**Get location ID:**
```graphql
query { locations(first:5) { edges { node { id name } } } }
```

**Update product title/handle:**
```graphql
mutation { productUpdate(product: {id: "gid://shopify/Product/...", title: "New Title", handle: "new-handle"}) { product { id title handle } userErrors { field message } } }
```

**Update variant prices:**
```graphql
mutation { productVariantsBulkUpdate(productId: "gid://shopify/Product/...", variants: [{id: "gid://shopify/ProductVariant/...", price: "3.99"}]) { productVariants { id price } userErrors { field message } } }
```

**Delete product:**
```graphql
mutation { productDelete(input: {id: "gid://shopify/Product/..."}) { deletedProductId userErrors { field message } } }
```

**⚠️ GraphQL vs REST tradeoff:**
- **REST** (see `scripts/create_product_with_variants.py`): single POST creates product + variants + options + prices + SKUs + `requires_shipping` in one call. Cleaner, but requires Admin API token extracted from CLI config.
- **GraphQL** (above): works with stored CLI auth, no token extraction needed. But requires 2+ mutations per product and complex input objects.

### Image Upload — 4-Step GraphQL CLI Flow

Upload product images via staged uploads. Works with stored CLI auth.

**Step 1 — Create upload target:**
```graphql
mutation { stagedUploadsCreate(input: [{resource: PRODUCT_IMAGE filename: "img.png" mimeType: "image/png" httpMethod: PUT}]) { stagedTargets { url } userErrors { field message } } }
```
Returns signed GCS URL. The `resourceUrl` (URL without query params) is used in step 3.

**Step 2 — Upload file via curl:**
```bash
curl -X PUT -T "/path/img.png" -H "Content-Type: image/png" --silent -o /dev/null -w "%{http_code}" "STAGED_URL"
```
Expect HTTP 200. Use `--max-time 60` for large files.

**Step 3 — Create file record:**
```graphql
mutation { fileCreate(files: [{alt: "Product image" contentType: IMAGE originalSource: "RESOURCE_URL"}]) { files { id } userErrors { field message } } }
```

**Step 4 — Attach to product (use fileUpdate, NOT productUpdate):**
```graphql
mutation { fileUpdate(files: [{id: "gid://shopify/MediaImage/..." referencesToAdd: ["gid://shopify/Product/..."]}]) { files { id } userErrors { field message } } }
```

**Why NOT `productUpdate(media: ...)`?** `CreateMediaInput` (used by `productUpdate`'s `media` arg) does NOT accept `mediaId` — it requires `originalSource` + `mediaContentType` for creating NEW media inline. `fileUpdate` with `referencesToAdd` is the correct way to link existing media to a product.

**Automated script:** See `references/shopify-image-upload-workflow.md` for the Python implementation.

## Pitfalls

- **`shopify auth login` REQUIRES interactive terminal** — it uses Ink/oclif interactive UI that fails with "Failed to prompt" when run non-interactively. Do NOT try to run it via PTY through a subagent. Tell the user to run it directly in PowerShell/CMD.
- **`shopify config list` is NOT a valid command** in v3 — use `shopify store auth` for store binding instead.
- **GraphQL field names change between API versions** — if a field errors with "Field ... doesn't exist on type ...", check the [Shopify Admin API reference](https://shopify.dev/docs/api/admin-graphql) for the store's API version.
- **`productsCount` is a Count OBJECT, not a scalar** — must select subfields (`{ count }`).
- **`amountSpent` on Customer is the correct field path** — `totalSpent` and bare `amount` do not exist.
- **Store domain** — use the `.myshopify.com` domain (e.g. `kpx0e5-jn.myshopify.com`), not the custom domain.
- **Token scope mismatch** — if a query fails with access denied, re-run `shopify store auth` with broader scopes. The token is stored locally for reuse.
- **No `whoami` command in v3** — use `shopify store execute` with a basic `query { shop { name } }` instead.
- **Digital Downloads app has NO API for file attachment** — you cannot programmatically attach PDF/ZIP files to product variants. The user must do this manually in Shopify Admin → Digital Downloads section per variant. Create the product structure via REST API, then hand off the file attachment step to the user.
- **For complex variants, prefer REST over GraphQL** — the `shopify store execute --allow-mutations` path works for simple updates but `productCreate` GraphQL mutation does not accept `variants` or `options`. The `productVariantsBulkCreate` works but its input types (`ProductVariantsBulkInput`) don't accept SKU. REST `/admin/api/*/products.json` accepts everything (title, options, variants, prices, SKUs, requires_shipping) in one call.
- **Google Shopping/Meta channels may reject digital products** with `requires_shipping: false` — this is normal, digital-only products are excluded from shopping feeds.
- **`requires_shipping: false` goes on EACH variant's `requires_shipping` field in REST** — when using the `ProductVariantsBulkInput` in GraphQL, `requiresShipping` lives on the `inventoryItem` (`InventoryItemInput`) sub-field.
- **Price rules and discounts** are accessed via different endpoints in the GraphQL Admin API (not `priceRules`/`discounts` on QueryRoot in recent API versions).
