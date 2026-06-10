# Local Memory — JSON + Ollama Embeddings (Windows-safe)

Full CLI interface for the lightweight memory system described in Step 6 of `SKILL.md`.

## Installation

```bash
cd D:/jerrys-brain/mem0
python -m venv venv
source venv/Scripts/activate
pip install requests numpy
```

Save `memory.py` in the same directory (see template below).

## CLI Usage

```bash
# Add a memory (Ollama LLM extracts key facts automatically)
python memory.py add "Jerry wohnt auf D:/jerrys-brain/"

# Add without LLM extraction (stores verbatim)
python memory.py add "Mein Geburtstag ist am 1. Januar" --no-extract

# Semantic search
python memory.py search "Wo wohnt Jerry?" --limit 3

# Show all memories (newest first)
python memory.py history --limit 10

# Delete a memory
python memory.py delete MEMORY_ID
```

## Script Template — `memory.py`

```python
#!/usr/bin/env python3
"""Hermes Memory — lightweight, Windows-safe, Ollama embeddings + JSON storage."""
import json, os, sys, time, uuid, argparse, numpy as np
from pathlib import Path

MEMORY_FILE = Path("D:/jerrys-brain/mem0/memories.json")
OLLAMA_URL = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text:latest"
LLM_MODEL = "qwen2.5:7b"

# ── Core Functions ───────────────────────────────────────────

def load():
    return json.loads(MEMORY_FILE.read_text(encoding="utf-8")) if MEMORY_FILE.exists() else []

def save(memories):
    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(memories, ensure_ascii=False, indent=2)
    MEMORY_FILE.write_text(text, encoding="utf-8")
    MEMORY_FILE.with_suffix(".json.bak").write_text(text, encoding="utf-8")

def embed(text):
    import requests
    r = requests.post(f"{OLLAMA_URL}/api/embeddings",
        json={"model": EMBED_MODEL, "prompt": text}, timeout=30)
    r.raise_for_status()
    return r.json()["embedding"]

def similarity(a, b):
    a, b = np.array(a), np.array(b)
    norm = np.linalg.norm(a) * np.linalg.norm(b)
    return float(np.dot(a, b) / norm) if norm else 0

# ── Commands ─────────────────────────────────────────────────

def cmd_add(text, user="jerry", extract=True):
    texts = [text]
    if extract:
        try:
            # Use Ollama LLM to extract concise facts
            import requests
            prompt = (f"Extrahiere aus dem folgenden maximal 2 prägnante Fakten "
                      f"(max 20 Wörter pro Fakt). NUR die Fakten, einer pro Zeile:\n{text}")
            r = requests.post(f"{OLLAMA_URL}/api/generate",
                json={"model": LLM_MODEL, "prompt": prompt, "stream": False,
                       "options": {"temperature": 0, "num_predict": 100}}, timeout=30)
            r.raise_for_status()
            texts = [l.strip("- ").strip() for l in r.json().get("response","").split("\n") if l.strip()]
            texts = texts or [text]
        except Exception:
            texts = [text]  # Fallback to original

    memories = load()
    added = []
    for t in texts:
        try:
            emb = embed(t)
        except Exception as e:
            print(f"Embedding failed: {e}", file=sys.stderr); return None
        mem = {"id": str(uuid.uuid4()), "text": t, "user": user,
               "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "embedding": emb}
        memories.append(mem)
        added.append(mem["id"])
    save(memories)
    return {"memory_ids": added, "count": len(added)}

def cmd_search(query, user="jerry", limit=5):
    q_emb = embed(query)
    memories = [m for m in load() if m.get("user") == user]
    scored = sorted([{"id": m["id"], "memory": m["text"],
                       "score": round(similarity(q_emb, m.get("embedding",[])), 4)}
                     for m in memories], key=lambda x: x["score"], reverse=True)
    return {"results": scored[:limit], "count": len(scored[:limit])}

def cmd_history(user="jerry", limit=10):
    memories = [m for m in load() if m.get("user") == user]
    memories.reverse()
    return {"memories": [{"id": m["id"], "memory": m["text"], "created_at": m.get("created_at","")}
                         for m in memories[:limit]], "count": min(len(memories), limit)}

def cmd_delete(memory_id, user="jerry"):
    memories = load()
    before = len(memories)
    memories = [m for m in memories if not (m["id"] == memory_id and m.get("user") == user)]
    if len(memories) == before:
        return {"status": "not_found"}
    save(memories)
    return {"status": "deleted"}

# ── CLI ──────────────────────────────────────────────────────

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add"); a.add_argument("text"); a.add_argument("--user", default="jerry")
    a.add_argument("--no-extract", action="store_true")
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--user", default="jerry")
    s.add_argument("--limit", type=int, default=5)
    h = sub.add_parser("history"); h.add_argument("--user", default="jerry"); h.add_argument("--limit", type=int, default=10)
    d = sub.add_parser("delete"); d.add_argument("memory_id"); d.add_argument("--user", default="jerry")
    args = p.parse_args()

    if args.cmd == "add": result = cmd_add(args.text, args.user, not args.no_extract)
    elif args.cmd == "search": result = cmd_search(args.query, args.user, args.limit)
    elif args.cmd == "history": result = cmd_history(args.user, args.limit)
    elif args.cmd == "delete": result = cmd_delete(args.memory_id, args.user)

    print(json.dumps(result, indent=2, ensure_ascii=False))
```

## Performance Notes

- Each `add` call makes 2 API calls to Ollama: 1 for LLM extraction + 1 for embedding (~5-15s total)
- Each `search` call makes 1 embedding call + N cosine similarity comparisons (N = total memories)
- With 24 memories, search is instant after embedding
- Use `--no-extract` for verbatim storage (no LLM call, just embedding)
