# Per-Page Rendering Architecture

## Why page-break-after doesn't work

After 50+ patch iterations on `generate_deck.py`, these CSS approaches were ALL unreliable:

| Approach | Result | Root Cause |
|----------|--------|------------|
| `@media print { .page { page-break-after: always; } }` | ❌ Ignored | Chromium PDF doesn't apply @media print |
| `.page { page-break-after: always; }` | ⚠️ Intermittent | Fails on flex containers, some layout modes |
| `.page { break-after: page; }` | ⚠️ Same | Same root cause |
| `overflow: hidden` on page div | ❌ Extra pages | Chromium creates PDF pages independently of CSS overflow |
| `display: flex` on body | ❌ Blocks breaks | flex container overrides page-break behavior |
| Viewport matching page_spec | ⚠️ Partial | Works for simple layouts, fails for nested flex |

**Verdict:** Multi-page HTML → PDF rendering is fundamentally unreliable in Chromium when pages have variable content heights.

## The per-page solution

### Architecture
```
generate_deck_v2.py
├── load_data() → deck + supp from JSON
├── build_welcome() → appends (id, w, h, html) to pages[]
├── build_rituals() → appends pages
├── build_closing() → appends pages
├── build_journal() → appends pages
├── build_print_guidebook() → appends pages
├── build_product_v3() → appends pages
├── render_page(html, w, h, path) → single PDF page
└── merge_pdfs([paths], output) → combined PDF
```

### Key functions

**wrap_page(html_content, css, extra_style)** — wraps page HTML in full document:
```python
def wrap_page(html, css_content):
    return f'''<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>{css_content}</style>
</head><body>{html}</body></html>'''
```

**render_page(html_str, w, h, output_pdf)** — renders single page via Playwright subprocess:
```python
def render_page(html_str, width_px, height_px, output_pdf):
    # Write HTML to temp file (avoids Windows 260-char cmdline limit)
    tmp_html = output_pdf.with_suffix(".html")
    tmp_html.write_text(html_str, encoding="utf-8")
    
    # Subprocess runs Playwright
    script = f'''...page.goto("file:///" + html_file)...
    page.pdf(path=pdf, width=f"{w}px", height=f"{h}px",
             margin={{"top":"0","bottom":"0","left":"0","right":"0"}},
             print_background=True)'''
    
    subprocess.run([python, "-c", script], timeout=60)
    os.unlink(tmp_html)  # cleanup
```

**merge_pdfs(pdf_pages, output_path)** — joins individual pages with PyMuPDF:
```python
def merge_pdfs(pdf_pages, output_path):
    output = fitz.open()
    for page_path in pdf_pages:
        src = fitz.open(page_path)
        output.insert_pdf(src)
        src.close()
    output.save(output_path)
    output.close()
    # Cleanup temp PDFs
    for p in pdf_pages:
        os.unlink(p)
```

### Page dimension constants
```python
A4_W, A4_H = 794, 1123       # 210×297mm
A5_W, A5_H = 559, 794        # 148×210mm
RITUAL_W, RITUAL_H = 620, 877    # 164×265mm
PRINT_W, PRINT_H = 620, 877      # 164×265mm
COMPACT_W, COMPACT_H = 560, 830  # ~89×127mm
```

### CSS requirements per page type
Each CSS page class must set `overflow: hidden` directly (not in @media print):
```css
.welcome-page { overflow: hidden; }
.ritual-page { overflow: hidden; }
.closing-page { overflow: hidden; }
.journal-page { overflow: hidden; }
.print-page { overflow: hidden; }
.product-card { overflow: hidden; }
.journal-quote-page { overflow: hidden; }
.journal-week-page { overflow: hidden; }
.journal-blessing-page { overflow: hidden; }
```

### Windows filename limit workaround
`[WinError 206] Der Dateiname oder die Erweiterung ist zu lang` occurs when embedding HTML directly in `-c` script argument. Windows has a 260-character command line limit. **Fix:** Write HTML to a temp file first, then use `page.goto("file:///" + tmp_html)` in the subprocess script.

## Comparison: v1 vs v2

| Aspect | v1 (generate_deck.py) | v2 (generate_deck_v2.py) |
|--------|----------------------|------------------------|
| Rendering approach | All pages in 1 HTML → page-break | Each page individually → merge |
| Hardcodings | 20+ CEN-specific strings | Zero — all from JSON |
| Build time | ~2 min (all 6 PDFs) | ~6 min (per-page rendering is slower) |
| Reliability | Page 10-15% have overflow issues | No overflow (exact fit) |
| QA passes | ~80% | 100% (no empty/overflow pages) |
| CSS complexity | High (3 fix attempts per page type) | Low (each page is independent) |
| New deck effort | 20+ patches per deck | Write JSONs only |

## When to use each approach
- **v1 (multi-page HTML):** Quick previews, rapid prototyping, iterative content design
- **v2 (per-page):** Final production PDFs, customer-facing output, decks needing pixel-perfect layout