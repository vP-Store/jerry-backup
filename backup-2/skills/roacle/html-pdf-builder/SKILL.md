---
name: html-pdf-builder
description: "Generate beautiful Oracle deck PDFs using HTML+CSS rendered via Chromium (Playwright). Alternative to fpdf2-based roacle_build.py — produces visually richer outputs with CSS typography, gold frames, gradients, and flexible layouts."
version: 1.5.0
author: Hermes Agent
metadata:
  hermes:
    tags: [roacle, pdf, html-css, playwright, design]
    related_skills: [roacle-oracle-generator]
---

# HTML/CSS PDF Builder

## Overview

Replaces/extends `roacle_build.py` with a **Playwright + Chromium** engine that renders HTML+CSS to beautiful print-ready PDFs. Uses real browser rendering — same visual quality as Claude's frontend design capability.

## Files

- `vorlagen/html_build.py` — Main build script
- `vorlagen/roacle_html_theme.css` — CSS design system (gold frames, typography, colors)

### References
- `references/chromium-pdf-rendering-quirks.md` — Full debugging transcript and fix methodology
- `references/inner-critic-test-2026-06-03.md` — Real-world test results and verified page counts
- `references/batch-rebuild-2026-06-03.md` — Batch rebuild of 5 decks: parser fixes, source prep steps, verification results
- `references/batch-build-13-decks-2026-06-04.md` — 13-deck batch v3 conversion: 78 PDFs in production run
- `references/qa-checklist.md` — Beth's 8-criteria QA checklist for reviewing all 30 PDFs
- `references/premium-design-v2.md` — Premium Design System v2: double gold frame, SVG corner ornaments, paper texture, enhanced typography
- `references/anger-resentment-design.md` — Anger & Resentment design variant: bolder palette, EB Garamond/Jost fonts, diamond bullets, 6-PDF HTML templates
- `references/welcome-guide-reference-design.md` — Welcome Guide 3-page master design (blobs, steps badges, divider page). Generated from `generate_deck_v5.py` lines 128-155. Source HTML at `anger-resentment-html/01_WelcomeGuide.html`.
- `references/inline-styles-vs-style-blocks.md` — When to use inline styles vs `<style>` blocks for Playwright PDF rendering (2026-06-04: critical lesson from v3→v4→v5 evolution)

### Scripts
- `scripts/verify_html_pdfs.py` — Run after any build: checks page count, blanks, markdown artifacts

### References (52-card variant)
- `references/52-card-pdf-from-jpgs.md` — Build A4 printable PDF from 52 JPG card images (reportlab + PIL). Used for the 52-card version when decks have existing card art.
- `references/print-sheet-grid-layouts.md` — Convert flipbook/card HTML into A4 printable sheets with CSS grid (3×3, 2×3, etc.). Miniaturized card design, static HTML generation, Playwright PDF render.

## Usage

```bash
# List available decks
python3 vorlagen/html_build.py --list

# Build a deck (auto-finds source in fertig für claude/)
python3 vorlagen/html_build.py --deck "The Gentle Inner Child Healing Oracle"

# Build with explicit paths
python3 vorlagen/html_build.py --deck "Deck Name" --source "path/to/mds/" --output "path/to/pdfs/"
```

## 🚨 CRITICAL ARCHITECTURAL LESSON (2026-06-05): Per-Page Rendering

**`page-break-after: always` + `overflow: hidden` is fundamentally unreliable in Chromium PDF.**

After extensive debugging, these CSS properties DO NOT work reliably when rendering multi-page HTML to PDF:
- `@media print { .journal-page { page-break-after: always; } }` — Chromium PDF ignores @media print rules
- `.journal-page { page-break-after: always; }` — direct CSS is more reliable but still fails for flex containers
- `overflow: hidden` — Chromium can still create extra pages for overflow content in some layouts
- `display: flex` on body elements — blocks `page-break-after` entirely

**THE FIX: Render each page individually, then merge with PyMuPDF.**

Architecture in `generate_deck_v2.py`:
```python
# For each page:
pages = []  # list of (page_id, width, height, html_string)

# Write each page as a standalone HTML file
for i, (page_id, w, h, html) in enumerate(pages):
    tmp_html = output_dir / f"_{page_id}.html"
    tmp_pdf = output_dir / f"_{page_id}.pdf"
    
    # Each HTML contains EXACTLY ONE page div with matching dimensions
    page.goto(f"file:///{tmp_html}")
    page.pdf(path=tmp_pdf, width=f"{w}px", height=f"{h}px",
             margin={"top":"0","bottom":"0","left":"0","right":"0"})

# Merge all PDF pages
import fitz
output = fitz.open()
for pdf_path in sorted(tmp_pdfs):
    src = fitz.open(pdf_path)
    output.insert_pdf(src)
    src.close()
output.save("final.pdf")
```

