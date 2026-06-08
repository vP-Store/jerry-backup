# Product Tuple Structure (18 elements)

Used in `build_roadmap.py` for the `PRODUCTS` list. Each tuple = one Oracle Deck.

```python
(pid,               # str: "PRD-006" (PRD-001-005 reserved by vpdedigital template)
 name,              # str: "The Abandonment Wound Healing Oracle"
 slug,              # str: "abandonment-wound-healing-oracle"
 theme,             # str: "Abandonment Wound" (short category name)
 healing_focus,     # str: "Attachment Repair + Secure Self-Discovery + ..."
 cards,             # int: 28 (v1) or 33 (v3 Existing)
 status,            # str: "Ready" | "v3 Existing" | "Planned"
 priority,          # int: 1 (high) | 2 (medium) | 3 (low)
 quarter,           # str: "Q3 2026"
 mini_price,        # float: 8.99
 core_price,        # float: 12.99
 premium_price,     # float: 18.99
 journal_pages,     # int: 36 (standard), 42 (premium flagship)
 ritual_count,      # int: 4 (standard), 5 (some premium)
 has_comp_cards,    # bool: True (all decks have companion cards)
 color_palette,     # str: "Soft Rose / Warm Beige / Lavender"
 accent_color,      # str: hex "#C47B8C"
 notes              # str: Status notes, next steps, special features
)
```

## Default values
| Field | Default |
|-------|---------|
| cards | 28 |
| journal_pages | 36 |
| ritual_count | 4 |
| has_comp_cards | True |
| mini_price | 8.99 |
| core_price | 12.99 |
| premium_price | 18.99 |

## Status → Color mapping
| Status | Fill | Meaning |
|--------|------|---------|
| "Ready" | Green (#C6EFCE) | PDFs exist in fertig für claude |
| "v3 Existing" | Blue (#BDD7EE) | Old 33-card version, needs rebuild |
| "Planned" | Orange (#FCE4D6) | Not started yet |

## ID Range conventions
- PRD-001 to PRD-005 — from vpdedigital template (Codependency, Inner Child, Boundary, etc.)
- PRD-006 to PRD-034 — Our Ready/v3 decks (fertig für claude)
- PRD-035 to PRD-047 — v3 Existing (needs v1 rebuild)
- PRD-048 to PRD-050 — Planned
