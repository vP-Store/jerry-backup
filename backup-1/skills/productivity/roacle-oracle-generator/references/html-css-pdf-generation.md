# HTML/CSS PDF Generation (Playwright)

## Overview

Alternative PDF pipeline using HTML+CSS→PDF via Chromium (Playwright). Produces visually richer PDFs with real CSS rendering — gradients, Google Fonts, Flexbox, CSS Paged Media — compared to fpdf2's manual positioning.

## When to Use

- User asks for "beautiful" or "Claude-like" PDFs with visual design
- User wants to test or evaluate HTML/CSS PDF generation
- User explicitly wants Google Fonts, CSS gradients, rounded corners, or Flexbox layouts
- As a complementary approach to fpdf2 for specific formats (e.g., Welcome Guide as A5 looks particularly good in HTML/CSS)

## Prerequisites

```bash
# Install Playwright (in Hermes venv)
uv pip install playwright

# Install Chromium browser
/c/Users/kevin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe -m playwright install chromium
```

## Architecture

```
html-pdf-test/
├── roacle_design.css        # Shared CSS design system
├── generate_html_pdfs.py    # Main generator script
└── output/                  # Generated PDFs
    ├── Product v1.pdf       (89×127mm compact)
    ├── Welcome Guide.pdf    (A5)
    ├── Cards.pdf            (A4)
    ├── Gentle Ritual Companion.pdf (A4)
    ├── 30-Day Journal.pdf   (A4)
    └── Closing Blessing.pdf (A4)
```

## CSS Design System (`roacle_design.css`)

Color palette:
- `--cream: #FFF8F0` / `--cream-dark: #F5EDE0` — page background
- `--gold: #C9A96E` / `--gold-light: #E8D5A8` — borders, decorations
- `--brown: #4A3525` — headings and body text
- `--brown-muted: #8B7355` — secondary text
- `--sage: #8BA88A` — accent

Fonts (Google Fonts):
- **Playfair Display** — headings, card titles (serif, elegant)
- **Cormorant Garamond** — body text (readable serif)
- **Dancing Script** — affirmations, decorative text (cursive)

Layout features:
- `.gold-frame` — absolute-positioned border with diamond markers (◆) at corners
- `.cover` — centered with ornament, divider, and meta text
- `.card-page` — Flexbox centered layout with number, title, divider, affirmation, prompts
- `.journal-day` — Flexbox column with day header, prompt box, and writing lines
- `.welcome-section` — flowing text with info-box for notes
- `.blessing-content` — centered with scripture-style quote block
- `.compact` — media-query-like override for 89×127mm pages (smaller fonts, tighter margins)

## Generator Script Pattern

The generator script (`generate_html_pdfs.py`) follows this structure:

1. **Data layer** — deck name, cards list (theme, title, affirmation, prompts), rituals, journal prompts
2. **HTML builders** — functions returning HTML strings (avoid f-string backslash issues on Python 3.11)
3. **PDF generators** — functions that compose pages → `wrap_html()` → `_render_pdf()`
4. **Main** — orchestrates all 6 PDF jobs

Key function signature:
```python
def _render_pdf(html, output_path, **kwargs):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(html, wait_until="networkidle")
        page.pdf(path=str(output_path), print_background=True, **kwargs)
        browser.close()
```

## Pitfalls

### 1. No backslashes in Python 3.11 f-string expressions
```python
# BROKEN (Python < 3.12):
f"...{body.split('\n')}..."
# FIX: extract to variable first:
lines = body.split("\n")
f"...{lines}..."
```
The Hermes venv runs Python 3.11.15. Backslash escapes inside `{...}` f-string expressions are only supported in Python 3.12+.

### 2. Absolute paths for Playwright PDF output
Playwright's `page.pdf()` needs an absolute path — relative paths get a permission error on Windows:
```python
# BROKEN:
page.pdf(path="output.pdf", ...)  # PermissionError
# FIX:
page.pdf(path=r"C:\Users\kevin\Desktop\output.pdf", ...)
```

### 3. Google Fonts need internet
Google Fonts imports require network access on first render. The CSS loads them via `@import url(...)`. For offline use, download fonts and switch to `@font-face` with local paths.

### 4. Compact format (89×127mm) fine-tuning
The `.compact` CSS class scales down fonts but may need per-card adjustment for long titles or affirmations. The current approach reduces:
- Cover title: 28pt → 16pt
- Card title: 20pt → 12pt
- Card affirmation: 14pt → 10pt
- Card prompts: 11pt → 8pt

### 5. wait_until matters
`page.set_content(html, wait_until="networkidle")` ensures fonts and external resources finish loading before PDF generation. Without this, Google Fonts may not render in the PDF.

## Comparison: HTML/CSS vs. fpdf2

| Feature | HTML/CSS (Playwright) | fpdf2 |
|---------|----------------------|-------|
| Typography | Google Fonts, any web font | Built-in fonts only (or .ttf files) |
| Layout engine | CSS Flexbox/Grid | Manual x,y positioning |
| Rounded corners | `border-radius` | Manual arc drawing |
| Gradients | CSS `linear-gradient` | Manual shape filling |
| File size | 100-280 KB per PDF | 50-60 KB per PDF |
| Repeatability | Identical each run | Identical each run |
| Internet needed | Yes (Google Fonts) | No |
| Render accuracy | 100% (Chromium) | 100% (deterministic) |

## Script Reference

The full generator script is at `templates/html-pdf-generator-template.py` in this skill directory.
The CSS design system is the same generator's companion — copy both together.