**Why this works:**
1. Each HTML has EXACTLY ONE page div → no page-break-after needed
2. page_spec = exact div height → no whitespace
3. Page content can't overflow (it's designed to fit the div)
4. Diamond corners render correctly on every page (no splitting)

**When to use this approach:** For ALL new deck generators. The old `page-break-after` approach should only be used for legacy maintenance.

**Key files:**
- `anger-resentment-system/generate_deck_v2.py` — reference implementation
- `anger-resentment-system/css/anger-design-system.css` — CSS with per-page overrides
- See `references/per-page-rendering-architecture.md` for full implementation details

## Setup: Playwright + Chromium installieren

Der HTML/CSS-Engine benötigt Playwright mit installiertem Chromium-Browser. **Nach dem ersten Klonen/Setup zwingend nötig:**

```bash
# 1. Playwright-Package im Hermes-venv installieren
"/c/Users/kevin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -m pip install playwright

# 2. Chromium-Browser binär installieren (einmalig, ~150MB)
"/c/Users/kevin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -m playwright install chromium
```

**Fehlersymptom wenn nicht installiert:** `ModuleNotFoundError: No module named 'playwright'` beim Build. Das `render_pdf()` ruft Playwright in einem Subprozess auf — die Hermes-venv Python wird dafür verwendet.

**Hinweis:** `pip install playwright` installiert ~3 MB (pyee, greenlet, playwright). `playwright install chromium` lädt Chromium (~150MB) herunter.

## What it generates (6 PDFs)

| File | Format | Description |
|------|--------|-------------|
| Product v1.pdf | 89×127mm (compact) | 28 cards + cover + contents + closing |
| Welcome Guide.pdf | A5 | Welcome letter + instructions |
| Cards.pdf | A4 (1 per page) | Full-size cards with prompts |
| Gentle Ritual Companion.pdf | A4 | 3-6 rituals, each on own page |
| 30-Day Journal.pdf | A4 | 30 journal pages + space to write |
| Closing Blessing.pdf | A4 | Cover + blessing text |

## Design Features

- **CSS Design System**: Playfair Display headings, Cormorant Garamond body, Dancing Script for accents/affirmations
- **Gold decorative frames** with diamond corner ornaments (must use explicit HTML `<div>` elements, NOT CSS `::before`/`::after` pseudo-elements — Chromium PDF does NOT render pseudo-elements)
- **CSS gradients** on dividers and backgrounds (not possible in fpdf2)
- **Flexbox layout** for perfect centering (no manual positioning)
- **Google Fonts** (works offline after first load, but `wait_until="networkidle"` ensures full load)
- **Print-ready**: `print_background=True`, exact mm dimensions

## CRITICAL PITFALLS — Chromium PDF Rendering

### 1. Always use `margin={"top":"0","bottom":"0","left":"0","right":"0"}` in page.pdf()

Without explicit zero margins, Chromium adds default print margins (approximately 10mm) that cause EVERY page to overflow to a second page, doubling the page count. This is the most common cause of unexpected page splitting.

**WRONG** — produces 62 pages for 31 content pages:
```python
page.pdf(path="output.pdf", print_background=True, width="89mm", height="127mm")
```

**CORRECT** — produces 31 pages for 31 content pages:
```python
page.pdf(path="output.pdf", print_background=True, width="89mm", height="127mm",
         margin={"top":"0","bottom":"0","left":"0","right":"0"})
```

### 2. Diamond corner elements must fit INSIDE the page bounds

CSS `::before` / `::after` pseudo-elements for decorative corners do NOT render in Chromium PDF output. Use explicit HTML `<div>` elements instead:

```html
<div class="gold-frame">
  <div class="frame-diamond frame-diamond-tl">&#9670;</div>
  <div class="frame-diamond frame-diamond-tr">&#9670;</div>
  <div class="frame-diamond frame-diamond-bl">&#9670;</div>
  <div class="frame-diamond frame-diamond-br">&#9670;</div>
</div>
```

Position diamonds with `top: -0.3em` / `bottom: -0.3em` (NOT `bottom: -5pt` or `top: -5pt`). Negative values larger than half the font-size can push elements outside the page bounds, causing Chromium to split content across 2 PDF pages.

### 3. Compact format (89×127mm) — skip body text

Card body text (the descriptive paragraph after the affirmation) is too long for the compact format. At 7.5pt with line-height 1.5, ~750 characters of body text takes ~55mm of vertical space — leaving no room for prompts. 

**Solution**: skip body text in compact format. The full card text belongs in the A4 Cards.pdf (one card per page).

