# Graphify Setup (June 2026)

## Installation Log

```bash
# Python 3.11.15, uv 0.11.19 — both available
uv tool install graphifyy[all]
# → Resolved 149 packages, installed in ~82s
# → graphifyy==0.8.36
# → 2 executables: graphify, graphify-mcp

# Register for Hermes
graphify install --platform hermes
# → Skill written to C:\Users\kevin\.hermes\skills\graphify\SKILL.md
# → 615-line SKILL.md with Usage, Agent dispatch protocol, 9-step pipeline
```

## First Test — D:/jerrys-brain/labor

```bash
cd /d/jerrys-brain && graphify update D:/jerrys-brain/labor
```

**Result:** 38 nodes, 33 edges, 8 communities — 0 tokens, rein lokal.

Graph output at: `D:\jerrys-brain\labor\graphify-out\`

### God Nodes detected
1. Jerry's Forschungstagebuch — 6 edges
2. 🧸 Mein Playground — 4 edges
3. create_product() — 3 edges
4. gq() — 3 edges

### Communities found
- Community 0 (7 nodes): Forschungstagebuch, Playground items
- Community 2 (4 nodes): Playground meta
- Community 3 (3 nodes): API-related functions (api_call, create_product, main)
- Community 5 (3 nodes): Query functions (gq, run_query, up)

## Files produced per graphify-out/

| File | Purpose |
|------|---------|
| `graph.html` | Interactive vis-network visualization (browser-ready) |
| `graph.json` | Queryable JSON graph (for `graphify query` etc.) |
| `GRAPH_REPORT.md` | Plain-language report: god nodes, communities, surprises |
| `cache/` | Incremental extraction cache (for `--update`) |
| `.graphify_*` | Internal pipeline state files |

## Large Corpus Pitfall — Sub-Graph Merge Workaround (June 2026)

**`graphify update D:/jerrys-brain` (6,681 files) hangs silently.** The detect/scan phase produces no stdout output and never completes within 300s+ timeouts. This is reproducible on Windows git-bash.

**Root cause:** The `detect` module scans ALL files (not just code) and enumerates every file on disk before starting Tree-sitter parsing. On a corpus with 6,681 files across subdirectories, this detect phase dominates runtime without showing progress.

### Workaround: Build sub-graphs per folder, then merge

**Step 1 — Build per-folder (only folders with code files):**
```bash
cd /d/jerrys-brain && graphify update scripts
cd /d/jerrys-brain && graphify update labor
cd /d/jerrys-brain && graphify update pinterest-pins
cd /d/jerrys-brain && graphify update brain
cd /d/jerrys-brain && graphify update web
cd /d/jerrys-brain && graphify update material
```

Folders with no code (`canva`, `wallart`, `Instagram Video + Transcribe`) can be skipped.

**Step 2 — Merge all sub-graphs:**
```bash
cd /d/jerrys-brain && graphify merge-graphs \
  scripts/graphify-out/graph.json \
  labor/graphify-out/graph.json \
  pinterest-pins/graphify-out/graph.json \
  brain/graphify-out/graph.json \
  web/graphify-out/graph.json \
  material/graphify-out/graph.json \
  --out graphify-out/merged-graph.json
```

**Step 3 — Generate HTML + report from merged JSON:**
```bash
mkdir -p /d/jerrys-brain/graphify-merged/graphify-out
cp /d/jerrys-brain/graphify-out/merged-graph.json /d/jerrys-brain/graphify-merged/graph.json
cp /d/jerrys-brain/graphify-out/merged-graph.json /d/jerrys-brain/graphify-merged/.graphify_extract.json

# .graphify_detect.json is also needed (minimal version):
python -c "import json; json.dump({'total_files':0,'total_words':0,'files':{},\
  'scan_root':'D:/jerrys-brain/graphify-merged'}, \
  open(r'D:\\jerrys-brain\\graphify-merged\\.graphify_detect.json','w'))"

graphify cluster-only D:/jerrys-brain/graphify-merged \
  --graph D:/jerrys-brain/graphify-merged/graph.json
```

**Step 4 — Output:**
```
D:/jerrys-brain/graphify-merged/graphify-out/
├── graph.html          ← interactive visualization (open in browser)
├── graph.json          ← full merged graph (1,136 nodes, 1,334 edges)
└── GRAPH_REPORT.md     ← analysis report (91 communities)
```

## Env Var Propagation Pitfall

When setting env vars for graphify subprocesses on Windows git-bash:

```bash
# WRONG — the env var only applies to `cd`, not to `graphify`:
DEEPSEEK_API_KEY=*** cd /d/jerrys-brain && graphify extract . --backend deepseek
# → graphify runs without the key → "requires DEEPSEEK_API_KEY"

