---
name: agent-self-reflection
description: >-
  Build and maintain a local 0-token self-reflection pipeline ('dream function')
  that scans Memory, Skills, Second Brain, and Inventory to detect patterns,
  identify stale artifacts, and produce a Dream Diary — enabling the agent to
  evolve itself without LLM calls.
tags:
  - meta-cognition
  - self-reflection
  - dream-function
  - agent-evolution
  - local-only
  - token-free
---

# Agent Self-Reflection Pipeline (Dream Function)

## What

A scheduled local Python process that reads the agent's own state (memory, skills, project data) and produces a **Dream Diary** — a structured Markdown report that surfaces patterns, anomalies, and growth signals. Zero LLM tokens. Designed for later upgrade to a hybrid approach (local Ollama for deeper synthesis).

**Companion:** `memory-compressor.py` — keeps MEMORY.md under 70% capacity by compressing rule-typed blocks, deduplicating, and truncating. Also runs as no_agent cron job.

## Trigger Conditions

Use this skill when the user asks about:
- "Traum-Funktion", "Dream Function", or "self-reflection"
- Agent evolution, growth, or "sich weiterentwickeln"
- Automatic monitoring of memory/skills/project health
- Setting up cron-based introspection
- Memory management / compression / auto-cleanup

## Infrastructure (Active Cron Jobs)

| Job | Schedule | Script | no_agent | Delivery | Purpose |
|-----|----------|--------|----------|----------|---------|
| Jerry's nightly dream | `0 7 * * *` (daily 7:00) | `traum.py` | ✅ | `origin` (to user chat) | Full dream diary report |
| Memory-Compressor | `every 3h` | `memory-compressor.py` | ✅ | `local` (silent) | Keep memory <70%, 0 spam |

Both jobs require the scripts to exist under `%LOCALAPPDATA%\\hermes\\scripts\\`.

## Script 1: `traum.py` (Dream Diary)

Location: `%LOCALAPPDATA%\\hermes\\scripts\\traum.py`

### What it scans (v2 — expanded)

| Source | Path | Purpose | What it extracts |
|--------|------|---------|------------------|
| Memory | `%LOCALAPPDATA%\\hermes\\memories\\MEMORY.md` | Agent's durable notes | Word/line count, mtime, topic categories, raw entries |
| User Profile | `%LOCALAPPDATA%\\hermes\\memories\\USER.md` | User's preferences | Word/line count |
| Skills | `%LOCALAPPDATA%\\hermes\\skills\\*\\*\\SKILL.md` | All skills, 2-level deep | Name, category, age, size, YAML tags, description, lines, today-changed |
| Second Brain | User's project idea library | Deck concepts | Per-deck: name, theme, target, colors, card count, status, priority |
| Inventory | `existing-decks.json` | Build progress | Status distribution, themes, versions, avg cards/range, priorities, built vs planned lists |
| Build Directories | Configured project output dirs | Artifact count | PDF count, file count, total size, files created today |
| Hermes Config | `%LOCALAPPDATA%\\hermes\\config.yaml` | Config age, profiles | Age in days, profile count, cron job count |
| Hermes Logs | `%LOCALAPPDATA%\\hermes\\logs\\*.log` | Error/warning health | Error count, warning count, last 5 error snippets |
| Session DB | `%LOCALAPPDATA%\\hermes\\state.db` | DB size (supplementary) | File size |

### Snapshot & Diff System (`traum-snapshot.json`)

The first run writes a snapshot at `%LOCALAPPDATA%\\hermes\\traum-snapshot.json`. Every subsequent run:
1. Loads the old snapshot
2. Compares: decks_built, decks_planned, memory_words, skills_gesamt, pdfs_gesamt, config_age_days
3. Produces human-readable diffs: "+3 neue PDFs", "+1 Deck gebaut"
4. Saves new snapshot

### Pattern Detection (Rule-Based, 0 Tokens) — v2 Expanded

1. **Stale Skills** — Skills unchanged for >30d (🟡) or >60d (🔴)
2. **Memory Capacity** — Warning when memory >400 words
3. **Build Ratio** — Built/Total %, with remaining-plan count
4. **Today-Changed Skills** — Lists recently active skills
5. **Second Brain Top Themes** — Most common deck themes in idea library
6. **Build Activity** — New files today per build directory, total PDF count
7. **Log Health** — Error count, last error snippets
8. **Skill Tag Landscape** — Most frequent YAML tags across all skills
9. **Snapshot Diffs** — Changes since last dream (always first in list)
10. **Config Health** — Profile count, cron job count, config age

