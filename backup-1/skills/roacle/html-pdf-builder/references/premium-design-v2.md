# Premium Design System v2 — Luxury Gold Edition

## Overview

The Premium Design System v2 is an enhanced HTML+CSS design layer for the pdf-engine.
It upgrades the standard gold-frame design with:

- **Double gold frame** — outer (1px) + inner (0.5px) with filigree SVG corner ornaments
- **SVG corner ornaments** — hand-drawn paths in each corner with circles and filigree curves
- **Paper texture** — subtle background gradient + repeating line overlay for a tactile feel
- **Enhanced typography** — Playfair Display 700 headings, Dancing Script 600 script, refined spacing
- **Ornamental dividers** — gradient lines with star/diamond decorations
- **Two-column contents pages** — with theme separators
- **Journal line decorations** — corner marks on journal lines

## Files

- `premium_build.py` — Enhanced build script based on `html_build.py` v1
- `roacle_premium_theme.css` — Premium CSS design system (~15 KB)

## Key CSS improvements over v1

| Feature | v1 (standard) | v2 (premium) |
|---------|---------------|--------------|
| Gold frame | Single 1.2px border | Double frame (1px + 0.5px) |
| Corner decoration | Diamond (unicode) | SVG filigree paths + diamond |
| Page background | Solid cream (#FFF8F0) | Subtle paper texture gradient |
| Page margins | 22mm/20mm | 24mm/22mm (more whitespace) |
| Cover title | 26pt, 600 weight | 28pt, 700 weight, darker brown |
| Card title | 18pt, 600 weight | 20pt, 700 weight |
| Card divider | Simple gradient line | Gradient line + diamond markers |
| Contents page | Single column | Double column, theme separators |
| Journal prompt box | Solid border | Dashed border with gradient bg |
| Prompt numbering | Standard ol counter | Custom counter with gold numbers |

## Theme colors

The premium system uses slightly stronger opacity for decorative circles (0.10 vs 0.06) and
adds subtle SVG wave paths for a more organic feel. Each theme gets its own gradient section.

## When to use

Use this when Scott asks for "hochwertig", "luxury", "premium", or "beautiful" PDFs.
The standard html_build.py is faster and produces smaller files; premium_build.py produces
visually richer output at ~2× the file size.

## Quick start

```bash
# Navigate to test folder with premium files
cd tests/<test-name>/

# Build all 6 PDFs
python3 premium_build.py --deck "The Deck Name" --source "path/to/MDs/" --output "path/to/PDFs/"

# The premium files live in the tests/ folder, not in vorlagen/
# Copy premium_build.py + roacle_premium_theme.css to vorlagen/ to make permanent
```

## File sizes (typical)

| PDF | v1 standard | v2 premium |
|-----|-------------|------------|
| Product v3.pdf | ~384 KB | ~700 KB |
| Cards.pdf | ~796 KB | ~1.2 MB |
| Welcome Guide.pdf | ~150 KB | ~284 KB |
| Gentle Ritual Companion.pdf | ~200 KB | ~270 KB |
| 30-Day Journal.pdf | ~480 KB | ~2.5 MB |
| Closing Blessing.pdf | ~73 KB | ~114 KB |

## Known quirks

- The premium CSS uses `::before` pseudo-elements only for the paper texture and the
  journal line corner decorations. Everything else uses explicit HTML elements.
- Google Fonts may not render offline after cache expiry. `wait_until="networkidle"`
  ensures full font load before PDF generation.
