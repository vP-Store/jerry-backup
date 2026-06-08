# fpdf2 Design Techniques for Roacle PDFs

## Sources of these techniques
Developed and refined across v1→v2→v3 of `generate_pdfs.py` in the 2026-06-02 session.
The working v3 script is at `templates/pdf_generator_template.py` in this skill.

## Critical: Position Management (Biggest Pitfall)

**The "Not enough horizontal space" error**: fpdf2's `multi_cell(w=0, ...)` uses the remaining
space from the current x-position to the right margin. If a prior `cell()` or `set_x()` call
left x near or past the right margin, multi_cell crashes.

**Fix — always reset x before text:**
```python
def lm(self):
    """Reset x to left margin — call before EVERY multi_cell/write."""
    self.set_x(MARGIN)

# Then in every content method:
def body(self, text):
    self.lm()  # ← CRITICAL
    self.set_font("B", "", 9)
    self.set_text_color(*C_TEXT)
    self.multi_cell(0, 5, text.strip())
```

This applies to: `body()`, `italic()`, `bold_text()`, `bullet()`, `callout()`, `section()`,
`subsection()` — any method that calls multi_cell with w=0.

## Sacred Geometry Cover Symbol

Draw a layered circle + diamond + ray pattern as a cover focal point:

```python
def _cover_symbol(self, cx, cy, r=18):
    # Outer ring (36-segment polygon approximates a circle)
    pts = [(cx + r * math.cos(2 * math.pi * i / 36), cy + r * math.sin(2 * math.pi * i / 36))
           for i in range(36)]
    self.set_draw_color(*C_GOLD)
    self.set_line_width(0.4)
    self.polygon(pts, style="D")

    # Inner ring (scaled 0.7)
    r2 = r * 0.7
    pts2 = [(cx + r2 * math.cos(2 * math.pi * i / 36), cy + r2 * math.sin(2 * math.pi * i / 36))
            for i in range(36)]
    self.set_draw_color(*C_GOLD_DM)
    self.set_line_width(0.2)
    self.polygon(pts2, style="D")

    # Central diamond
    s = r * 0.4
    self.set_fill_color(*C_GOLD)
    self.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], style="F")

    # Inner void
    s2 = s * 0.45
    self.set_fill_color(*C_BG)
    self.polygon([(cx, cy - s2), (cx + s2, cy), (cx, cy + s2), (cx - s2, cy)], style="F")

    # 8 ray dots around inner ring
    for i in range(8):
        a = 2 * math.pi * i / 8
        dx, dy = (r * 0.85) * math.cos(a), (r * 0.85) * math.sin(a)
        self.rect(cx + dx - 0.6, cy + dy - 0.6, 1.2, 1.2, "F")
```

## Gold Corner Ornaments

Add L-shaped gold corner marks to any frame:

```python
for (cx, cy), dx, dy in [((14, 14), 1, 1), ((196, 14), -1, 1),
                          ((14, 283), 1, -1), ((196, 283), -1, -1)]:
    self.set_fill_color(*C_GOLD)
    # Horizontal arm
    self.rect(cx + dx * 1, cy + dy * 1, 5 * dx if dx > 0 else -5, 0.6, "F")
    # Vertical arm
    self.rect(cx + dx * 1, cy + dy * 1, 0.6, 5 * dy if dy > 0 else -5, "F")
```

## Subtle Background Pattern

Light vertical lines as watermark on cover:

```python
def _bg_pattern(self):
    self.set_draw_color(*C_BG2)  # slightly lighter than page BG
    self.set_line_width(0.05)
    for x in range(20, 200, 12):
        self.line(x, 15, x, 282)
```

## Gold Diamond Row (Cover ornament)

Row of alternating diamonds across the page:

```python
for i in range(11):
    self._diamond(26 + i * 14.8, y_pos, 1)  # spread across 162mm
```

## Card Entry with Gold Side Bar

```python
def card(self, num, title, desc):
    self.ln(0.5)
    y0 = self.get_y()
    # Gold accent bar (1.2mm wide, 12mm tall)
    self.set_fill_color(*C_GOLD)
    self.rect(MARGIN, y0, 1.2, 12, "F")
    # Number + title
    self.set_xy(MARGIN + 4, y0)
    self.set_font("B", "B", 7.5)
    self.set_text_color(*C_GOLD)
    self.cell(6, 4.5, str(num))
    self.set_font("T", "", 9.5)
    self.set_text_color(*C_TEXT)
    self.cell(0, 4.5, title)
    # Description (indented, italic)
    self.set_x(MARGIN + 12)
    self.set_y(self.get_y() + 0.2)
    self.set_font("B", "I", 8)
    self.set_text_color(*C_TEXT_DIM)
    self.multi_cell(CW - 14, 4.2, desc.strip())
```

## Callout Box with Gold Border

Two-pass drawing: first write text to measure height, then draw box, then re-write:

```python
def callout(self, text):
    y0 = self.get_y()
    # First pass: just write to measure
    self.set_x(MARGIN + 3)
    self.set_font("B", "I", 8.5)
    self.set_text_color(*C_TEXT_DIM)
    self.multi_cell(CW - 6, 4.8, text.strip())
    y1 = self.get_y()
    box_h = y1 - y0 + 3
    # Draw filled box with gold border
    self.set_fill_color(*C_PANEL)
    self.set_draw_color(*C_GOLD)
    self.set_line_width(0.15)
    self.rect(MARGIN, y0, CW, box_h, "DF")
    # Re-write text on top
    self.set_xy(MARGIN + 3, y0 + 1.5)
    self.set_font("B", "I", 8.5)
    self.set_text_color(*C_TEXT_DIM)
    self.multi_cell(CW - 6, 4.8, text.strip())
    self.set_y(y1 + 3)
```

