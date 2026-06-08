# Dream Function Quickstart (v2)

## Scripts

| Script | Path | Purpose |
|--------|------|---------|
| traum.py | `%LOCALAPPDATA%\\hermes\\scripts\\traum.py` | Full dream diary + snapshot diff |
| memory-compressor.py | `%LOCALAPPDATA%\\hermes\\scripts\\memory-compressor.py` | Auto-compress MEMORY.md when >70% |

## Key Paths (Scott's Environment)

| Item | Path |
|------|------|
| Memory | `%LOCALAPPDATA%\\hermes\\memories\\MEMORY.md` |
| User Profile | `%LOCALAPPDATA%\\hermes\\memories\\USER.md` |
| Skills Root | `%LOCALAPPDATA%\\hermes\\skills\\` |
| Inventory | `C:\\Users\\kevin\\Desktop\\Rick Sanchez\\anger-resentment-system\\data\\existing-decks.json` |
| Second Brain | `C:\\Users\\kevin\\Desktop\\Rick Sanchez\\second_brain\\roacle\\deck-ideen-bibliothek.md` |
| Dream Diary | `%LOCALAPPDATA%\\hermes\\traum-tagebuch.md` |
| Snapshot | `%LOCALAPPDATA%\\hermes\\traum-snapshot.json` |
| Build Dir 1 | `C:\\Users\\kevin\\Desktop\\Rick Sanchez\\anger-resentment-system\\output` |
| Build Dir 2 | `C:\\Users\\kevin\\Desktop\\roacle alles - Kopie - Kopie` |

## Active Cron Jobs

| Job | ID | Schedule | Script | Deliver |
|-----|----|----------|--------|---------|
| Jerry's nightly dream | `25eab2ffd5e7` | `0 7 * * *` | traum.py | origin (to chat) |
| Memory-Compressor | `93f86495ac28` | `every 3h` | memory-compressor.py | local (silent) |

## Inventory Status Mapping

| Status in JSON | Meaning |
|----------------|---------|
| `"New"` | Built (new deck, v1) |
| `"Existing"` | Built (v3 upgrade) |
| `"Planned"` | Not yet built |

## Upgrade Trigger

When >2 weeks of diary data collected → offer phase 2 with Ollama.
