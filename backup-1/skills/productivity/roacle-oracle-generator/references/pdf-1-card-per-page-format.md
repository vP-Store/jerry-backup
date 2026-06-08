# 1-Card-Per-Page Format — Roacle Cards with Prompts

## When to Use

The **1-card-per-page** format is used when the user explicitly requests that every oracle card occupies its own full A4 page, instead of being compressed 9-10 cards per page in the regular "Product v1.pdf" format.

Typical trigger: "jede Karte auf einer eigenen Seite" or "1 card per page with prompts."

## Structure

- **1 Cover page** (standard Roacle cover)
- **28 Card pages** (one card per page = 28 pages)
- **Total: 29 pages**

## Card Page Layout

```
┌─────────────────────────────────────┐
│         Gold corner ornaments       │
│                                     │
│            Card N                   │   (small gold text, centered)
│        ──── ✦ ────                   │   (gold rule with diamond)
│                                     │
│         **[Card Title]**            │   (Constantia 14pt, centered)
│                                     │
│        ──── ✦ ────                   │   (gold rule with diamond)
│                                     │
│    ┌─ Gold Border ───────────────┐  │   (gold frame, NO fill)
│    │ Affirmation text (italics)   │  │   (Georgia italic 10pt)
│    └──────────────────────────────┘  │
│                                     │
│        ──── ✦ ────                   │   (gold rule with diamond)
│                                     │
│   [1] Prompt 1 ...................  │   (gold number badge + text)
│   [2] Prompt 2 ...................  │   (separated by thin lines)
│   [3] Prompt 3 ...................  │
│   [4] Prompt 4 ...................  │
│                                     │
│   Roacle — Gentle Healing Decks     │   (footer)
└─────────────────────────────────────┘
```

## Markdown Format for Source File

Cards are written in a dedicated markdown file with the naming pattern:

```
The [Deck Name] — 28 Cards with Prompts.md
```

Format:

```
**Card 1 – Gentle Acceptance**
Affirmation text paragraph...

**Prompts**
1. First prompt question...
2. Second prompt question...
3. Third prompt question...
4. Fourth prompt question...

---
**Card 2 – Next Title**
...
```

### Parsing Rules

The `parse_cards()` function in `templates/pdf_cards_1perpage_template.py` extracts:

- **Card number** — from regex `**Card (\d+) [-–—] **`
- **Card title** — after the dash
- **Affirmation** — all text between card header and `**Prompts**` marker
- **4 Prompts** — numbered lines (1. 2. 3. 4.) after `**Prompts**`

## PDF Generation Patterns (Unique to This Format)

### Gold Border Around Affirmation (v5 Pattern)

Unlike the filled panel used in earlier formats, the 1-card-per-page format uses a **border-only box** around the affirmation text. Implementation:

```python
y0 = self.get_y()
self.set_x(MARGIN + 4)
self.multi_cell(CW - 8, 5.5, affirmation_text)
y1 = self.get_y()
box_h = y1 - y0 + 3
self.set_draw_color(*C_GOLD_DM)
self.set_line_width(0.12)
self.rect(MARGIN, y0, CW, box_h, "D")   # "D" = draw only, no fill
self.set_y(y1 + 3)
```

Key: draw the border AFTER `multi_cell` so the box auto-sizes to the content height.

### Prompt Number Badges

Each prompt starts with a gold number badge (square, 6mm wide):

```python
self.set_fill_color(*C_GOLD)
self.set_text_color(*C_BG)
self.set_font("B", "B", 8)
badge_w = 6
self.set_xy(MARGIN + 8 - badge_w / 2, y)
self.cell(badge_w, 5, str(p_num), align="C")
self.set_xy(MARGIN + 14, y)
self.multi_cell(CW - 16, 5.5, prompt_text)
```

### No Auto Page Break

`set_auto_page_break(auto=False)` — each page is exactly one card, fully controlled manually.

## Verification

After generating, run `verify_pdf()` from the template to check:

1. Markdown leftovers (`**`, `__` in extracted text)
2. Merged words (regex `[a-z][A-Z][a-z]`)
3. Text blocks near page edges

## Template File

See `templates/pdf_cards_1perpage_template.py` — copy and adapt for each deck:
- Change `DECK_NAME`
- Change `OUTPUT_DIR`
- Update `build_cards_pdf()` with actual source file path
- Generate and verify
