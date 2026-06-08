# 30-Day Gentle Recovery Journal — Each Day on Own Page

## Overview
A4 document (210×297 mm), 33 pages: cover + intro + 30 daily pages + closing reflection.

## Page Structure
| Pages | Content |
|-------|---------|
| p1 | **Cover** — deck title + "30-Day Gentle Recovery Journal" |
| p2 | **Intro** — "This journal is designed to be soft..." |
| p3-p32 | **Day 1–30** — each day on its own page |
| p33 | **Closing Reflection** — "You did it..." message |

## Per-Day Page Design
- Same navy/gold theme as Ritual Companion (double border, diamond ornaments, bg pattern)
- "Day N" gold header at top (7.5pt)
- Gold ruler/divider with diamond
- Gold-bordered prompt box with:
  - Card number + "Day N" in gold bold
  - Prompt text in warm cream italic
  - 4 small corner diamonds inside the box
  - Subtle panel fill
- Journaling lines (10 horizontal lines for writing)
- Footer with deck name + diamonds

## MD Source Parsing
Parse `**Day N** – [prompt]` pattern:
```python
import re
m = re.match(r'\*\*Day\s+(\d+)\*\*\s*[–—]\s*(.+)', line)
```

## Implementation Notes
- Page size: A4 → `FPDF("P", "mm", "A4")`
- **Journaling lines**: draw ~10 thin horizontal lines in border color below the prompt box
- Footer at y=278-280mm
- Prompt box: fill Panel color + gold border (0.12mm), with 4 small diamonds at corners
- Each day starts on a fresh page, not continuing from previous
- Script reference: `generate_journal_pdf.py` in Jerry workspace
