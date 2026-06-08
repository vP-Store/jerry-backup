# Welcome Guide — A5 Format (148×210mm)

## Overview
The Welcome Guide is an **A5 document** (148×210 mm, portrait) with 3 pages: cover + welcome content + how-to/important note.

## Page Structure
| Page | Content |
|------|---------|
| p1 | **Cover** — deck title, "Your gentle journey begins here" subtitle, Roacle branding |
| p2 | **Welcome** — "My dear one..." letter, deck description, gentle invitation |
| p3 | **How to Use + Important Note** — instructions (bullet points), closing reassurance, trauma-informed disclaimer |

## A5-Specific Design
A5 is 148×210 mm. Key coordinate adjustments vs A4:
```python
FPDF("P", "mm", (148, 210))
MARGIN = 8
PW, PH = 148, 210
# Border frame: outer at 8mm, inner at 11mm
self.rect(8, 8, 132, 194)
self.rect(11, 11, 126, 188)
```

## Font Sizes (scaled for A5)
- Deck title (cover): 16pt
- Subtitle: 9pt
- Section heading: 11pt
- Body: 8.5pt
- Bullets: 8pt
- Footer: 6pt

## Implementation Notes
- **CRITICAL: lm() before multi_cell** on content pages — otherwise text starts at default left margin (10mm) instead of inside gold box (8mm)
- Footer at y=195mm (not 200mm) to stay inside bottom border
- Cover has decorative bottom bar only (no text footer)
- 7 gold diamonds across top and bottom
- Script reference: `generate_welcome_guide.py` in Jerry workspace