### Output: Dream Diary

Written to `%LOCALAPPDATA%\\hermes\\traum-tagebuch.md`
Structure:
1. **Auf einen Blick** — Vital signs table with change indicators
2. **Erkenntnisse & Muster** — All findings with emoji
3. **Seit letztem Traum** — Diff-only section (if snapshot exists)
4. **Inventory-Details** — Status, versions, avg cards, themes sorted
5. **Second Brain** — Deck count, status, top themes, color examples
6. **Skills-Übersicht** — Total, today-changed, stale skills, YAML tags
7. **Build-Übersicht** — Per-directory PDFs/files/size/activity
8. **Hermes-Konfiguration** — Config age, profiles, cron jobs, session DB
9. **Log-Health** — Errors vs warnings, last error snippets
10. **Memory-Reflexion** — Topic categories, raw entry dump

## Cron-Job Setup (traum.py)

```bash
# Create the dream diary cron (delivers to chat)
hermes cron create \
  --schedule "0 7 * * *" \
  --name "Jerrys-nightly-dream" \
  --script "traum.py" \
  --no-agent \
  --deliver "origin"
```

Uses `no_agent=True` (script mode) → 0 tokens per run, just stdout delivery to the user's chat.

## Script 2: `memory-compressor.py` (Auto-Compress)

Location: `%LOCALAPPDATA%\\hermes\\scripts\\memory-compressor.py`

### What it does

Reads `MEMORY.md`, checks if >70% full (1540/2200 chars). If so:
1. Normalises lines (strips numbering prefixes like `1|`)
2. Splits into §-delimited blocks
3. Applies **rule-typed compression** per block type:
   - **Inventory** → keeps only key numbers (decks, built, planned)
   - **Rick/Grok** → compacts to "Rick: Grok --output-format json. 1/min, 3/batch."
   - **Etsy** → "Shop vpdeDigital. Drafts: download, shipping 307487199295, taxonomy 1138."
   - **Quality** → "Quality: Upscayl | proofreader | GitHub Actions | LanguageTool."
   - **Workflow** → "Workflow: batch-tools | local_qa | master_build."
   - **Generator** → "Generator: generate_deck_v2.py — Seite-für-Seite."
   - **Farben/Theme** → "Regel: Jedes Deck eigene Farbpalette."
   - **Generic long blocks** → truncated at 200 chars at nearest sentence end
4. Deduplicates (by fingerprinting first 40 alphanumeric chars)
5. If still >2200 chars, removes oldest blocks (last in list) until under limit

### Cron setup (memory-compressor)

```bash
# Silent background compression — no output to user
hermes cron create \
  --schedule "every 3h" \
  --name "Memory-Compressor" \
  --script "memory-compressor.py" \
  --no-agent \
  --deliver "local"
```

Runs every 3 hours, checks memory size, only writes if >70%. 0 tokens per run. Silent delivery → no spam.

### Block type matching rules

The compressor recognises blocks by keyword matching in this order:
```python
if "inventory" in low and "deck" in low:    # Inventory
elif "token-sparer" in low or "kein delegate" in low:  # Workflow
elif "upscayl" in low or "proofreader" in low:  # Quality
elif "grok" in low:  # Rick/Grok
elif "etsy" in low or "vpde" in low:  # Etsy/Shop
elif "generator" in low and "generate_deck" in low:  # Generator
elif "farb" in low or "theme_setting" in low:  # Farben
else:  # Generic truncation at 200 chars
```

## Upgrade Path: Ollama (Phase 2)

After 2+ weeks of data collection, upgrade to hybrid mode:

```bash
# Install Ollama + pull a model
ollama pull qwen2.5:7b   # good German+English, fits 8K context

# Then add a weekly LLM pass:
#   1. Collect the week's 7 dream diary entries
#   2. Feed them + current Memory/Skills to Ollama's API via requests
#   3. Prompt: "Based on this week's patterns, what should I update in memory, skills, or workflow?"
#   4. Write suggested skill patches to a proposals file
```

The local model handles **synthesis** (what does this week mean?) while the script handles **collection** (what happened this week?).

## Pitfalls

### Case Sensitivity on Inventory Status
`existing-decks.json` often has title-case statuses (`"New"`, `"Existing"`, `"Planned"`). Always use `.lower()` when matching — otherwise `"Planned"` won't match `"planned"` and counts will be wrong.

