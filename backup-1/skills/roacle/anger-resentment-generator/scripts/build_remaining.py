"""Build remaining decks for ffc - continuation script.
Run this after a batch_v5_builder.py run was interrupted.
It auto-detects which decks are complete (6+ v5 PDFs) and skips them."""
import sys
sys.path.insert(0, r'C:\Users\kevin\Desktop\Rick Sanchez\roadmap')
from batch_v5_builder import build_product, FFC_DIR, V3_DIR
from pathlib import Path

# Already completed decks (skip those with 6+ v5 PDFs)
already_complete = set()
for p in FFC_DIR.iterdir():
    if p.is_dir():
        v5_count = len(list(p.glob("0[1-6]_*.pdf")))
        if v5_count >= 6:
            already_complete.add(p.name)

# All v3 products
all_products = []
for item in sorted(V3_DIR.iterdir()):
    if item.is_dir():
        name = item.name.replace(" — Product v3", "").strip()
        all_products.append((name, item))

# Remaining
to_build = [(n, d) for n, d in all_products if n not in already_complete]
print(f"Already in ffc: {len(already_complete)} products")
print(f"Remaining to build: {len(to_build)}")
for n, d in to_build:
    print(f"  - {n}")

for i, (name, dir_path) in enumerate(to_build, 1):
    print(f"\n[{i}/{len(to_build)}] {name}")
    try:
        ok = build_product(name, dir_path)
        if not ok:
            print(f"  ❌ {name} FAILED")
    except Exception as e:
        print(f"  ❌ {name}: {type(e).__name__}: {e}")
