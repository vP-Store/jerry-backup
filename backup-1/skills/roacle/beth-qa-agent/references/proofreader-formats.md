# Proofreader — Accepted Format Reference (v3, 2026-06-04)

## Card Headers

| Format | Example | Since |
|--------|---------|-------|
| `**Card N — Title**` | `**Card 1 — The Armor of Perfect**` | v1 |
| `### Card N — Title` | `### Card 1 — The Shattered Vase` | v3 (2026-06-04) |

Both use em-dash `—` or en-dash `–`. Regex: `r'^(?:\*\*|###)\s*Card\s+(\d+)\s*[—–-]\s+'`

## Prompts / REFLECT Section

| Format | Example | Since |
|--------|---------|-------|
| `**Prompts**` | `**Prompts**` | v1 |
| `**REFLECT**` | `**REFLECT**` | v2 |
| `**Prompts:**` | `**Prompts:**` | v3 (2026-06-04) |

Regex: `r'^\*\*(?:REFLECT|Prompts(?::)?)\*\*'`

## Prompt Lines

| Format | Example | Since |
|--------|---------|-------|
| `1. text` | `1. What does...` | v1 |
| `- text` | `- What does...` | v1 |
| `x text` | `x What does...` | v2 (v3 card style) |

## Affirmations

| Format | Example | Since |
|--------|---------|-------|
| `*"text"*` | `*"I am safe."*` | v1 |
| `*"text"**` | `*"I am safe."**` | v1 (flagged as warning, auto-fixable) |
| `**Affirmation:** text` | `**Affirmation:** I am safe.` | v3 (2026-06-04) |

## Ritual Headers

| Format | Example | Since |
|--------|---------|-------|
| `### Ritual N — Title` | `### Ritual 1 — Rooting` | v1 |
| `## RITUAL N OF M` | `## RITUAL 1 OF 4` | v1 |

Both accept `#{2,3}` with `re.I`. Regex: `r'^#{2,3}\s+Ritual\s+(\d+)\s*[—–-]\s*(.+)'`

## Closing Blessing

| Format | Example | Since |
|--------|---------|-------|
| `## A Closing Blessing` | `## A Closing Blessing` | v1 |
| `## CLOSING BLESSING` | `## CLOSING BLESSING & THANK YOU` | v2 |
| `# CLOSING` | `# CLOSING BLESSING` | v2 |
| `# CLOSING BLESSING & THANK YOU` | `# Closing Blessing & Thank You` | v2 |
| `**A Closing Blessing` | `**A Closing Blessing**` | v2 |

## Known False Positives

- **"Roacle"** — brand name, flagged as misspelling by LanguageTool. Ignore.
- **Product description files** (e.g. `self-compassion/source/Product v1.md`) that contain deck overview text but no card data. The proofreader reports "Keine Karten" — this is correct behaviour when card content lives in a separate `28 Cards with Prompts.md` file.
- **Files with `**Affirmation:**` format** — proofreader now accepts this, but the HTML engine renders it as body text (not italic quote). The visual styling differs from `*"..."*` but is not an error.

## html_build.py Parser Sync

The HTML engine (`vorlagen/html_build.py`) accepts ALL formats listed above. Both the proofreader and the HTML builder must be kept in sync when new formats are added. Current sync status: ✅ (2026-06-04).

## Editors

- proofreader.py: `scripts/proofreader.py` (298 lines)
- html_build.py parser: `vorlagen/html_build.py` (895 lines)
- auto-fix-decks.py: `scripts/auto-fix-decks.py`