### Counting Values vs. Keys
When computing "how many planned decks are there?" — do NOT sum `1` per matching key. Sum the **value** (the count) under that key. A single key `"Planned": 19` means 19 planned decks, not 1.

```python
# WRONG — counts keys, not decks
planned = sum(1 for k, v in status.items() if ...)

# RIGHT — sums values
planned = sum(v for k, v in status.items() if k.lower() in ("planned", ...))
```

### Second Brain Markdown Structure
Idea libraries often use `### ` (H3) headers for individual deck entries, not `## ` (H2). The parser must check both:
```python
if stripped.startswith("## ") or stripped.startswith("### "):
```

### § Delimiter Handling in Memory.md
Memory.md uses `§` as a block separator, but lines carry numbering like `14|§`. The compressor scanner MUST check for `§` anywhere in the original line (before stripping numbering), not just `"§"` after stripping:
```python
# WRONG — misses numbered § lines  
if stripped == "§":

# RIGHT — catches "14|§" too
if "§" in stripped_orig or stripped == "§":
```

### MSYS vs. Windows Paths
When writing scripts to disk on Windows, use `C:\\Users\\...` full paths. MSYS-style `/c/Users/...` gets resolved incorrectly by the write_file tool (`C:\\c\\Users\\...`). In cron jobs, use `script=<name>.py` (relative to `%LOCALAPPDATA%\\hermes\\scripts\\`) to avoid path issues entirely.

### Skills Directory Nesting
Skills are at `%LOCALAPPDATA%\\hermes\\skills\\<category>\\<skill-name>\\SKILL.md` — not flat. The scanner must iterate two directory levels deep.

### No External Dependencies
The scripts use **only Python stdlib** (`os`, `json`, `datetime`, `pathlib`, `collections`, `re`). No pip installs needed. This keeps them runnable from any environment, including cron.

### Log Parsing: Errors vs. Warnings
Hermes logs mix INFO/WARNING/ERROR. The log scanner must distinguish real errors (tracebacks, exceptions, "Fatal") from high-volume warnings (API rate limits, gateway retries). Use `"error" in line and "warning" not in line` as a filter heuristic. Log files can be huge (>1K lines) — sample only the most recent 2-3 files.

### Snapshot First-Run Behaviour
On first run, `traum-snapshot.json` doesn't exist. The diff logic must handle gracefully — produce "🆓 Erster Traum — Baseline aufgezeichnet" instead of crashing or producing empty diffs.

### Gateway Muss Laufen — Sonst Feuern Cron-Jobs Nicht

**🔴 KRITISCH:** Cron-Jobs benötigen einen laufenden Gateway-Prozess. Ohne Gateway sind alle Jobs zwar registriert (`[active]`), aber feuern nie.

**Prüfung:**
```bash
hermes gateway status
# Soll zeigen: "✓ Gateway process running (PID: XXXX)"
# "✗ No gateway process detected" → Jobs feuern nicht!
```

**Fix:**
```bash
hermes gateway start                    # Prozess starten (für diese Session)
hermes gateway install                  # Windows Scheduled Task (dauerhaft)
sudo hermes gateway install --system    # Linux systemd
```

**Symptome wenn Gateway tot:**
- USER.md oder MEMORY.md laufen über (Compressor läuft nicht)
- Kein Dream Diary wird produziert (traum.py läuft nicht)
- Alle Jobs zeigen `[active]` aber Next-run-Datum wird nie erreicht

Nach Gateway-Start: `hermes cron list` prüfen — Jobs laufen jetzt automatisch.

### Cron Delivery Matters
- `--deliver origin` → output appears in the user's chat (good for dream diary)
- `--deliver local` → output saved only, no chat message (good for silent compressors)
Choosing wrong: dream diary stays silent, or compressor spams chat with "kein Bedarf" every 3 hours.

## Related: Build-Time Token Saving

This skill reduces **input tokens** across all conversations (via memory compression).
For **output-token** reduction during Roacle deck builds, see `token-spar-workflow` (roacle):
- Batch-tools.py bundles 10+ terminal calls into 1
- Local QA (PyMuPDF) replaces Beth-Vision-QA
- Combined ~80% token savings per deck build

| Mechanism | Tokens Saved | Scope |
|-----------|-------------|-------|
| Memory compression (smaller context) | ~325 Tokens/msg | All conversations |
| Batch-tools (fewer terminal calls) | ~60-80% per bulk op | Roacle builds only |

The two systems are complementary — memory compression helps every chat, batch-tools helps big builds.
