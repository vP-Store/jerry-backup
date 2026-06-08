# Seed Everything — Full Knowledge Schema

## What gets seeded

When `seed_everything.py` runs, these node types enter the graph:

### 1. Templates (22 nodes)

From `templetes/` — analyzed via PIL for dimensions, dominant colors, brightness.
Each template gets connected to `Color` (family) + `Mood` (shade) nodes.

### 2. Skills (14 nodes)

All Roacle/Oracle/Affirmation builder skills from Hermes skill library.
Connected to `Theme` by category (e.g. "roacle", "brain").

### 3. Decks (4 nodes)

Existing Etsy products with metadata (card count, language, status, theme).
Connected to `Theme` by topic + `Mood` by language.

### 4. Generators/Tools (8 nodes)

Python scripts (builders, seeders, servers). Connected to their parent Deck or Skill.

### 5. Knowledge Concepts (7 nodes)

Policies, goals, and rules learned from sessions:
- English-only generators
- FLUX template rule (no body text)
- pdf.image() rule (no w+h)
- Grid 3x3 rule
- Backup requirement
- Etsy goal (22 decks → Jetson)
- Brain purpose

## Idempotency

The script loads the existing `brain.graphml` first (if it exists), adds new nodes,
and re-saves. Nodes that already exist are skipped. Safe to re-run anytime.

## Build pipeline

```
seed_everything.py → export.json + brain.graphml
         ↓
   build.py (reads export.json, embeds in HTML)
         ↓
   brain.html (standalone, open in browser)
```
