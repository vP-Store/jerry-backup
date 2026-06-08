"""v1_parser.py — Parse v1 Product.md (28 cards, **bold** or ### H3 card headers, numbered prompts).
Used by batch_v5_builder.py as fallback when v3 parser finds no themes.
Canonical version: /c/Users/kevin/Desktop/Rick Sanchez/roadmap/v1_parser.py

v1 format:
  ## THEME NAME or ### THEME NAME
  **Card N — Title** (bold) or ### Card N — Title (H3)
  *"Quote"*
  **Affirmation:** (optional, skipped)
  Body text.
  **Prompts**
  1. Q1
  2. Q2
  ---

KNOWN BUGS (fixed):
- 2026-06-05: `### Card N — Title` was matching as THEME header first (^#{2,3}\s+(.+))
  because H3 matched before the card regex could see it. Fix: added `re.match(r'Card\s+\d+', theme_text, re.I)`
  skip condition AND moved `continue` inside the `else` branch (not outside the if/elif/else).
  Without the `continue` move, skipped card headers still `continue`d to next line.
"""
import re


def parse_product_v1_md(text):
    lines = text.split('\n')
    deck_name = ""
    for line in lines:
        if line.startswith('# ') and not line.startswith('## '):
            deck_name = re.sub(r'\s*[—–-]\s*Product\s+v\d.*$', '', line.replace('# ', '').strip()).strip()
            break

    raw_cards = []
    current_theme = None

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        # Theme header: ## or ### (but NOT ### Card N — that's a card header!)
        m = re.match(r'^#{2,3}\s+(.+)', stripped)
        if m:
            theme_text = m.group(1).strip()
            # Skip card headers and non-theme blocks
            if re.match(r'Card\s+\d+', theme_text, re.I) or len(theme_text) < 5:
                pass  # Falls through — not a real theme
            elif theme_text.upper() in ("TITLE VARIATIONS", "DESCRIPTION", "WHAT THE CUSTOM",
                                         "WHAT'S INCLUDED", "WELCOME", "HOW TO USE", "THE CARDS"):
                pass
            else:
                current_theme = theme_text
                continue  # Only continue for REAL themes — otherwise fall through to card check!
            # (intentional fall-through to card header check below for ### Card N — Title)

        # Card header: **Card N — Title** (v1 bold) or ### Card N — Title (H3 v3-like)
        # Must check both formats because some "v1" files use H3 for cards
        m = re.match(r'^\*\*Card\s+(\d+)\s*[—–-]\s*(.+?)(?:\*\*)?$', stripped)
        if not m:
            m = re.match(r'^###\s+Card\s+(\d+)\s*[—–-]\s*(.+)$', stripped)
        if m:
            raw_cards.append({
                "id": int(m.group(1)),
                "title": m.group(2).strip().rstrip('*').strip(),
                "theme": current_theme or "Unknown",
                "quote": "",
                "questions": []
            })
            continue

        if not raw_cards:
            continue

        current_card = raw_cards[-1]

        # Quote: *"text"*
        m = re.match(r'^\*"(.+)"\*$', stripped)
        if m:
            current_card["quote"] = m.group(1).strip()
            continue

        # Prompt header (skip line)
        if re.match(r'^\*\*(Prompts|REFLECT|Gentle Prompts|Prompts:|Reflect|Journal Prompts)\*\*', stripped, re.I):
            continue

        # Numbered prompts: 1. text (max 4)
        if current_card["questions"] or re.match(r'^\d+[.)]\s', stripped):
            m = re.match(r'^\d+[.)]\s+(.+)$', stripped)
            if m and len(current_card["questions"]) < 4:
                current_card["questions"].append(m.group(1).strip())
                continue

        # Bold numbered prompts: **1. text**
        m = re.match(r'^\*\*\d+[.)]\s+(.+?)\*\*$', stripped)
        if m and len(current_card["questions"]) < 4:
            current_card["questions"].append(m.group(1).strip())
            continue

    # Build theme list from card-to-theme mapping
    seen_themes = []
    card_theme_counts = {}
    for c in raw_cards:
        t = c["theme"]
        if t not in seen_themes:
            seen_themes.append(t)
            card_theme_counts[t] = 0
        card_theme_counts[t] += 1

    themes = []
    card_idx = 0
    for t_name in seen_themes:
        count = card_theme_counts.get(t_name, 0)
        theme_cards = []
        for _ in range(count):
            if card_idx < len(raw_cards):
                raw_cards[card_idx]["section"] = t_name
                theme_cards.append(raw_cards[card_idx])
                card_idx += 1
        if count > 0:
            themes.append({
                "name": t_name,
                "slug": re.sub(r'[^a-z0-9]+', '-', t_name.lower()).strip('-')[:25],
                "count": count,
                "section_description": "",
                "cards": theme_cards
            })

    # Limit to 5 themes (v5 generator requirement)
    if len(themes) > 5:
        while len(themes) > 5:
            merged_name = themes[-2]["name"] + " & " + themes[-1]["name"]
            merged_cards = themes[-2]["cards"] + themes[-1]["cards"]
            themes = themes[:-2] + [{
                "name": merged_name,
                "slug": re.sub(r'[^a-z0-9]+', '-', merged_name.lower()).strip('-')[:25],
                "count": len(merged_cards),
                "section_description": "",
                "cards": merged_cards
            }]

    total_cards = sum(t["count"] for t in themes)
    tagline_parts = [t["name"].upper()[:20] for t in themes]
    tagline = " · ".join(tagline_parts) if tagline_parts else "HEALING · GROWTH · TRANSFORMATION"
    color_palette = ["#9B5555", "#7060A0", "#9A8050", "#5878A0", "#488070"]
    short_name = deck_name.replace("The ", "").replace(" Oracle", "").replace(" Deck", "").strip()

    return {
        "deck": {
            "name": deck_name,
            "short_name": short_name,
            "subtitle": f"{total_cards} Cards of Sacred Wisdom",
            "tagline": tagline,
            "brand": "vpdedigital",
            "theme_counts": [t["count"] for t in themes],
            "total_cards": total_cards,
            "theme_dot_colors": color_palette[:len(themes)],
            "theme_slugs": [t["slug"] for t in themes]
        },
        "themes": themes
    }, total_cards