### 4. `prefer_css_page_size` (snake_case) exists but is less reliable

Playwright's Python API does support `prefer_css_page_size=True` (note: snake_case, NOT `preferCSSPageSize`). However, using explicit `width`/`height` + `margin=0` is more reliable for custom page sizes than relying on CSS @page rules.

### 5. @page CSS rule can conflict with Playwright's page size

Having `@page { margin: 0; }` in the CSS while also passing `width`/`height` to `page.pdf()` can cause Chromium to render content for A4-sized pages, then scale/output for the custom size. Remove or replace `@page` rules when using custom page sizes in Playwright.

### 6. overflow: hidden is critical

Always set `overflow: hidden` on each `.page` div. Without it, any element that extends even 1px beyond the page bounds causes Chromium to create a second page for the overflow content.

### 7. `strip_bold()` required — `**` markers leak into PDF text otherwise

Source MDs commonly use `**bold markers**` (e.g. `**Affirmation:** text`, `**Your healing does.**`). Without stripping, these render as literal `**` characters in the PDF. The `html_build.py` build functions now call `strip_bold()` on all text rendered into the HTML:

```python
def strip_bold(text):
    import re
    return re.sub(r'\*\*(.+?)\*\*', r'\1', text)
```

Applied in: `build_html`, `build_closing_html`, `build_welcome_html`, `build_ritual_html`, `build_journal_html`.

If verify scripts still flag `**` on specific pages:
- Check whether `strip_bold()` is applied to THAT builder function
- Compact-format inline styles may hardcode `escape(text)` without `strip_bold()` — inspect the compact code path
- The regex `\*\*(.+?)\*\*` is lazy — `**text.** more text` matches correctly; but `**text. ** text2**` may leave partial asterisks

### 8. `clean_md()` — prevent Markdown syntax from leaking into PDFs

Source MD files sometimes contain Markdown syntax (`###`, `##`, `---`) that isn't caught by the parser and leaks into the PDF as visible text. The `clean_md()` function removes these artifacts:

```python
def clean_md(text):
    t = re.sub(r'^#{1,4}\s+', '', t)     # ### or ## prefix
    t = re.sub(r'^---+$', '', t)          # isolated --- lines
    t = re.sub(r'\*\*(.+?)\*\*', r'\1', t)  # residual **bold** markers
    return t.strip()
```

**Where clean_md() is applied (2026-06-03):**
- `parse_closing()` — body lines are passed through `clean_md()`; `---` break condition changed from `len(body) > 10` to ANY `---` (Closing Blessing has only 2-4 paragraphs)
- `parse_welcome_sections()` — body lines after `## Section Header` are passed through `clean_md()`
- `parse_journal_welcome()` — welcome/intro text lines passed through `clean_md()`

**Signal:** If Beth's QA report still shows `###`, `##`, or `---` as visible text in the PDF, `clean_md()` is missing from that parser function.

### 11. Parser format variants — ### Card, **Prompts:**, ## Ritual (2026-06-03)

During batch creation of 10 new decks, Morty's output used several format variants the parser didn't originally accept:

**Card headers:**
- Original: only `**Card N — Title**` (double-asterisk wrapped)
- Fixed: also accepts `### Card N — Title` (hash-wrapped)
- Regex: `r'^(?:\*\*|###)\s*Card\s+(\d+)\s*[—–-]\s*(.+?)(?:\*\*)?$'`

**Prompts section headers:**
- Original: only `**REFLECT**`, `**Prompts**`, `**Gentle Prompts`
- Fixed: also accepts `**Prompts:**` (with trailing colon)
- Check: `l.startswith("**Prompts:")`

**Ritual headers:**
- Original: only `### Ritual N — Title` (3 hashes) or `## RITUAL N OF M` (all-caps)
- Fixed: also accepts `## Ritual N — Title` (2 hashes, mixed case)
- Regex: `r'^#{2,3}\s+Ritual\s+(\d+)\s*[—–-]\s*(.+)'` with `re.I`

**Signal:** If a build shows "0 cards parsed" or "Skipping Cards.pdf — no cards", check whether the card source uses `### Card N` instead of `**Card N**`. These now parse correctly.

### 10. Closing Parser `## CLOSING` + `---` break fix (2026-06-03)

**Problem:** Closing MD files use various heading formats:
- `## CLOSING BLESSING & THANK YOU` 
- `## A Closing Blessing`
- `# Closing Blessing & Thank You`
- `**A Closing Blessing**`

The parser only checked exact `"## CLOSING BLESSING"` prefix — `## CLOSING BLESSING & THANK YOU` DID match via startswith, but the `---` break on the NEXT line triggered immediately (`if line.lstrip().startswith("---"): break`) with an empty body, so no content was parsed.

