# Memory Script — Core Patterns

The full implementation lives at `D:/jerrys-brain/mem0/memory.py`. Below are the essential patterns for building your own.

## Config

```python
MEMORY_DIR = Path("D:/path/to/memory")
MEMORY_FILE = MEMORY_DIR / "memories.json"
OLLAMA_URL = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text:latest"
LLM_MODEL = "qwen2.5:7b"
```

## Core Functions

### Store a memory

```python
def cmd_add(text, user="jerry", extract=True):
    memories = load_memories()  # from JSON
    texts_to_store = [text]
    
    if extract:
        # Option A: LLM extracts key facts (slow, 10-20s)
        texts_to_store = ollama_extract_facts(text)
    
    for t in texts_to_store:
        embedding = ollama_embed(t)  # nomic-embed-text via Ollama
        memory = {
            "id": str(uuid.uuid4()),
            "text": t,
            "user": user,
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "embedding": embedding,
        }
        memories.append(memory)
    
    save_memories(memories)  # JSON + .bak
```

### Semantic search

```python
def cmd_search(query, user="jerry", limit=5):
    query_emb = ollama_embed(query)
    memories = load_memories()
    user_memories = [m for m in memories if m.get("user") == user]
    
    scored = []
    for m in user_memories:
        score = cosine_similarity(query_emb, m.get("embedding", []))
        scored.append({"id": m["id"], "memory": m["text"], "score": round(score, 4)})
    
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:limit]
```

### Cosine similarity

```python
import numpy as np

def cosine_similarity(a, b):
    a, b = np.array(a), np.array(b)
    if np.linalg.norm(a) == 0 or np.linalg.norm(b) == 0:
        return 0
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
```

### Ollama embedding

```python
import requests

def ollama_embed(text):
    resp = requests.post(
        f"{OLLAMA_URL}/api/embeddings",
        json={"model": EMBED_MODEL, "prompt": text},
        timeout=30
    )
    resp.raise_for_status()
    return resp.json()["embedding"]
```

### Save with backup

```python
def save_memories(memories):
    with open("memories.json", "w", encoding="utf-8") as f:
        json.dump(memories, f, ensure_ascii=False, indent=2)
    # Backup
    with open("memories.json.bak", "w", encoding="utf-8") as f:
        json.dump(memories, f, ensure_ascii=False, indent=2)
```

## Scaling Notes

- **<100 entries**: JSON + cosine similarity is fine
- **100-1000 entries**: Add ChromaDB as backend (pip install chromadb, EphemeralClient)
- **>1000 entries**: Use ChromaDB PersistentClient or Qdrant server mode
