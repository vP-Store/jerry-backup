# Etsy → Shopify Product Mirroring Workflow

Mirror Etsy digital products (Oracle Decks) to a Shopify store. Used when the user says "alle produkte die auf etsy gelistet sind auf vp store listen".

## Overview

- **Etsy:** 8 Oracle Decks × 3 versions (MINI €3.99 / CORE €8.99 / PREMIUM €14.99) = 24 listings
- **Shopify:** Each deck = 1 product with 3 option-based variants (MINI/CORE/PREMIUM)
- **Digital Downloads app:** Handles file delivery on Shopify, but has **NO API** for attaching files

## Steps

### 1. Take Inventory

Query both platforms:
- **Shopify:** `shopify store execute --store <store>.myshopify.com --query 'query { products(first:100) { edges { node { id title handle productType tags } } } }'`
- **Etsy:** Read the structured `ETSY_LISTINGS_ALL_VERSIONS.txt` files in each deck's `Etsy Versions/` folder

### 2. Choose Structure

| Option | Description | Best for |
|--------|-------------|----------|
| **A** | 1 product × 3 variants (MINI/CORE/PREMIUM) | Clean, single product page with dropdown. **Recommended.** |
| **B** | 3 separate products per deck | Like Etsy, 24 products total. More admin work. |

### 3. Create Products via REST API

Use the Shopify REST API `/admin/api/*/products.json` with `{product: {options, variants}}` in one call. See `scripts/create_product_with_variants.py`.

Key fields for digital products:
```json
{
  "option1": "MINI",
  "price": "3.99",
  "sku": "ANGER-MINI",
  "inventory_management": null,
  "requires_shipping": false
}
```

### 4. Upload Images

Add 3 product images per variant via `POST /admin/api/*/products/{id}/images.json`.

### 5. User Manual Step (file attachment)

Since the Digital Downloads app has no API, the user must:
1. Go to Shopify Admin → Products
2. Open each product → select each variant
3. In the "Digital Downloads" section, upload the PDF/ZIP files
4. Files live on disk at: `D:\jerrys-brain\data\roacle-kopie\roacle alles - Kopie\The <Deck Name> — Product v3\Etsy Versions\<VARIANT>\`

### File Structure Per Deck

```
Etsy Versions/
├── MINI/
│   ├── Produktbild_1.png       # product image
│   ├── MINI_Digital_Deck_PDFs.zip   # digital files for download
│   └── ...
├── CORE/
│   ├── Produktbild_1.png       # product image
│   ├── CORE_PDFs.zip           # digital files (PDFs)
│   ├── CORE_Cards.zip          # digital files (card JPGs)
│   └── ...
├── PREMIUM/
│   ├── Produktbild_1.png       # product image
│   ├── PREMIUM_PDFs.zip        # digital files (PDFs)
│   ├── PREMIUM_Cards.zip       # digital files (card JPGs)
│   └── ...
└── ETSY_LISTINGS_ALL_VERSIONS.txt   # structured title/description/price/tags
```

## Deck Directory Names (8 active on Etsy)

1. The Anger & Resentment Release Oracle — Product v3
2. The Anxiety Relief Oracle — Product v3
3. The Burnout Recovery Oracle — Product v3
4. The Codependency Healing Oracle — Product v3
5. The Emotional Regulation Oracle — Product v3
6. The Grief Companion Oracle — Product v3
7. The Highly Sensitive Soul Oracle — Product v3
8. The Inner Child Healing Oracle — Product v3

## Pricing (standard)

| Version | Price (EUR) | Description |
|---------|-------------|-------------|
| MINI | €3.99 | Digital-only deck + flipbook + welcome guide |
| CORE | €8.99 | Printable deck + ritual companion + images |
| PREMIUM | €14.99 | Everything + 30-day journal |

## CRITICAL: Digital Downloads App Limitation

The Shopify Digital Downloads app does **not** expose a public API or GraphQL mutations for attaching files to product variants. All work in this skill that creates the product structure (title, variants, prices, images, descriptions) can be automated. The final step — attaching the actual PDF/ZIP files to each variant — must be done manually by the user in the Shopify admin interface.