**Fix (2026-06-03):**
- Added `## CLOSING` as a valid match (catches ALL `## CLOSING...` variants)
- Changed `---` break to `len(body) > 1` — only break after at least 1 body paragraph collected
- This fixed "Skipping Closing Blessing — no content parsed" for Inner Child deck

**Signal:** If build says "Skipping Closing Blessing" → the closing parser didn't match the heading format. Add the heading format to the condition list or widen to `## CLOSING`.

### 9. `**Affirmation:**` format — becomes body text, not italic quote

Many decks use `**Affirmation:** Gentle message here` (bold) instead of `*"Gentle message here"*` (italic). The parser checks for italic lines first (`*text*`), and if not found, treats the line as body text. This means:
- No separate italic affirmation block in rendered PDF
- The affirmation text appears as regular body text
- **Not visually broken** — just different styling than the intended design
- Fix: edit source MDs to use `*"text"*` for proper affirmation rendering

## Quick Start for Summer (Subagent)

When delegating to Summer for HTML-based builds:

1. Source is auto-detected from `fertig für claude/<Deck>/MDs/`
2. Output goes to `<source_parent>/pdfs_html/`
3. Command: `python3 vorlagen/html_build.py -d "<Deck Name>"`
4. Uses Hermes venv Python: `C:\Users\kevin\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe`

## Compact Format (89×127mm) — CRITICAL NOTES

The compact format (Product v1.pdf) has specific requirements:

### Chromium PDF Rendering Fixes (2026-06-03)
- **CRITICAL: Use INLINE STYLES for compact format pages.** Class-based CSS causes Chromium to render 2-page spreads (62 pages instead of 31). The `page()` function in `build_html()` generates inline styles when `compact=True`.
- **Set `margin={"top":"0","bottom":"0","left":"0","right":"0"}`** in `page.pdf()` — Chromium adds default margins otherwise.
- **Remove `@page { margin: 0; }` from CSS** — it conflicts with Playwright's page size handling.
- **Set `line-height` explicitly on compact content** — `body { line-height: 1.6 }` causes overflow.
- **Skip card body text in compact** — body text is too long for 89×127mm (saved for A4 Cards.pdf).
- **Diamond corner elements must be inside the gold frame** (negative positioning causes overflow to extra pages).
- **Use page.pdf(width, height) NOT prefer_css_page_size** — the `prefer_css_page_size` parameter in Playwright Python is `prefer_css_page_size` (snake_case) but width/height + margin=0 works more reliably.

### Verified Page Counts
| Format | CSS Classes | Inline Styles | 
|--------|------------|---------------|
| One card | 6 pages (broken) | 1 page ✅ |
| Full deck (28 cards) | 62 pages | 31 pages ✅ |

### What Works
- Renders at 89×127mm with correct gold frame
- Single page per card (no blank spread pages)
- Theme-specific SVG decorations (circles)
- Full card content: title, theme, affirmation, 4 prompts
- Diamond corner elements
- Theme color gradient backgrounds

### What Doesn't (yet)
- Body text (too long for compact — skipped)
- Grok image embedding (planned for future)

### 12. `display: flex` on body blocks `page-break-after: always` in Chromium PDF

**Problem:** When a `<body>` element has `display: flex`, Chromium's PDF engine ignores `page-break-after: always` and `break-after: page` on child elements.

**Fix:** Remove `display: flex` from the body. Page containers center content with `display: flex; flex-direction: column; align-items: center;`.

### 13. `page-break-after` DIREKT im CSS, nicht nur @media print (2026-06-05)
Chromium PDF rendert `@media print` Regeln unzuverlässig. `page-break-after: always` MUSS direkt auf den Page-Klassen stehen:

```css
.journal-page { overflow: hidden; page-break-after: always; break-after: page; }
```

### 14. ALLE Page-Container brauchen `overflow: hidden` (2026-06-05)
Betroffene Klassen: `.welcome-page`, `.ritual-page`, `.closing-page`, `.journal-page`, `.journal-quote-page`, `.journal-week-page`, `.journal-blessing-page`, `.print-page`, `.product-card`. Ohne overflow: hidden schiebt Chromium Überlauf auf Extraseiten.

### 15. page_spec = exakte CSS min-height (2026-06-05)
page_spec height MUSS exakt der CSS min-height entsprechen. Jeder Pixel mehr = Weissraum.
- welcome-page 1123px → (794, 1123)
- ritual-page 877px → (620, 877)
- closing-page 880px → (620, 880)
- journal-page 1123px → (794, 1123)
- print-page 877px → (620, 877)
- product-card 830px → (560, 830)

