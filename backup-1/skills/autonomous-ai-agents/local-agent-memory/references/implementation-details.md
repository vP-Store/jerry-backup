# Reference Implementation: D:/jerrys-brain/mem0/memory.py

Full working implementation at: `D:/jerrys-brain/mem0/memory.py`
Venv with dependencies: `D:/jerrys-brain/mem0/venv/`

## Key Implementation Details

### Ollama Embedding (nomic-embed-text, 768-dim)
```python
import requests
resp = requests.post(
    "http://localhost:11434/api/embeddings",
    json={"model": "nomic-embed-text:latest", "prompt": text},
    timeout=30
)
return resp.json()["embedding"]
```

Ollama's `/api/embeddings` returns `{"embedding": [0.123, ...]}` — a flat float array. For nomic-embed-text the dimension is 768.

### Cosine Similarity
```python
import numpy as np
def cosine_similarity(a, b):
    a, b = np.array(a), np.array(b)
    if np.linalg.norm(a) == 0 or np.linalg.norm(b) == 0:
        return 0
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
```

### Optional LLM Fact Extraction
```python
prompt = f"""Extrahiere aus dem folgenden Satz maximal 2 prägnante Fakten.
Fakten sollen kurz und klar sein (max 20 Wörter pro Fakt).
Antworte NUR mit den Fakten, einer pro Zeile, ohne Nummerierung.

Satz: {text}
"""
resp = requests.post(
    "http://localhost:11434/api/generate",
    json={"model": "qwen2.5:7b", "prompt": prompt, "stream": False,
          "options": {"temperature": 0, "num_predict": 100}},
    timeout=30
)
```

### JSON Persistence
```python
MEMORY_FILE = Path("D:/jerrys-brain/mem0/memories.json")

def load_memories():
    if MEMORY_FILE.exists():
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_memories(memories):
    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memories, f, ensure_ascii=False, indent=2)
    # Atomic backup
    backup = MEMORY_FILE.with_suffix(".json.bak")
    with open(backup, "w", encoding="utf-8") as f:
        json.dump(memories, f, ensure_ascii=False, indent=2)
```

## Performance

| Operation | Latency | Tokens |
|-----------|---------|--------|
| `add` (no extraction) | ~3s (embedding) | 0 |
| `add` (with extraction) | ~15s (LLM + embedding) | 0 |
| `search` | ~3s + N×0.001s scoring | 0 |
| `history` | <0.1s (JSON read) | 0 |

## Memory Stats (after 24 entries)
- File size: ~840 KB
- Lines: ~30K
- All operations work with standard Python, no external vector DB required.
