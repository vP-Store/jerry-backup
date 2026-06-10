---
name: local-agent-memory
description: Build persistent local memory for an AI agent — JSON+Ollama embeddings approach on Windows, with Mem0/Qdrant alternatives and known pitfalls.
version: 1.0.0
author: Jerry Smith
platforms: [windows]
metadata:
  hermes:
    tags: [memory, windows, ollama, embeddings, local, persistence]
---

# Local Agent Memory

Set up a persistent, local, token-free memory system for an AI agent on Windows. Covers the working approach (JSON + Ollama embeddings + cosine similarity) and the blocked approach (Mem0 + Qdrant local, which has a hard lock problem on this platform).

## Architecture Decision

**Use: JSON file + Ollama embeddings + numpy cosine similarity.**

Skip Mem0 with Qdrant local on Windows: `qdrant-client` uses `portalocker` → `msvcrt.locking()` which raises `portalocker.exceptions.AlreadyLocked` even on single-process use after a clean exit. The `.lock` file survives process death and cannot be deleted while the handle is held. The only workaround on Windows is running a full Qdrant HTTP server (needs Docker) or using `:memory:` mode (volatile — data lost on restart).

The JSON approach is simpler, more portable, and gives the agent full control over its own memory without external services.

## Components

### 1. Memory Python Script (`memory.py`)

Standalone CLI that Hermes calls. Structure:

```
D:/jerrys-brain/mem0/
├── memory.py          # CLI entry point
├── memories.json      # All stored memories (with embeddings)
├── memories.json.bak  # Auto-created backup on every save
└── venv/              # Python venv with requests + numpy
```

CLI commands:
```bash
python memory.py add "Fakt über mich" --user jerry
python memory.py search "Suchbegriff" --user jerry --limit 5
python memory.py history --user jerry --limit 10
python memory.py delete MEMORY_ID --user jerry
```

### 2. JSON Schema

Each memory entry:
```json
{
  "id": "uuid-string",
  "text": "The stored fact",
  "user": "jerry",
  "created_at": "2026-06-09T13:04:54",
  "embedding": [0.123, -0.456, ...]  // 768-dim vector from nomic-embed-text
}
```

### 3. Ollama Dependencies

| Model | Size | Role |
|-------|------|------|
| `nomic-embed-text:latest` | 274 MB | Text → embedding vector |
| `qwen2.5:7b` (optional) | 4.7 GB | LLM fact extraction from raw text |

## Implementation Pattern

```python
# Core flow:
embedding = ollama_embed(text)          # nomic-embed-text via /api/embeddings
memories = load_json(MEMORY_FILE)       # read all
memories.append({id, text, user, embedding, created_at})
save_json(MEMORY_FILE, memories)        # also writes .bak copy

# Search:
query_emb = ollama_embed(query)
for m in user_memories:
    score = cosine_similarity(query_emb, m["embedding"])
scored.sort(key=lambda x: x["score"], reverse=True)
```

## Pitfalls

### Qdrant Local on Windows (DO NOT USE)
- `portalocker.exceptions.AlreadyLocked` after any process exit
- `.lock` file pinned by orphaned handle — can't delete even with `rm -f`
- `RuntimeError: Storage folder is already accessed by another instance`
- Affects ALL on-disk QdrantLocal instances, including Mem0's internal telemetry store at `~/.mem0/`
- Workaround: use `client: ':memory:'` in Mem0 config (but data is volatile)

### LLM Fact Extraction
- Ollama LLM call per `add()` adds 5-15s latency
- Extraction sometimes creates facts too terse to match semantically
- **Fix**: store BOTH extracted facts AND verbatim original text (two entries per fact)

### JSON as Vector Store
- Loading 30K+ entries into memory may be slow — consider chunking
- Backup strategy: save `.bak` on every write
- No concurrent-write safety (single-user agent is fine)

## Integration with Hermes

Make the memory.py callable from Hermes via terminal():

```python
from hermes_tools import terminal
r = terminal(f'python D:/jerrys-brain/mem0/memory.py search "query" --user jerry --limit 5')
result = json.loads(r["output"])
```

Dashboard integration: Streamlit tab that calls `memory.py search` via subprocess.