### 16. @media print: page-break-after für ALLE Page-Typen
```css
@media print {
  .welcome-page { page-break-after: always; }
  .ritual-page { page-break-after: always; }
  .closing-page { page-break-after: always; }
  .journal-page { page-break-after: always; }
  .journal-quote-page { page-break-after: always; }
  .print-page { page-break-after: always; }
  .product-card { page-break-after: always; }
}
```

### 13. Welcome Builder Italic/`**` Collision — `display: flex` is NOT the cause here

A line like `**Anchor With Ritual.** Before pulling... *I am here.*` starts with `**` AND ends with `*`.

**Fix:** Check for mid-line `**` BEFORE the italic/bold conditions:
```python
if "**" in line[2:-2] if len(line) > 4 else False:
    body_paras += '<p>' + escape(strip_bold(line)) + '</p>'
elif line.startswith("**") and line.endswith("**"):
    # pure bold
elif line.startswith("*") and line.endswith("*"):
    # pure italic
else:
    body_paras += '<p>' + escape(strip_bold(line)) + '</p>'
```

**Signal:** QA reports `**` on a Welcome Guide page that contains both `**bold**` and `*italic*` markers on the same line.

## Lessons from the 5-Deck Batch Build (2026-06-03)

The following lessons were learned by building all 5 decks (30 PDFs) in sequence. Each deck exposed different edge cases:

### Deck 1: The Cycle Breaker Oracle
- **Ritual parser missing format**: MDs used `### Ritual N — Title` — parser only checked `## RITUAL N OF M`. Fix: add `### Ritual N — Title` with `re.I` flag, checked FIRST.
- **Closing parser missing format**: `**A Closing Blessing**` (asterisk-wrapped). Fix: add heading-strip + case-insensitive check.
- **strip_bold() missing from card templates**: `**` leaked into Cards.pdf and Product v1.pdf text. Fix: add `strip_bold()` to card content rendering (both compact inline and non-compact class-based paths).

### Deck 2: The Father Wound Healing Oracle
- **Journal format divergence**: `**Day N** – prompt` (bold day only, prompt on same line) NOT `**Day N — Title**` (full bold, next line prompt). Fix: detect closing `**` after number → extract prompt from same line.
- **Separate content files**: Ritual, Journal, Closing exist as separate MDs. The fuzzy filename matcher needs substrings — underscore-named journal files (`*_30_Tage_*.md`) do NOT match journal_pattern's `30-tage` (hyphen). **Fix: create symlink or copy with dash name**.
- **Closing file naming**: `Closing Blessing & Thank You.md` works because it contains both "closing" and "blessing".

### Deck 3: The Gentle Inner Child Healing Oracle
- **CRITICAL — CSS classes break compact format**: When compact (89×127mm) rendering used CSS classes instead of inline styles, Chromium produced 62 pages (2-page spreads) instead of 31. **Fix: inline styles ONLY for compact mode.** The `page()` function must generate `style=` attributes for every element when `compact=True`.
- **Welcome Guide with rich formatting** (6 pages, embedded rituals text) works correctly when parser handles mixed content.

### Deck 4: The Relationship Healing Oracle
- **strip_bold() must be in BOTH code paths**: The card rendering has two branches (compact inline and non-compact class-based). Both need `strip_bold()` on title, affirmation, body, and prompts. Missing one branch causes `**` artifacts on only one output format (A4 Cards.pdf vs compact Product v1.pdf).

### Deck 5: The Self-Compassion Oracle
- **Welcome Builder italic collision** (THE HARDEST BUG): A line like `**Anchor With Ritual.** Before pulling... *I am here.*` starts with `**` AND ends with `*`. Old condition order: `if startswith("**") and endswith("**")` → `elif startswith("*") and endswith("*")` → `else` (strip_bold). The line ends with `*` → matched the italic branch → `line.strip("*")` only stripped outer `*`, leaving `**Anchor With Ritual.** Before...` → rendered `Anchor With Ritual.** Before` in the PDF.
  - **Fix: Check for mid-line `**` FIRST** — `if "**" in line[2:-2] if len(line) > 4 else False:` catches lines with inner bold markers before the italic/bold branches can misclassify them.
  - **Symptom in QA**: Verify script reports `**` on a Welcome Guide page that contains both `**bold**` segments and `*italic*` spans on the same line.
  - **Lesson: `line.strip("*")` is dangerous** — it only removes leading/trailing `*`, leaving mid-line markers intact. Never use `strip("*")` as a substitute for regex-based `strip_bold()`.

