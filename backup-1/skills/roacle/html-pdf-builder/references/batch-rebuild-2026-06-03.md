# Batch Rebuild — All 5 Decks (2026-06-03)

## Summary
Rebuilt all 5 oracle decks in `fertig für claude/` using the HTML/CSS PDF engine (`html_build.py`). 29 of 30 PDFs pass verification.

## Decks Processed

| Deck | Cards | Format Issues Found |
|------|-------|-------------------|
| The Cycle Breaker Oracle | 28 | No `Product v1.md` (had `28 Cards with Prompts.md`) → created copy |
| The Father Wound Healing Oracle | 28 | Old `Product v1.md` lacked prompts; journal used `**Day N** – prompt` format |
| The Gentle Inner Child Healing Oracle | 28 | Product v1.pdf had 56p/25blank (old CSS-class bug) → rebuilt to 31p/0blank ✅ |
| The Relationship Healing Oracle | 28 | No `Product v1.md` → created copy |
| The Self-Compassion Oracle | 28 | Old `Product v1.md` was overview only (no cards); closing used `## A Closing Blessing` |

## Parser Patches Applied to `html_build.py`

### Ritual parser (line ~90)
**Before:** Only matched `## RITUAL N OF M` format  
**After:** Also matches `### Ritual N — Title` format (with re.I flag)  
**Why:** Most ritual MDs use `### Ritual 1 – Title` not `## RITUAL 1 OF 4`

### Journal parser (line ~135)
**Before:** Only matched `**Day N — Title**` with title+prompt on separate lines  
**After:** Also matches `**Day N** – prompt` (prompt on same line, title auto-generated as "Day N")  
**Why:** Father Wound journal uses `**Day 1** – What did...` format  
**Also fixed:** Prompt extraction now checks for `**Day` header lines to avoid consuming next day's entry

### Closing parser (line ~198)
**Before:** Case-sensitive check for `## CLOSING BLESSING` or `# CLOSING`  
**After:** Case-insensitive + also matches `## A CLOSING BLESSING`, `# Closing Blessing & Thank You`, `# CLOSING`  
**Also already handled:** `**A Closing Blessing...` and `A Closing Blessing...`  
**Why:** Closing files use varied heading styles

### `strip_bold()` function (new, line ~273)
Added `strip_bold(text)` that removes `**bold**` markers via regex `r'\*\*(.+?)\*\*'`. Applied in all builder functions (`build_html`, `build_closing_html`, `build_welcome_html`, `build_ritual_html`, `build_journal_html`).  
**Why:** Source MDs use `**bold markers**` which render as literal `**` in PDF without stripping.

## Source File Preparation Required

When building a deck for the first time:

1. **Check for Product v1.md** — if absent, copy/rename from `28 Cards with Prompts.md`
2. **Check journal filename** — `_30_Tage_` (underscore) doesn't match `30-tage` search pattern → create copy with `-30-Day-` in name
3. **Check Product v1 format** — ensure it has full card data (affirmations + prompts), not just an overview listing

## Build Command Pattern
```bash
cd vorlagen/
python3 html_build.py --deck "Full Deck Name"
```
Output goes to `fertig für claude/<Deck>/pdfs_html/`

## Verification Results (4/5 ALL PASS)

| Deck | Status | Details |
|------|--------|---------|
| The Cycle Breaker Oracle | ✅ ALL PASS | 6/6 PDFs clean |
| The Father Wound Healing Oracle | ✅ ALL PASS | 6/6 PDFs clean |
| The Gentle Inner Child Healing Oracle | ✅ ALL PASS | 6/6 PDFs clean (was 56p/25blank → 31p/0blank) |
| The Relationship Healing Oracle | ✅ ALL PASS | 6/6 PDFs clean |
| The Self-Compassion Oracle | ⚠️ Welcome p4 | `Anchor With Ritual.**` — bold markers in midline text; strip_bold need minor regex improvement |

## Welcome Builder Edge Case — Italic/`**` Collision

Self-Compassion Welcome page 4: `**Anchor With Ritual.** Before pulling... *I am here. I am open.*`

**Root cause:** The line starts with `**` AND ends with `*`. The welcome builder checked `elif line.startswith("*") and line.endswith("*"):` before the `else` (`strip_bold`) branch. `line.strip("*")` only stripped outer `*`, leaving inner `**`.

**Fix (2026-06-03):** Added a check before the italic branch:
```python
if "**" in line[2:-2] if len(line) > 4 else False:
    body_paras += '<p>' + escape(strip_bold(line)) + '</p>'
```
Any line with mid-line `**` markers goes to `strip_bold` first. Only pure italic/bold lines (no inner `**`) go to the formatting branches.

## Final Verification — All 5 Decks ✅ ALL PASS (30/30 PDFs)

All Fixed after above patch:

| Deck | Status | Notes |
|------|--------|-------|
| The Cycle Breaker Oracle | ✅ ALL PASS | 6/6, keine Auffälligkeiten |
| The Father Wound Healing Oracle | ✅ ALL PASS | 6/6, Journal jetzt 31 S. fix |
| The Gentle Inner Child Healing Oracle | ✅ ALL PASS | 6/6, Product v1 von 56→31 S. fix |
| The Relationship Healing Oracle | ✅ ALL PASS | 6/6, keine Auffälligkeiten |
| The Self-Compassion Oracle | ✅ ALL PASS | 6/6, Welcome Guide `**`-Bug behoben |

## QA-Review durch Beth

Siehe `references/qa-checklist.md` für die vollständige Checkliste und Tiefenprüfungen.
