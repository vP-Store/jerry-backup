---
name: windows-local-agent-memory
description: "Persistent agent memory on Windows without Docker — uses Ollama embeddings + JSON file storage. Avoids Mem0/Qdrant file-lock issues that break on Windows."
version: 1.0.0
author: Jerry (Hermes Agent)
tags: [memory, windows, ollama, embedding, vector-search, persistence]
---

# Windows Local Agent Memory

Mem0 with Qdrant local storage has **file-locking issues on Windows** (`portalocker` + `msvcrt`). The workaround is a lightweight custom memory system using Ollama for embeddings + JSON file storage with cosine similarity search.

## Architecture

```
memory.py  (CLI interface)
  → Ollama nomic-embed-text (embeddings, 274MB model)
  → Ollama qwen2.5:7b (optional LLM fact extraction)
  → memories.json + memories.json.bak (persistence)
  → cosine similarity via numpy (search)
```

No Docker, no API key, no external service, **zero lock problems**.

## Implementation

### 1. Prerequisites

```bash
# Ollama must be running
ollama pull nomic-embed-text      # 274MB — embeddings only
ollama pull qwen2.5:7b             # 4.7GB — optional LLM extraction
```

### 2. Core Memory Script

Create `memory.py` (see `references/memory-script-template.md` for the full working script).

### 3. Key Config

```python
MEMORY_CONFIG = {
    'embedder': 'ollama',           # nomic-embed-text:latest
    'llm': 'ollama',                # qwen2.5:7b (optional extractions)
    'storage': 'json',              # memories.json + .bak
    'search': 'cosine_similarity',  # numpy-based
}
```

## CLI Usage

```bash
# Store a fact (auto-extracts key facts via LLM)
python memory.py add "Jerry wohnt auf D:/jerrys-brain/" --user jerry

# Store verbatim (skip LLM extraction)
python memory.py add "wichtiger Fakt" --user jerry --no-extract

# Semantic search
python memory.py search "Wo wohnt Jerry?" --user jerry --limit 5

# Show all memories
python memory.py history --user jerry --limit 20

# Delete a memory
python memory.py delete MEMORY_ID --user jerry
```

## Why Not Mem0?

| Issue | Mem0 + Qdrant | Custom memory.py |
|-------|--------------|------------------|
| Windows lock issue | ❌ portalocker fails | ✅ No locks |
| Docker needed | ⚠️ For server mode | ❌ No |
| API keys | ⚠️ Needs embedding API | ✅ Ollama only |
| Dependencies | Heavy (qdrant, neo4j) | ✅ requests + numpy |
| Persistence | DB files | ✅ JSON + .bak |
| Speed | Fast (indexed) | ✅ Fast for <1000 entries |

## Integration with Hermes

Call from any Hermes session:

```bash
python D:/your-path/memory.py search "query" --user jerry
python D:/your-path/memory.py add "new fact" --user jerry
```

## Pitfalls

- **LLM extraction is slow** (10-20s per fact) — use `--no-extract` for speed
- **nomic-embed-text has 768-dim embeddings** — ensure `embedding_model_dims: 768` in any vector store config
- **Qdrant local locks persist after process exit** — on Windows, delete `qdrant_db/.lock` or use a fresh path
- **Memory.json can grow large** — 1000 entries ≈ 25MB; switch to ChromaDB at that scale
- **cosine similarity is O(n)** — fine for <1000 entries; use ChromaDB for larger datasets

## Reference Files

- `references/memory-script-template.md` — Full working memory.py implementation
- `references/memory-verification.md` — Smoke-test protocol: exact add/search/history/delete commands with expected outputs (run after any rebuild)
- `references/etsy-token-refresh.md` — Auto-refresh pattern for Etsy API tokens (also useful for memory-adjacent API automation)
