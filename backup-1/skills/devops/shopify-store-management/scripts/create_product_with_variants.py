#!/usr/bin/env python3
"""
Reusable Shopify product creator — creates products with option-based variants.
Usage: modify the PRODUCTS list below, then run directly.
"""

import json, urllib.request, urllib.error, time

# ── CONFIG ────────────────────────────────────────────────────────────
SHOP = "your-store"          # e.g. "kpx0e5-jn"
TOKEN = "shpat_..."          # from shopify-cli-store-nodejs/Config/config.json
API_VERSION = "2024-10"
COLLECTION_ID = None         # optional: set to add to a collection
# ──────────────────────────────────────────────────────────────────────

BASE = f"https://{SHOP}.myshopify.com/admin/api/{API_VERSION}"
HEADERS = {
    "X-Shopify-Access-Token": TOKEN,
    "Content-Type": "application/json",
}

# ── DEFINE YOUR PRODUCTS HERE ─────────────────────────────────────────
PRODUCTS = [
    {
        "title": "Example Oracle Deck",
        "handle": "example-oracle-deck",
        "body_html": "<p>Description here.</p>",
        "product_type": "Oracle Deck",
        "tags": "oracle, digital",
        "variants": [
            {"option1": "MINI",    "price": "4.99",  "sku": "EXAMPLE-MINI"},
            {"option1": "CORE",    "price": "9.99",  "sku": "EXAMPLE-CORE"},
            {"option1": "PREMIUM", "price": "17.77", "sku": "EXAMPLE-PREMIUM"},
        ],
    },
]
# ──────────────────────────────────────────────────────────────────────


def api_call(method, path, data=None):
    url = f"{BASE}{path}"
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=body, headers=HEADERS, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        err = e.read().decode()
        print(f"  ❌ HTTP {e.code}: {err[:300]}")
        return None


def create_product(deck):
    print(f"\n📦 {deck['title']}")
    product_data = {
        "product": {
            "title": deck["title"],
            "handle": deck.get("handle"),
            "body_html": deck.get("body_html", ""),
            "product_type": deck.get("product_type", ""),
            "tags": deck.get("tags", ""),
            "published": True,
            "options": [
                {"name": "Version", "values": [v["option1"] for v in deck["variants"]]}
            ],
            "variants": [
                {
                    "option1": v["option1"],
                    "price": v["price"],
                    "sku": v.get("sku"),
                    "inventory_management": None,
                    "requires_shipping": False,
                }
                for v in deck["variants"]
            ],
        }
    }
    result = api_call("POST", "/products.json", product_data)
    if not result or "product" not in result:
        print(f"  ❌ Failed")
        return None

    prod = result["product"]
    prod_id = prod["id"]
    print(f"  ✅ Created (ID: {prod_id})")

    if COLLECTION_ID:
        coll_result = api_call("POST", "/collects.json", {
            "collect": {"product_id": prod_id, "collection_id": COLLECTION_ID}
        })
        print(f"  ✅ Collection added" if coll_result else f"  ⚠️ Collection failed")

    return prod


def main():
    created = []
    for i, deck in enumerate(PRODUCTS):
        prod = create_product(deck)
        if prod:
            created.append(prod["title"])
        if i < len(PRODUCTS) - 1:
            time.sleep(1.5)

    print(f"\n✅ {len(created)}/{len(PRODUCTS)} products created")
    for t in created:
        print(f"  - {t}")


if __name__ == "__main__":
    main()
