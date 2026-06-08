# Quick Deck Creation — Without Images (Validated 2026-06-03)

Use this workflow when creating a new deck where Grok images are NOT requested. Scott's default: "Rick soll keine Bilder machen, der Rest soll gemacht werden."

## Steps (tested with 2 new decks in parallel)

### Phase 1: Setup
```bash
BASE="/c/Users/kevin/Desktop/Rick Sanchez/fertig für claude"
mkdir -p "$BASE/The Deck Name/MDs"
mkdir -p "$BASE/The Deck Name/images"
mkdir -p "$BASE/The Deck Name/PDFs"
```

### Phase 2: Content Creation (Morty)
Delegate to Morty to write ALL 6 source MDs:
- Product v1.md (28 cards, `**Card N — Title**` format)
- Welcome Guide.md (2-4 pages)
- Gentle Ritual Companion.md (7 rituals, `### Ritual N — Title`)
- 30-Day Journal.md (30 entries, `**Day N — Title**`)
- Closing Blessing & Thank You.md (`## A Closing Blessing`)
- Etsy Listing.md

### Phase 3: Build (Summer)
Build BOTH decks in parallel via `delegate_task` with 2 tasks:

```bash
cd "/c/Users/kevin/Desktop/Rick Sanchez/vorlagen"
python3 html_build.py -d "The Deck Name"
```

### Phase 4: Verify
Run verify script on both:

```bash
PYTHON="$PYTHON"  # Hermes venv python
VERIFY=".../html-pdf-builder/scripts/verify_html_pdfs.py"
for deck in "Deck 1" "Deck 2"; do
  $PYTHON "$VERIFY" "$BASE/$deck/pdfs_html"
done
```

### Phase 5: QA (Beth)
Delegate Beth with QA-checklist. She checks all 12+ PDFs (2 decks × 6).

### Phase 6: Copy & Inventory
```bash
cp pfs_html/*.pdf PDFs/
# Update XLSX: Planned → New
# Regenerate CSVs from XLSX
```

## Time Estimates
- Morty writes content: ~2 min per deck (subagent)
- Build deck: ~15s per deck
- Verify: ~5s per deck
- Beth QA: ~1-2 min per deck
- Total for 2 decks: ~5-8 minutes