## Double Border Frame (Content Pages)

Apply in header() so it appears on every non-cover page:

```python
self.set_draw_color(*C_BORDER)
self.set_line_width(0.25)
self.rect(8, 4, 194, 291)        # outer
self.set_draw_color(*C_GOLD)
self.set_line_width(0.1)
self.rect(10.5, 6.5, 189, 286)   # inner
```

## Font Hierarchy

| Role | Font | Size |
|------|------|------|
| Cover title | Constantia Bold (fallback: Arial Bold) | 20pt |
| Section heading | Constantia Bold | 12pt |
| Subsection | Georgia Bold | 10.5pt |
| Body text | Georgia | 9pt |
| Italic / secondary | Georgia Italic | 9pt |
| Card title | Constantia Bold | 9.5pt |
| Card description | Georgia Italic | 8pt |
| Header/footer | Georgia Italic | 6pt |

## Pipe to lm() pattern — complete list

Every method in the PDF class that calls `multi_cell()` must call `self.lm()` first.
The complete list from the v3 template:

| Method | lm()? | multi_cell call |
|--------|-------|-----------------|
| `body()` | ✅ | `self.multi_cell(0, 5, text)` |
| `italic()` | ✅ | `self.multi_cell(0, 5, text)` |
| `bold_text()` | ✅ | `self.multi_cell(0, 5, text)` |
| `bullet()` | ❌ (uses explicit set_x) | `self.multi_cell(CW-indent-3, ...)` |
| `callout()` | ❌ (uses explicit set_x) | `self.multi_cell(CW-6, ...)` |
| `card()` | ❌ (uses explicit set_x) | `self.multi_cell(CW-14, ...)` |
| `journal()` | ❌ (uses explicit set_x) | `self.multi_cell(CW-15, ...)` |
| `section()` | ✅ | calls `cell(0, 6, ...)` + `_gold_rule()` |
| `subsection()` | ✅ | calls `cell(0, 5.5, ...)` |
| `cover_page()` | ✅ | multiple `cell(0, ..., align='C')` |

**Rule of thumb:** If using `multi_cell(w=0, ...)`, ALWAYS `self.lm()` first.
If using `multi_cell(w=explicit_width, ...)` (like `CW-14`), `set_x()` is sufficient.

---

## v4 Critical Fixes (2026-06-02 Session — The Father Wound Healing Oracle)

These fixes were discovered through iterative v1→v4 refinement.

### Fix 1: `cell()` needs `new_x/new_y` to break lines

**The bug:** `cell(0, 5, "Roacle", align="C")` followed by another `cell(...)` renders them on the **same line** because cell() does not auto-advance in fpdf2 v2.5+.

```python
# WRONG — "RoacleGentle Healing..." on same line
self.cell(0, 5, "Roacle", align="C")
self.cell(0, 4, "Gentle Healing Oracle Decks", align="C")

# CORRECT — each on its own line
self.cell(0, 5, "Roacle", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
self.cell(0, 4, "Gentle Healing Oracle Decks", align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
```

**Apply to:** ALL `cell()` calls that should advance to next line. Import: `from fpdf.enums import XPos, YPos`.

### Fix 2: Card number+title on same line, description below

```python
# Number + title on same line
self.set_xy(MARGIN + 4, y0)
self.cell(7, 4.5, f" {num} ", new_x=XPos.RIGHT, new_y=YPos.TOP)
self.cell(0, 4.5, title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
# Description on next line with indent
self.set_x(MARGIN + 12)
self.multi_cell(CW - 14, 4.2, desc.strip())
```

### Fix 3: Strip markdown `**` from source text

Always strip `**` before passing text to PDF methods:

```python
# In ritual():
s = p.strip()
s = s.replace("**", "").strip()

# In build_ritual():
elif s:
    pdf.body(s.replace("**", ""))
```

Also filter header leaks: `elif s == DECK_NAME: continue`.

### Fix 4: Cover text chain pattern

Every piece of cover text must explicitly chain:

```python
self.cell(0, 9, DECK_NAME, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
# ... then each subsequent cell() also uses new_x/new_y ...
```

### Fix 5: Verify with PyMuPDF

After generation, catch layout issues programmatically before manual review:

```python
import fitz, re
doc = fitz.open("output.pdf")
for page in doc:
    text = page.get_text()
    for m in ['**', '__']:
        if m in text: print(f"Has '{m}'")
    merged = re.findall(r'[a-z][A-Z][a-z]', text[:500])
    if merged: print(f"Merged: {merged}")
    for blk in page.get_text('dict')['blocks']:
        if blk['type'] != 0: continue
        x0,y0,x1,y1 = blk['bbox']
        pw,ph = page.rect.width, page.rect.height
        if x1 > pw-8 or y1 > ph-8 or x0 < 6 or y0 < 6:
            print(f"Block outside margins")
doc.close()
```

## Full working script

The complete v4 script from this session is at `scripts/` in the active Jerry folder. The template `templates/pdf_generator_template.py` holds the canonical version — copy and adapt for each deck.
