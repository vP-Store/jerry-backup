# Welcome Guide MD Parsing Pattern

## Source Format

Welcome Guide MDs in `fertig für claude/Produkte v3/<Deck> — Product v3/` haben diese konsistente Struktur:

```markdown
# Deck Name — Welcome Guide

## SECTION HEADER (z.B. "A Gentle Companion for Your Healing Journey")

---

## WELCOME LETTER

Dear Seeking Heart,

Welcome. We are so glad you are here.

[Paragraph 2...]
[Paragraph 3...]

---

## BEGINNING YOUR PRACTICE

Using this oracle deck is simple...

**1. Create a safe space.**
Find a quiet corner where you won't be disturbed.

**2. Set an intention.**
Speak it aloud or write it down.

---

## SPREADS & RITUALS

---

## A NOTE ON PACING

---

## FINAL WORDS

*With love and reverence for your healing path,*
*— The Roacle Oracle Team*
```

## Extraction Pattern

### 1. WELCOME LETTER Paragraphs

```python
m = re.search(r'##\s*WELCOME LETTER\s*\n(.*?)(?:\n---|\n##)', text, re.DOTALL)
if m:
    paras = [l.strip() for l in m.group(1).strip().split('\n')
             if l.strip() and not l.startswith('*') and not l.startswith('#')]
    if paras:
        result["letter_paragraphs"] = paras
        # First paragraph "Dear X," → greeting
        if paras[0].startswith("Dear") and ',' in paras[0][:60]:
            result["greeting"] = paras[0].split(',')[0] + ','
```

### 2. BEGINNING YOUR PRACTICE Steps (bold multi-line format)

This is the most variable section. Two formats exist:

**Format A — Bold title on its own line (80% of decks):**
```
**1. Create a safe space.**
Find a quiet corner...
```

**Format B — Inline title:description (rare):**
```
**1. Create a safe space:** Find a quiet corner...
```

**Parser (handles both):**
```python
m = re.search(r'##\s*BEGINNING YOUR PRACTICE\s*\n(.*?)(?:\n---|\n##)', text, re.DOTALL)
if m:
    steps = []
    lines = m.group(1).strip().split('\n')
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line or line.startswith('#'):
            i += 1; continue
        # Format A: **N. Title** (bold on its own line)
        m2 = re.match(r'\*{2}(\d+)[\.\)]\s*(.+?)\*{2}\s*$', line)
        if m2:
            title = m2.group(2).strip()
            desc = ""; j = i + 1
            while j < len(lines):
                nl = lines[j].strip()
                j += 1
                if nl and not nl.startswith('*') and not nl.startswith('#'):
                    desc = nl; break
            if desc: steps.append({"title": title, "desc": desc})
            i = j; continue
        # Format B: **N. Title:** description (same line)
        m2 = re.match(r'\*{0,2}\d+[\.\)]\s*(.+?):\s*(.+?)\*{0,2}$', line)
        if m2:
            steps.append({"title": m2.group(1).strip(), "desc": m2.group(2).strip()})
        i += 1
    if len(steps) >= 3:
        result["steps"] = steps
```

### 3. Final Words / Closing Quote

```python
m = re.search(r'##\s*(?:FINAL WORDS|CLOSING|A NOTE ON)\s*\n(.*?)(?:\n---|\n##|$)', text, re.DOTALL)
if m:
    for line in m.group(1).strip().split('\n'):
        line = line.strip()
        if line.startswith('*') and line.endswith('*'):
            result["closing_quote"] = line.strip('*'); break
    if not result["closing_quote"]:
        lines = [l.strip() for l in m.group(1).strip().split('\n')
                 if l.strip() and not l.startswith('#') and l.strip() not in ['---', '']]
        if lines: result["closing_quote"] = lines[-1]
```

## Known Edge Cases

| Case | Signal | Fix |
|------|--------|-----|
| MD ohne WELCOME LETTER | `has_letter=0` aus grep | Fallback auf generische Defaults |
| Nur 21 Zeilen (Relationship) | Nur 1-2 Absätze | Absätze direkt verwenden, keine Section-Erwartung |
| Schritt-Beschreibung fehlt | Bold-Title gefunden, aber desc="" | Schritt überspringen (mind. 3 benötigt) |
| Zwei Section-Header auf gleicher Ebene | "SPREADS & RITUALS" nach Steps | Break auf `\n---` UND `\n##` |
| Anderes Trennzeichen | `--` statt `—` | Regex mit `[—–-]` |
| Italic-Signaturzeile | `*With love and reverence*` | `l.strip('*')` für closing_quote |

## Fallback Defaults (wenn keine MD oder Parsing fehlschlägt)

```python
{
    "greeting": "Dear Seeking Heart,",
    "letter_paragraphs": [],
    "steps_title": "Beginning Your Practice",
    "steps": [
        {"title": "Create a safe space", "desc": "Find a quiet corner where you won't be disturbed."},
        {"title": "Set an intention", "desc": "Speak it aloud or write it down."},
        {"title": "Draw your card", "desc": "Let the words land. Notice what arises."},
        {"title": "Reflect gently", "desc": "Explore the questions. Trust what calls to you."},
        {"title": "Close with gratitude", "desc": "Thank yourself for showing up."}
    ],
    "closing_quote": "Your healing is possible."
}
```
