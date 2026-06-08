# Inner Critic Test — 2026-06-03

## Deck
"The Inner Critic Healing Oracle" — 28 cards, 6 themes

## Source Files
`projekte/inner-critic/source/` (7 files: Product v1, Welcome, Ritual, Journal, Closing, Etsy)

## Results Summary

| PDF | Format | Pages | Size |
|-----|--------|-------|------|
| Product v1.pdf | 89×127mm | 31 (0 blank) | 442 KB |
| Welcome Guide.pdf | A5 | 5 (0 blank) | 135 KB |
| Cards.pdf | A4 | 31 (0 blank) | 805 KB |
| Gentle Ritual Companion.pdf | A4 | 7 (0 blank) | 216 KB |
| 30-Day Journal.pdf | A4 | 32 (0 blank) | 418 KB |
| Closing Blessing.pdf | A4 | 2 (0 blank) | 79 KB |

## Key Breakthroughs

### 1. Inline Styles Fix (62→31 pages)
The compact format required ALL styling via inline HTML `style=` attributes, NOT CSS classes.
CSS classes caused Chromium to render 2-page spreads.
Fix applied in `build_html()` → `page()` function and card content generation.

### 2. margin=0 Fix
`page.pdf(margin={"top":"0","bottom":"0","left":"0","right":"0"})` is REQUIRED.
Without it, Chromium adds ~10mm default print margins → content overflows → extra pages.

### 3. line-height Fix
`body { line-height: 1.6 }` caused text to require more vertical space.
Compact override: `.compact .card-page { line-height: 1.25 }`

### 4. Affirmation Parser Fix
Original regex: `re.match(r'^\*".*"\*$', l)` — failed on `*"text"**` (double asterisk end)
Fixed: `re.match(r'^\*".*?"\*\*?$', l)` — accepts optional trailing asterisk

### 5. Content Decision
Body text was removed from compact format — too long for 89×127mm.
Full card content (title + body + affirmation + 4 prompts) goes in A4 Cards.pdf.

## Test Folder
`Rick Sanchez/tests/inner-critic-html-css-test-2026-06-03/`