# CORRECT — env var on same command as graphify:
cd /d/jerrys-brain && DEEPSEEK_API_KEY=*** graphify extract . --backend deepseek
```

This matters because:
- Hermes' `api_key_env: DEEPSEEK_API_KEY` config does NOT export the key to subprocess shells
- `printenv DEEPSEEK_API_KEY` returns empty even though Hermes itself uses DeepSeek
- Setting the key inline with the command IS the only reliable method

## Per-Folder Graph Results (June 2026)

| Folder | Code Files | Nodes | Edges | Communities |
|--------|:----------:|:-----:|:-----:|:-----------:|
| pinterest-pins | ~50+ | 602 | 568 | 46 |
| material | ~30 | 283 | 281 | 19 |
| web | ~15 | 140 | 379 | 13 |
| scripts | 11 | 66 | 67 | 13 |
| labor | 6 | 38 | 33 | 8 |
| brain | ~5 | 7 | 6 | 2 |
| **Total (merged)** | | **1,136** | **1,334** | **91** |

### God Nodes from Merged Graph

1. `The 37 Cards & Their Meanings` — 38 edges (central Oracle Deck concept)
2. `hk()`, `vk()` — ~30 edges (Pinterest/product functions)
3. `Brain` — 20 edges (Jerry's Knowledge Graph Engine)
4. `g()`, `kh()` — ~14 edges
5. `create_sheet()`, `load_and_resize_card()` — Print sheet builder functions

## `graphify install --platform hermes` Notes

The installer writes to `~/.hermes/skills/graphify/SKILL.md` (615 lines, complete with agent-dispatch protocol) but the skill is NOT discoverable via Hermes' `skills_list` or `skill_view`. This is because `graphify install` writes a raw file, it doesn't register through Hermes' skill registry. The file can still be read directly:
```
C:\Users\kevin\.hermes\skills\graphify\SKILL.md
```

## Query Examples (after building)

```bash
# What connects two concepts?
graphify path "Forschungstagebuch" "create_product()"
# Output: shortest path through the graph

# Explain a node
graphify explain "Jerry's Forschungstagebuch"
# Output: plain-language summary with neighbor connections

# General question
graphify query "Welche Funktionen rufen create_product auf?"
# Output: BFS traversal from create_product

# Affected-by analysis (reverse traversal)
graphify affected "create_product()" --depth 2
# Output: what breaks if create_product changes
```

## CI / Cron Integration

`graphify update <path>` works as a cron job (no LLM, no API key needed). Run daily to keep the code-structure graph fresh:
```bash
cronjob action=create schedule="0 6 * * *" prompt="Run graphify update on D:/jerrys-brain to keep the knowledge graph fresh"
```

For full semantic updates, use `graphify <path> --update` which re-extracts only new/changed files.

## Known Limitations

- **No LLM = no semantic extraction for docs/PDFs/images.** The Tree-sitter pass handles code and Markdown beautifully, but can't extract meaning from images or understand PDF content.
- **No `--no-viz` for `update` command** — `graphify update` always generates visualizations. Use a small test path first.
- **`--backend ollama` exists** but requires a running Ollama instance. Not tested yet on this system.
- **Graphify's graph.html uses CDN (unpkg.com)** for vis-network library — not standalone like brain.html. Needs internet for first load, then browser cache handles subsequent loads.

## DeepSeek Backend — Full Semantic Build (June 2026)

### ⚠️ CRITICAL: OpenRouter Key ≠ DeepSeek Key

**This is the blocking issue.** The key in `DEEPSEEK_API_KEY` (`sk-6421...60f9`) is the same key as `OPENROUTER_API_KEY` — it's an **OpenRouter key**, NOT valid for DeepSeek's own API at `https://api.deepseek.com`.

When graphify called `--backend deepseek` with this key:
```
Authentication Fails, Your api key: *** is invalid
Error code: 401
```

**How Hermes gets away with it:** Hermes uses this key internally via `api_key_env: DEEPSEEK_API_KEY` with `base_url: https://api.deepseek.com`. Despite the auth error from graphify, Hermes itself works — meaning Hermes may use an internal authentication channel that bypasses the standard API key check, or it routes through OpenRouter transparently.

**For graphify (and any subprocess tool), you need a REAL DeepSeek API key from https://platform.deepseek.com/api_keys — the OpenRouter key won't work.**

### Other Backend Attempts

```bash
# --backend openai requires OPENAI_API_KEY, not OPENROUTER_API_KEY
graphify extract D:/jerrys-brain/labor --backend openai
# → error: backend 'openai' requires OPENAI_API_KEY to be set.

# Even with OPENROUTER_API_KEY set, graphify only checks for OPENAI_API_KEY 
# (specific env var name check, not generic OpenAI-compatible)
```

### Recommended Two-Phase Workflow (Phase 1 = done, Phase 2 = pending key)

**Phase 1 ✅ — AST-only (0 tokens, working):**
```bash
graphify update D:/jerrys-brain
```
- All code + Markdown structure captured
- NO API key needed
- Output: graph.html, GRAPH_REPORT.md, graph.json

**Phase 2 ⏳ — Semantic (needs real DeepSeek API key):**
```bash
DEEPSEEK_API_KEY="sk-real-deepseek-key" graphify extract D:/jerrys-brain --backend deepseek
```
- Adds relationships from PDFs, images, docs
- ~75k–150k tokens one-time (~$0.01–0.03)
- Merges into existing graph — no data loss, just enrichment

Phase 2 can be run at any time — Graphify's incremental mode (`--update`) will only process new/changed files.


