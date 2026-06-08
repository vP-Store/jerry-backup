# Shopify Store Audit — Queries & Results

## Complete Store Snapshot (run on vP-Store, 2026-06-07)

### Shop Info
```graphql
query { shop { name id email myshopifyDomain primaryDomain { url } plan { displayName partnerDevelopment } createdAt } }
```
**Result:** vP-Store, Basic Plan, EUR, created 2026-02-10

### Products (paginated)
```graphql
query { products(first:50) { edges { node { id title handle status totalInventory variants(first:5) { edges { node { id title price sku inventoryQuantity } } } } } pageInfo { hasNextPage } } }
```
**Pagination:** Copy the `cursor` from the last edge and use `after:"<cursor>"`.
**Note:** Products with 9999 inventory = Print-on-Demand (always available). 0 = not stocked.

### Collections
```graphql
query { collections(first:20) { edges { node { id title handle description productsCount { count } } } } }
```

### Themes
```graphql
query { themes(first:10) { edges { node { id name role createdAt } } } }
```
**Roles:** MAIN = published, UNPUBLISHED = draft/backup.

### Orders
```graphql
query { orders(first:10) { edges { node { id name displayFulfillmentStatus displayFinancialStatus totalPriceSet { shopMoney { amount currencyCode } } createdAt } } pageInfo { hasNextPage } } }
```

### Customers
```graphql
query { customers(first:10) { edges { node { id displayName email numberOfOrders amountSpent { amount currencyCode } } } pageInfo { hasNextPage } } }
```

### Pages
```graphql
query { pages(first:20) { edges { node { id title handle publishedAt } } } }
```

### Blogs & Articles
```graphql
query { blogs(first:10) { edges { node { id title handle articles(first:10) { edges { node { id title publishedAt } } } } } } }
```

## Common Fields That DON'T Exist

These caused errors — use the corrected versions:
- ❌ `timezone` on Shop → ✅ `createdAt`
- ❌ `productsCount` as scalar → ✅ `productsCount { count }`
- ❌ `totalSpent`/`amount` on Customer → ✅ `amountSpent { amount currencyCode }`
- ❌ `priceRules` on QueryRoot → ✅ Use `discountNodes` or `discountAutomaticNodes` in newer API versions
- ❌ `discounts` on QueryRoot → ✅ See above
- ❌ `metaobjects` without `type` arg → ✅ `metaobjects(type: "type_name")`

## vP-Store Audit Results (2026-06-07)

| Category | Count | Notes |
|----------|:-----:|-------|
| Products | 50+ | Mostly hoodies (€59-65), t-shirts (€34-45), candles (€17.99-24), stickers (€7.99), caps (€24) |
| Collections | 12 | Startseite(16), Lisa's Kollektion(40), T-Shirts(17), Hoodies(14), +8 |
| Themes | 7 | 1 MAIN ("Kopie von Aktualisierte Kopie von Horizon"), 6 unpublished |
| Orders | 0 | No sales yet |
| Customers | 2 | kevin + lisa, 0 orders each |
| Pages | 11 | Legal pages, About, FAQ, Shipping, Lisa's landing |
| Blogs | 1 | "Neuigkeiten" — 0 articles |
