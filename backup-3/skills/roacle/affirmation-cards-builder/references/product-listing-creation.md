# Product Listing Creation — Workflow Reference

Created: 2026-06-09 from 10-deck affirmation product batch

## Proven Image Prompts (Pastel Watercolor, portrait)

| Theme | Prompt Key Elements |
|-------|-------------------|
| Wealth & Abundance | golden coins dissolving into sparkling light, abundant garden, warm golden and emerald tones |
| Self-Love & Confidence | person looking at reflection in calm lake, golden sunrise, pink lotus, rose gold tones |
| Anxiety Relief & Inner Peace | calm ocean waves, feather floating, lavender and soft blue, gentle mist |
| Success & Ambition | mountain peak golden sunrise, winding path, compass and stars, deep blue and gold |
| Health & Healing | glowing green leaves, crystal water drops on moss, emerald green and teal, forest canopy |
| Love & Relationships | two silhouettes under starlit sky, cherry blossoms, soft pink and warm amber |
| Daily Positivity & Motivation | sunburst through clouds, wildflowers in meadow, butterflies, bright yellow and orange |
| Deep Sleep & Relaxation | crescent moon over still lake, lavender fields in twilight, indigo and purple |
| Gratitude & Joy | sunlight through autumn leaves, heart-shaped opening, golden and warm amber |
| Inner Strength & Resilience | ancient oak tree with deep roots, storm clouds parting, earthy brown and steel blue |

All prompts: prefix with "Pastel watercolor painting,", suffix with "A5 portrait orientation, premium quality, fine art print style"

## File Size Targets

- hero.jpg: 800KB–1.5MB (check with `stat -c%s`)
- affirmations.md: ~3KB per deck (52 lines + header)
- product.md: ~2.5KB per deck

## QA Checklist (Beth)

1. File existence: 3 files per deck (hero.jpg, affirmations.md, product.md)
2. Affirmation count: exactly 52 starting with "I am" or "I am"
3. Image quality: `stat -c%s` >= 800KB
4. Sample match: each sample in product.md exists verbatim in affirmations.md
5. Uniqueness: no two product.md files have identical content (use md5sum)
6. Spelling: no German words, no typos in English

## Common Fixes

| Problem | Fix |
|---------|-----|
| Typo in product.md sample | `patch(old_string, new_string, path=product.md)` |
| Low-quality image (<800KB) | Regenerate with `image_generate(aspect_ratio='portrait', prompt='...')` |
| Wrong affirmation count | Rewrite affirmations.md with exactly 52 unique entries |

## Project Structure

```
D:/jerrys-brain/affirmation-decks-10/
├── QA_REPORT.md
├── 01_Wealth_Abundance/
│   ├── images/hero.jpg
│   ├── texts/affirmations.md
│   └── product.md
├── 02_Self_Love_Confidence/
│   └── ...
└── ...
```

## Lessons Learned

- Parallel delegation works: Rick (images) + Text Agent run simultaneously
- Beth QA should be a SEPARATE delegation step after combine, not inline
- Direct `image_generate` tool (FAL backend) is more reliable than Grok CLI for this use case
- 10-deck batch: ~500 API calls total, ~15 minutes wall-clock (with parallel agents)
- MD5 hash comparison catches copy-paste across decks reliably
