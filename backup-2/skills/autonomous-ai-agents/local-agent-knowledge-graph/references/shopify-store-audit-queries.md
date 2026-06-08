# Shopify Store Audit — GraphQL Queries

Use with `shopify store execute --store <store>.myshopify.com --query '...'`
after authenticating via `shopify store auth --store <store> --scopes <scopes>`.

## Store Info
```graphql
query { shop { name id email myshopifyDomain primaryDomain { url }
              plan { displayName partnerDevelopment } createdAt } }
```

## Products (paginated, 50 at a time)
```graphql
query { products(first:50) { edges { node { id title handle status totalInventory
  variants(first:10) { edges { node { id title price sku inventoryQuantity } } } } }
  pageInfo { hasNextPage } } }
```
Paginate with `after:"<cursor>"` from pageInfo.

## Collections
```graphql
query { collections(first:20) { edges { node { id title handle description
  productsCount { count } } } } }
```

## Themes
```graphql
query { themes(first:10) { edges { node { id name role createdAt } } } }
```

## Orders (last 10)
```graphql
query { orders(first:10) { edges { node { id name displayFulfillmentStatus
  displayFinancialStatus totalPriceSet { shopMoney { amount currencyCode } }
  createdAt } } pageInfo { hasNextPage } } }
```

## Pages
```graphql
query { pages(first:20) { edges { node { id title handle publishedAt } } } }
```

## Blog & Articles
```graphql
query { blogs(first:10) { edges { node { id title handle
  articles(first:10) { edges { node { id title publishedAt } } } } } } }
```

## Customers
```graphql
query { customers(first:10) { edges { node { id displayName email
  numberOfOrders amountSpent { amount currencyCode } } } pageInfo { hasNextPage } } }
```

## Usage Pattern
1. Authenticate: `shopify store auth --store <domain> --scopes read_products,write_products,read_themes,read_orders,read_customers,read_content,write_content`
2. Run queries above to get full snapshot
3. Save snapshot to `D:\jerrys-brain\data\credentials\shopify.md`
4. Update seed_credentials.py with new store facts
5. Run `python3 D:/jerrys-brain/scripts/seed_credentials.py` to sync into graph