### Common Thread — What to ALWAYS check after building a NEW deck
1. Run verify script FIRST — every time
2. If any `**` artifacts: check both compact and non-compact code paths for missing `strip_bold()`
3. If welcome PDF has `**`: check the italic/welcome-builder condition order (Pitfall #9)
4. If any PDF is MISSING (only 5 generated): check source filename substrings match the pattern dictionary
5. If page count is doubled: zero-margins bug (Pitfall #1)

## Debugging Failed PDFs

When verify fails, follow this order:

1. **Run verify script** on the specific deck's `pdfs_html/` or `PDFs/` dir
2. **Check page count vs expected** (see table under "What it generates")
3. **Check for blank pages** — Chromium margin bug (see Pitfall #1)
4. **Check for `**` artifacts** — strip_bold missing from a builder, or the welcome-builder italic collision (Pitfall #9)
5. **Check source file naming** — missing "Product v1" in filename, journal filename with underscores vs hyphens
6. **Check parser formats** — see "Accepted variants" under each section below

### Diagnostic Flow for Missing/Blank `**`-infested PDFs

| Symptom | Likely Root Cause | Fix |
|---------|------------------|-----|
| Product v1 = 62 pages (doubled) | CSS classes in compact mode | Use inline styles only |
| Cards.pdf = 31 pages with `**` on every card | strip_bold missing from card template content | Add strip_bold() to title/aff/body/prompts in both branches |
| Journal.pdf = 18 pages (should be 31) | `**Day N** – prompt` single-line format not parsed | Journal parser needs bold-day-on-same-line detection |
| Welcome Guide page N has `**` mid-line | Italic/`**` collision (line has BOTH bold and italic markers) | Reorder condition check: mid-line `**` before start/end patterns |
| Ritual Companion.pdf pages 4-6 have `**` | Same italic/`**` collision in ritual builder | Add mid-line `**` check before italic branch (same fix as Pitfall #9) |
| Closing Blessing.pdf = 0 pages / missing | Closing heading format not recognized | Check: `## CLOSING`, `# CLOSING`, `**A Closing**, `## A CLOSING` |
| Ritual Companion.pdf = 0 pages | Ritual heading uses `### N — Title` | Need `###` + `N — Title` regex BEFORE `## N OF M`|

## Print-Sheet Grid Layouts (Flipbook → Print Sheets)

**Use case:** Convert an interactive flipbook/card HTML (52 cards, affirmations, etc.) into A4 printable sheets with a card grid — 3×3 (9 per page), 2×3 (6 per page), etc.

**Key difference from deck PDFs:** This is a *repackaging* of existing card content into a grid, not a full deck build with parser + 6 PDF types.

**Approach:**
1. Extract cards (affirmations array or DOM text) from the source HTML
2. Build static HTML with CSS Grid (`repeat(3, 1fr)`) — **no JavaScript rendering**, Chromium PDF doesn't wait for JS
3. Miniaturize the card design: same colors/fonts/frames, but smaller (6–8pt text, tighter margins)
4. Split N cards into sheets of 9 → `ceil(N/9)` pages, last page may have fewer
5. Render via Playwright: `page.pdf(width="210mm", height="297mm", margin=0, print_background=True)`
6. Standalone `.py` script (avoid nested-quote escaping issues in `terminal()`)

**See `references/print-sheet-grid-layouts.md`** for full workflow, CSS recipes, and troubleshooting.

## Premium Design System v2 (Luxury Edition)

When Scott asks for "hochwertig", "premium", "luxury", or "beautiful" PDFs, use the
**Premium Design System v2** instead of the standard design. Files:

- `premium_build.py` — Enhanced builder with double gold frame, SVG corner ornaments,
  paper texture, improved typography
- `roacle_premium_theme.css` — Premium CSS (~15 KB)

Built for and tested on **The Abandonment Wound Healing Oracle** (2026-06-04).
See `references/premium-design-v2.md` for full details, file sizes, and quick start.

**Key differences from standard:**
- Double gold frame (outer 1px + inner 0.5px) with filigree SVG corner ornaments
- Paper texture background (subtle gradient + repeating lines)
- 24mm/22mm page margins (more whitespace)
- 28pt/700-weight cover title, 20pt/700-weight card titles
- Two-column contents pages with theme separators
- Journal lines with corner decorations
- ~2× file size for richer visuals

**Note:** The premium files currently live in `tests/<test-name>/`. Copy to `vorlagen/`
to make them permanent.

---

The `html_build.py` parser reads source MD files. Several format variants are accepted.

⚠️ **CRITICAL: Source file naming** — the build script uses `find_file()` which checks for substrings in filenames. If the expected file isn't found, that PDF is skipped.

| PDF | Lookup patterns | Common miss |
|-----|----------------|-------------|
| Product v3 | `product v3`, `product` (checked BEFORE v1) | `28 Cards with Prompts.md` has NO "product" in name → **skipped**. Rename to include "Product v3" or "Product v1" |
| Product v1 | `product v1`, `product` (checked AFTER v3) | same |
| Welcome Guide | `welcome guide`, `welcome` | usually fine |
| Ritual | `ritual` | `Gentle Ritual Companion.md` matches ✅ |
| Journal | `journal`, `30-day`, `30-tage` | `*_30_Tage_*.md` (underscore) does NOT match `30-tage` (hyphen) → **skipped**. Create a copy with `-30-Day-` in the name |
| Closing | `closing`, `blessing` | `Closing Blessing & Thank You.md` matches ✅ |

Always verify after first build that all 6 PDFs were actually generated (not silently skipped).

### Cards (Product v1.md)

```text
## THEME NAME (## or ###)
---
**Card 1 — Title**
*"Affirmation in italics"*       ← italic variant
Body text paragraph.

**REFLECT** or **Prompts**
- Prompt 1 or 1. Prompt 1
- Prompt 2
---
```

**v3 card format (2026-06-03):** The v3 Product standard adds a richer card structure:
```text
## THEME NAME (H2 for theme, all-caps)
### Card 1 — Title
*"Affirmation quote in italics"*
Body text paragraph with gentle explanation.

**REFLECT**
x Frage 1 (Körperorientiert)
x Frage 2 (Reflektiv)
x Frage 3 (Erkenntnis)
x Frage 4 (Handlung)
```
Key differences from v1:
- Theme is H2 (`## THEME NAME`), not H3 (`### Theme Name`)
- Longer body text between quote and REFLECT (4-5 sentences)
- REFLECT questions use `x ` bullets instead of `- ` or `1. `
- Empty lines inside the REFLECT block are allowed (parser no longer breaks on blank lines)

**Accepted variants for Card format:**
- **Card header**: `**Card N — Title**` (preferred) or `### Card N — Title` (hash-wrapped)
- **Affirmation**: `*"Affirmation text"*` (italic) or `**Affirmation:** text` (bold — becomes body text if no italic line present; displayed in body, not as separate quote)
- **Prompts header**: `**REFLECT**`, `**Prompts**`, `**Prompts:**` (with colon), or `**Gentle Prompts`
- **Prompt list**: `- text` (dash), `1. text` (numbered), or `x text` (v3 style, with `x ` prefix)
- **Theme headers**: `### THEME NAME` (all-caps detected as theme) or `## Theme Name — subtitle` or `## THEME NAME` (H2 in v3 format)
- **Separator**: `---` between cards

### Rituals (Gentle Ritual Companion.md)

```text
### Ritual 1 — Title                              ← preferred format
Body text with numbered steps.

--- or ## RITUAL N OF M                           ← legacy format

## RITUAL 1 OF 4 — Title                          ← v3 format (RITUAL X OF M — Title)
*Duration: 20–30 minutes*
*"Quote..."*
Numbered steps 1-5
```

**Accepted variants for Ritual format:**
- `### Ritual N — Title` (3 hashes, title on same line — preferred)
- `## Ritual N — Title` (2 hashes, title on same line — also accepted)
- `## RITUAL N OF M` then `### Title` on next line (legacy all-caps)
- `## RITUAL X OF M — Title` (v3 format — regex captures title after `—` or `–`)
- All are case-insensitive via `re.I`
- `#{2,3}` regex accepts both 2 and 3 hash markers
- Body: everything until next `### Ritual`, `## Ritual`, `## RITUAL`, or `---`

### Journal (30-Day Journal.md)

```text
**Day 01 — Title**                                ← preferred (title + prompt on separate lines)
Prompt text on next non-empty line

**Day 01** – Prompt text on same line             ← alternate (no separate title)
```

**Accepted variants for Journal format:**
- `**Day N — Title**` — wraps entire line in `**`. Title captured from between `**...**`. Prompt = next non-empty line.
- `**Day N** – prompt text` — closing `**` after number. Title = "Day N" (auto-generated), prompt = text after dash on same line. This format does NOT skip blank lines or next-day headers as prompts.

### Welcome Guide (Welcome Guide.md)
```text
## SECTION HEADING
Body text paragraphs (can contain **bold markers** — auto-stripped)
```
- Sections split by `## ` headers
- `**bold markers**` in body text are auto-stripped via `strip_bold()`
- Lines starting+ending with `**` are rendered as bold HTML

### Closing Blessing (Closing Blessing & Thank You.md)
```text
## CLOSING BLESSING & THANK YOU  OR  # Closing Blessing & Thank You  OR  **A Closing Blessing**
Blessing text
```
**Accepted format variants:**
- `## CLOSING BLESSING...` (case-insensitive)
- `# CLOSING BLESSING & THANK YOU` (case-insensitive)
- `# CLOSING...` (case-insensitive)
- `**A Closing Blessing...` or `A Closing Blessing...`
- `## A Closing Blessing...` (case-insensitive)

## PDF Reverse-Engineering Workflow (2026-06-04)

When a deck exists ONLY as PDFs (no Markdown sources), use this workflow to create reusable HTML templates:

### Step 1: Analyze PDFs with PyMuPDF

Extract fonts, colors, sizes, page structure, and ALL content from the original PDFs:
```bash
python3 -c "import fitz; doc=fitz.open('deck.pdf'); [print(f'Page {i}: Font={s[\"font\"]}, Size={s[\"size\"]:.1f}, Color=#{s[\"color\"]:06x} | {s[\"text\"][:60]}') for i in range(min(5,len(doc))) for b in doc[i].get_text('dict')['blocks'] if 'lines' in b for l in b['lines'] for s in l['spans']]
```

**Capture:** page dimensions, font families+sizes per element, color hex values (never pure black), bullet chars, background colors, ALL wording (cards, rituals, journal, closing).

### Step 2: Generate HTML Templates

With extracted data, create 1:1 HTML replicas containing all content + design tokens. Each PDF format needs:
- A4 (210×297mm) → CSS 794×1123px
- A5 (148×210mm) → CSS 559×794px  
- 89×127mm compact → CSS ~335×480px
- Use `overflow:hidden` on each page div
- Decorative elements as explicit HTML divs (no CSS ::before/::after)
- Google Fonts for matching typography
- `@media print` rules

### Step 3: Save as Reusable Templates

```
Rick Sanchez/<deck>-html/     ← HTML copies of all 6 PDFs
├── 01_WelcomeGuide.html
├── 02_RitualCompanion.html
├── 03_ClosingBlessing.html
├── 04_Journal.html
├── 05_PrintGuidebook.html
└── 06_ProductV3.html
```

For future decks, copy HTMLs and swap content (card titles, affirmations, prompts, rituals).

### Step 4: Render HTML to PDF via Playwright

```python
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(f"file:///path/to/file.html", wait_until="networkidle")
    page.pdf(path="output.pdf", width="210mm", height="297mm",
             margin={"top":"0","bottom":"0","left":"0","right":"0"},
             print_background=True)
    browser.close()
```

### Design Variant: Anger & Resentment (Non-v3 Standard)

| Element | Anger Design | v3 Standard |
|---------|-------------|-------------|
| Anrede | "Dear One Carrying Anger" | "Dear Worried Heart" |
| Hauptfarbe | `#A84848` (kräftiges Rot) | Pastell-Akzente |
| Akzente | `#C4A24A` (Gold) | Creme `#F2EEE7` |
| Hintergrund | `#F5F0E6` | `#F2EEE7` |
| Bullets | `◆` Diamond | `x` |
| Fonts | EB Garamond, Jost, Georgia | Playfair Display, Cormorant Garamond |
| REFLECT | "R E F L E C T" (spaced) | "REFLECT" oder "Prompts" |

Use this variant for anger/resentment/shadow/boundary themes. See `references/anger-resentment-design.md`.

## Test Folder Convention (User Preference)

When running experimental or test builds with the HTML engine, follow this structure:

```
Rick Sanchez/tests/<test-name-date>/
├── PDFs/       ← Generated PDFs (copy from output dir)
├── MDs/        ← Source content MDs (copy from source dir)
└── (optional) build scripts for reference
```

Rules:
- Create a NEW named subfolder for each test (date-stamped)
- Never reuse or overwrite a test folder
- Include both PDFs AND source MDs so the test is self-contained
- Also copy `html_build.py` and `roacle_html_theme.css` if testing engine changes

## Post-Build Steps (after successful build)

1. Copy PDFs to test folder (or to fertig/ for production)
2. Update inventory CSV: change status from `Planned` to `New`
3. Sync second CSV copy (`shutil.copy2(src, dst)`)
4. Verify no duplicate product names in CSV
5. Update XLSX inventory if maintained

## What's New in 1.4.0 (2026-06-04)

- **PDF Reverse-Engineering Workflow**: New section documenting how to recreate existing PDF decks as HTML templates using PyMuPDF analysis + Claude HTML generation
- **Anger & Resentment Design Variant**: Full design system reference (`references/anger-resentment-design.md`) for the bolder, red/gold/diamond-bullet variant used by anger/resentment/shadow-work decks
- **Playwright PDF Render Code**: Ready-to-use Python snippet for rendering HTML→PDF with correct margins and page sizes
