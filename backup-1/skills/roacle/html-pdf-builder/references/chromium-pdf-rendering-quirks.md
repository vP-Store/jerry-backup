# Chromium PDF Rendering Quirks (Playwright)

## Root Cause: 2-Page Spread Bug

When generating PDFs with `page.pdf()`, Chromium sometimes renders each content `<div>` as a 2-page spread (left + right page) instead of a single page. This doubles the PDF page count.

### Triggers (any of these cause the spread):
- CSS `@page` rules that differ from Playwright's `width`/`height` parameters
- `body { line-height: 1.6 }` without compact override
- CSS class-based styling (especially `.page` class inheritance from A4 defaults)
- Elements positioned partially outside the page bounds (negative `top`/`bottom`/`left`/`right`)
- Default print margins (Playwright adds ~10mm margin unless explicitly zeroed)

### Fixes (all required for reliable single-page rendering):

```
page.pdf(
    path="output.pdf",
    print_background=True,
    width="89mm", height="127mm",
    margin={"top":"0","bottom":"0","left":"0","right":"0"}  # ← CRITICAL
)
```

## Testing Methodology

To isolate Chromium PDF rendering issues, use this binary search approach:

1. **Baseline test**: 1 card with ALL inline styles, no CSS file → expected: 1 page
2. **CSS file test**: Same card with CSS `<style>` tag → expected: still 1 page (verify)
3. **Structure test**: Add nested divs one at a time (gold-frame → content-area → card-page)
4. **Font test**: Add body line-height, font-family, size rules individually
5. **Full test**: All rules combined

If any single addition doubles the page count, that's the trigger.

## Debugging Commands

```python
import fitz
doc = fitz.open("output.pdf")
print(f"Pages: {doc.page_count}")
print(f"Size: {doc[0].rect.width:.0f}x{doc[0].rect.height:.0f} pts")
for i in range(min(8, doc.page_count)):
    t = doc[i].get_text()[:50].strip()
    status = "CONTENT" if len(t) > 15 else "BLANK"
    print(f"  p.{i+1}: {status} {t[:50]}")
```

## Proven Solutions

| Problem | Solution | Verified |
|---------|----------|----------|
| 62 pages for 31 content divs | Use inline styles, not CSS classes | ✅ 2026-06-03 |
| Cover title truncated | Reduce font-size (11pt), add word-break | ✅ |
| Affirmation not parsed | Fix regex: `*"text"**` vs `*"text"*` | ✅ |
| Blank even-numbered pages | Remove @page rule, add margin=0 | ✅ |
| Closing blessing missing | Pass closing_text to build_html() | ✅ |
| Body text overflow in compact | Skip body-text for compact | ✅ |
