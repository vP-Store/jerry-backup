# Text-Only Fallback for roacle_build.py

When Rick's images aren't available (paused, timed out, or skipped for a test run), roacle_build.py needs its card page generators reverted to text-only mode.

## What to revert

The `build_product_v1()` and `build_cards()` functions in `roacle_build.py` both embed card images. To go text-only:

### Product v1 (89×127mm)

Replace the image-card loop with:
```
# Card title (fpdf2 bold title font, 9pt, centered)
# Gold rule line
# Affirmation (italic, 5.5pt, gold, centered)
# 4 numbered prompts (body font, 5pt, dim, left-aligned with indent)
# Footer (deck name, gold, 3.5pt, centered at y=PH-5)
```

Key coordinates for 89×127mm (PW ≈ 89mm):
- Margin (M): ~5mm
- Title font: 9pt (reduce from 20pt — 79mm usable width at 9pt fits most titles)
- Affirmation: 5.5pt italic gold
- Prompts: 5pt dim with 1mm left indent
- Footer: y=PH-5, 3.5pt

### Cards PDF (A4)

Replace the left-image/right-text layout with centered full-page text:
```
# Theme + card number header (8pt, gold, centered at y=8)
# Card title (16pt, centered, white)
# Gold rule line
# Affirmation (10pt, italic, gold, centered, in quotes)
# Gold rule line (thinner)
# Prompts header "Gentle Prompts for Reflection" (9pt, gold, centered)
# 4 numbered prompts (9pt, dim, numbered with gold digits)
# Footer at y=278
```

## Expected file sizes

| Format | With Images | Text-Only |
|--------|-------------|-----------|
| Product v1.pdf | ~2.6 MB | ~123 KB |
| Cards.pdf | ~2.6 MB | ~124 KB |
| Other PDFs | ~40-95 KB | ~40-95 KB (unchanged) |
| Total | ~5.4 MB | ~511 KB |

## Build timing

- Text-only build: ~30 seconds
- Image build: ~45-60 seconds (image embedding overhead)

## Verification after revert

All 6/6 QA checks must still pass:
1. Page counts (33, 3, 8, 33, 2, 29 for full 28-card deck)
2. No `**` or `__` markdown artifacts
3. No merged words
4. No empty pages
5. Deck name present in all PDFs
6. All 28 cards present and sequential
