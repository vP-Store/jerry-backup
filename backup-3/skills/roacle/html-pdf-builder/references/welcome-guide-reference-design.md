# Welcome Guide Reference Design (2026-06-05)

## Source
`~/Desktop/Rick Sanchez/anger-resentment-html/01_WelcomeGuide.html`

This is the **master reference** that ALL Welcome Guide PDFs must match visually.
Built from `generate_deck_v5.py` lines ~128-155.

## Design Spec (3 Pages, A4)

### Page 1 — Cover
```
A   H e a l i n g   O r a c l e   D e c k     ← 10px, #9A8C84, Arial, 0.28em spacing, uppercase
─────────────────────────────────────────────     ← 1px #D8CECC rule

[Deck Name Line 1]                               ← 46px bold #2E1E18, line-height 1.1
[Deck Name Line 2 / "Oracle"]                    ← 56px bold italic #2E1E18, line-height 1.05
[Subtitle]                                       ← 16px italic #2E1E18
─────────────────────────────────────────────     ← 1px #D8CECC rule
W  E  L  C  O  M  E     G  U  I  D  E           ← 11px, #9A8C84, Arial, 0.30em spacing

[flex spacer]

vpdedigital · Instant Digital Download           ← 11.5px #6B5C54
```

**Decorative blobs (background):**
- Top-right: 420×420px circle #C8B49A, top:-60px right:-100px, opacity 0.75
- Bottom-right: 340×340px circle #C8B49A, bottom:-80px right:-20px, opacity 0.65

### Page 2 — Welcome Letter + Beginning Your Practice
```
W  E  L  C  O  M  E     L  E  T  T  E  R       ← 10px, #9A8C84, Arial, 0.26em spacing
─────────────────────────────────────────────     ← 1px #D8CECC rule

[Letter paragraphs in 14px italic #2E1E18, line-height 1.85]
  Dear [Deck-Specific Greeting],
  [4-5 paragraphs of deck-specific welcome text]
─────────────────────────────────────────────     ← 1px #D8CECC rule

B  E  G  I  N  N  I  N  G     Y  O  U  R     P  R  A  C  T  I  C  E   ← 9.5px, #9A8C84, Arial
[Steps Title]                                    ← 18px bold italic #2E1E18

[1] [Circle badge] │ [Step Title]                ← grid 32px 1fr, 13.5px bold #2E1E18
   26px circle     │ [Step Description]          ← 12.5px #5A4840
   #C8B49A bg      │ border-bottom: 1px #EAE4DC
─────────────────────────────────────────────     ← 1px #D8CECC rule
[Closing Quote]                                  ← 13px italic #6B5C54, centered

[Deck Name Footer]                               ← 11px italic #9A8C84
```

**Decorative blobs:**
- Top-right: 320×320px #C8B49A, top:-40px right:-80px, opacity 0.60
- Bottom-left: 260×260px #C8B49A, bottom:-60px left:-60px, opacity 0.55

### Page 3 — Decorative Divider
```
[Only decorative blobs + footer]
```

**Decorative blobs:**
- Top-left: 480×480px #B8C0CC, top:-80px left:-80px, opacity 0.70
- Bottom-right: 280×280px #B8C0CC, bottom:-60px right:-40px, opacity 0.65
- Footer: 13px italic #6B5C54 (deck name)

## Deck Name Title Split Logic
```python
dname = esc(d.get("name",""))
if "Oracle" in dname:
    idx = dname.index("Oracle")
    title_line1 = dname[:idx].strip()
    title_line2 = "Oracle"
else:
    words = dname.split()
    mid = len(words)//2
    title_line1 = " ".join(words[:mid])
    title_line2 = " ".join(words[mid:])
```

## Data Sources
- **Cover**: deck['deck']['name'], deck['deck']['subtitle'], deck['deck']['brand']
- **Letter**: supplemental['welcome_guide']['letter_paragraphs'] (array of strings)
- **Greeting**: supplemental['welcome_guide']['greeting'] (first paragraph's "Dear X,")
- **Steps**: supplemental['welcome_guide']['steps'] (array of {title, desc})
- **Steps Title**: supplemental['welcome_guide']['steps_title']
- **Closing Quote**: supplemental['welcome_guide']['closing_quote']

## batch_v5_builder.py Parser (for Welcome MD extraction)
```python
# Extracts from Welcome Guide.md:
## WELCOME LETTER  → letter_paragraphs[], greeting
## BEGINNING YOUR PRACTICE → steps[] (bold multi-line format supported)
## FINAL WORDS → closing_quote
```

## CRITICAL SAFETY: NEVER delete existing PDFs in ffc/
- `generate_deck_v5.py` line 123: `OUT.glob("*.pdf").unlink()` deletes ALL PDFs
- Always build in TEMP dir → copy only result to ffc/
- Backup PDFs in `fertig für claude/<Deck>/PDFs/` or `fertig für claude/<Deck>/`
