# Workspace Restructuring (2026-06-03)

## Before

Rick Sanchez/ was a flat mess:
- Jerry/ had 60+ loose files with 5 decks mixed together (source MDs, PDFs, old generator scripts, test images)
- Agent folders (Beth/, Summer/, Morty/, Rick/) scattered at root with duplicate content
- No clear convention for where new decks go

## After

```
Rick Sanchez/
├── projekte/<deck>/          ← ALL active decks, each isolated
│   ├── source/               ← MD files + Etsy listing
│   ├── pdfs/                 ← 6 generated PDFs
│   ├── images/               ← Card images (optional)
│   └── qa/                   ← QA reports & scripts
├── vorlagen/                 ← Build tools (copies, not active workspace)
├── qa/                       ← QA checklist & tools
├── inventory/                ← Config + XLSX
├── etsy/                     ← Etsy templates
├── agenten/                  ← Agent role definitions (merged from root folders)
├── fertig/                   ← (unchanged) Read-only archive
├── second_brain/             ← (unchanged) Knowledge base
└── _legacy/                  ← Old generators + test images (kept, not deleted)
```

## Existing 5 Decks Moved

| Short Name | Full Name | Files |
|---|---|---|
| `cycle-breaker` | The Cycle Breaker Oracle | 12 (6 source + 6 pdfs) |
| `father-wound` | The Father Wound Healing Oracle | 13 (7 source + 6 pdfs) |
| `inner-child` | The Gentle Inner Child Healing Oracle | 11 (5 source + 6 pdfs) — Cards source MD missing historically |
| `relationship-healing` | The Relationship Healing Oracle | 12 (6 source + 6 pdfs) |
| `self-compassion` | The Self-Compassion Oracle | 14 (7 source + 6 pdfs + 1 qa) |

## What Was Removed/Cleaned

- **Duplicate generate_*.py scripts**: 6 files from Jerry/ + 6 from Summer/ → moved to `_legacy/old-generators/`
- **Test images** (4 JPG test cards): moved to `_legacy/test-images/`
- **Agent folders**: Beth/, Summer/, Morty/, Rick/ merged into `agenten/{beth,summer,morty,rick}/` and deleted
- **Summer duplicates**: roacle_build.py, roacle_new.py, jerry_tools.py removed from Summer/
- **Jerry/**: cleaned to just build scripts (roacle_build.py, jerry_tools.py, roacle_new.py) + images/ + __pycache__

## Rule for Future Decks

When a new deck is created:
1. Source MDs → `projekte/<deck>/source/`
2. Generated PDFs → `projekte/<deck>/pdfs/`
3. Card images → `projekte/<deck>/images/`
4. QA reports → `projekte/<deck>/qa/`
5. Copy to `fertig/` as before (for Etsy upload)
6. Build scripts stay in `Jerry/` and `vorlagen/` (not duplicated per deck)
