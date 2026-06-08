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

## Pitfalls

- **`shopify auth login` REQUIRES interactive terminal** — it uses Ink/oclif interactive UI that fails with "Failed to prompt" when run non-interactively. Do NOT try to run it via PTY through a subagent. Tell the user to run it directly in PowerShell/CMD.
- **`shopify config list` is NOT a valid command** in v3 — use `shopify store auth` for store binding instead.
- **GraphQL field names change between API versions** — if a field errors with "Field ... doesn't exist on type ...", check the [Shopify Admin API reference](https://shopify.dev/docs/api/admin-graphql) for the store's API version.
- **`productsCount` is a Count OBJECT, not a scalar** — must select subfields (`{ count }`).
- **`amountSpent` on Customer is the correct field path** — `totalSpent` and bare `amount` do not exist.
- **Store domain** — use the `.myshopify.com` domain (e.g. `kpx0e5-jn.myshopify.com`), not the custom domain.
- **Token scope mismatch** — if a query fails with access denied, re-run `shopify store auth` with broader scopes. The token is stored locally for reuse.
- **No `whoami` command in v3** — use `shopify store execute` with a basic `query { shop { name } }` instead.
- **Price rules and discounts** are accessed via different endpoints in the GraphQL Admin API (not `priceRules`/`discounts` on QueryRoot in recent API versions).
