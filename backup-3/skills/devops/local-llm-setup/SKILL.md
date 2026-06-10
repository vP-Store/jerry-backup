---
name: local-llm-setup
description: >-
  Install, configure, and set up local LLM inference (Ollama) alongside cloud
  models (hybrid mode) on Windows. Covers download strategies when CLI tools
  are slow, silent-install fallback via .bat, Hermes provider configuration,
  and local memory setup (Mem0).
version: 1.0.0
author: Jerry Smith
trigger:
  - ollama install
  - ollama setup
  - local model
  - hybrid ai
  - lokales llm
  - lokale inference
  - local inference
  - mem0 setup
  - ollama konfig
  - ollama config
---

# Local LLM Setup — Windows (Jerry's Workflow)

## Architecture

```
User's PC (Windows)
├── C:\Users\<user>\AppData\Local\Programs\Ollama\   ← Program (small)
├── D:\jerrys-brain\ollama\models\                    ← Models (BIG, on external)
│   └── qwen2.5:7b, nomic-embed-text, ...
├── D:\jerrys-brain\mem0\venv\                        ← Memory (Python venv)
└── Hermes Config
    └── providers.ollama → http://localhost:11434/v1
```

**Goal:** Simple tasks → Ollama (0 tokens). Complex tasks → DeepSeek/GPT (quality).

## Step 1: Download Ollama

On Windows, CLI download methods may be slow or timeout for the 1.3GB installer.
Try these in order:

### Method A: winget (RECOMMENDED — most reliable)
```powershell
winget install --id Ollama.Ollama --exact --accept-source-agreements --accept-package-agreements
```

### Method B: PowerShell WebClient
```powershell
$wc = New-Object System.Net.WebClient
$wc.DownloadFile('https://github.com/ollama/ollama/releases/latest/download/OllamaSetup.exe', 'D:\path\to\OllamaSetup.exe')
```

### Method C: curl with long timeout
```bash
curl -L --connect-timeout 30 --max-time 600 -o /d/path/OllamaSetup.exe "https://github.com/ollama/ollama/releases/latest/download/OllamaSetup.exe"
```

### Method D: Copy from winget cache (if winget partially downloaded)
The winget cache at `%LOCALAPPDATA%\Temp\WinGet\<package>\<hash>.tmp` often has
the full download even when winget itself was cancelled. Copy it, rename to .exe.

## Step 2: Set OLLAMA_MODELS (models go to D:\, not C:\)

```powershell
# As Windows User env var (persists across reboots):
[System.Environment]::SetEnvironmentVariable('OLLAMA_MODELS', 'D:\jerrys-brain\ollama\models', 'User')

# For immediate effect in current session:
$env:OLLAMA_MODELS = 'D:\jerrys-brain\ollama\models'
```

## Step 3: Install Ollama

### Silent install (may fail due to UAC):
```powershell
$env:OLLAMA_MODELS = 'D:\jerrys-brain\ollama\models'
Start-Process -FilePath 'D:\path\to\OllamaSetup.exe' -ArgumentList '/S' -Wait
```

### Fallback: interactive install via .bat
When silent install fails (UAC blocking, no admin terminal), create a one-click
batch file on D:\ and tell the user to double-click it:

```bat
@echo off
title Ollama Installer
set OLLAMA_MODELS=D:\jerrys-brain\ollama\models
start /wait "" "%~dp0OllamaSetup.exe" /S
if errorlevel 1 start "" "%~dp0OllamaSetup.exe"
ollama pull qwen2.5:7b
echo Done!
pause
```

The `/S` silent flag often fails in non-admin terminals. The `if errorlevel 1`
block opens the installer interactively so the user gets the UAC prompt.

## Step 4: Pull Models

After installation, Ollama runs as a background service (on Windows tray).

### Model download behaviour

Models are large (qwen2.5:7b = 4.7 GB, downloads at ~3 MB/s over Wi-Fi → ~25 min).
Always use `terminal(background=True, notify_on_complete=True)` for pulls, or run
`ollama pull` in a separate terminal window — foreground 600s timeouts WILL expire.

Monitor progress with `ollama list` (shows once at least one layer downloaded).
The download goes through multiple layers: a large 4.7 GB model blob, plus small
config/metadata files (68 B–11 KB). Final step is SHA256 verification.

```bash
# General-purpose 7B (good balance of quality/speed on 4GB VRAM, ~4.7 GB)
ollama pull qwen2.5:7b

# Embedding model for Mem0 vector search
ollama pull nomic-embed-text

# Optional: coding-focused
ollama pull qwen2.5-coder:7b

# Optional: smaller/faster
ollama pull phi-4-mini:q4_K_M
```

### Verify model is loaded

```bash
ollama list
# Expected:
# NAME           ID           SIZE     MODIFIED
# qwen2.5:7b     845dbda0ea48 4.7 GB   3 seconds ago

# Quick inference test
ollama run qwen2.5:7b "Say hello in one word" 2>/dev/null
```

## Step 5: Configure Hermes Hybrid Mode

```bash
# Add Ollama as a provider (use hermes config set — don't edit yaml directly)
hermes config set providers.ollama.base_url "http://localhost:11434/v1"
hermes config set providers.ollama.default_model "qwen2.5:7b"
hermes config set providers.ollama.api_key "ollama"
hermes config set fallback_providers '["ollama"]'
```

This means:
- **Default model** stays as DeepSeek (or whatever is set) — primary for complex work
- **Ollama as fallback** — for simple tasks when primary is unavailable
- To explicitly use Ollama: `hermes --provider ollama`

### Subagent Delegation on Ollama

For running subagents (e.g. Morty) locally on Ollama:

```bash
hermes config set delegation.provider ollama
hermes config set delegation.model qwen2.5:7b
hermes config set delegation.base_url "http://localhost:11434/v1"
hermes config set delegation.api_key "ollama"
```

**Pitfall:** This makes ALL subagents use Ollama. To switch back to DeepSeek:
```bash
hermes config set delegation.provider deepseek
hermes config set delegation.model deepseek-v4-flash
```
There is no per-subagent provider override in delegate_task — config change is the only way.

### Cron Job for Local Tasks

After delegation is set to Ollama, schedule nightly graph maintenance:
```bash
hermes cron create --name "Morty Graph" --schedule "0 3 * * *" --deliver all --prompt "Check the knowledge graph at D:\jerrys-brain\brain\export.json and report health in German."
```

## Step 6: Set Up Local Memory — Custom JSON+Ollama System

### ⚠️ Mem0+Qdrant — Windows Lock Problem

The **Mem0 library with Qdrant on-disk** has a fundamental issue on Windows:
`portalocker` uses `msvcrt.locking()` which creates exclusive file locks. If a previous
Python process exits uncleanly (timeout, Ctrl+C, crash), the `.lock` file persists and
**blocks all subsequent connections** with:
```
RuntimeError: Storage folder D:/.../qdrant_db is already accessed
by another instance of Qdrant client.
```
Even `taskkill /F /IM python.exe` does not always release the lock because `portalocker`
writes a `.lock` file to disk that survives process termination. The only recovery is
deleting the entire `qdrant_db` directory.

**Fix:** Use the lightweight JSON+Ollama memory system below instead of Mem0+Qdrant.

### Recommended: Custom JSON + Ollama Embeddings Memory

Build a zero-dependency memory system (apart from `requests` and `numpy`) that stores
memories as JSON on disk and uses Ollama's embedding endpoint for semantic search.

**Architecture:**

```
D:/jerrys-brain/mem0/
├── venv/                          ← Python venv (pip install requests numpy)
├── memory.py                      ← Main script (add/search/history/delete)
├── memories.json                  ← All stored memories
├── memories.json.bak              ← Auto-backup on every write
└── etsy_refresh.py                ← Sidecar: Etsy token refresh helper
```

**Core pattern — embed + similarity search via Ollama:**

```python
import json, uuid, time, numpy as np
from pathlib import Path

MEMORY_FILE = Path("D:/jerrys-brain/mem0/memories.json")

def embed(text):
    import requests
    r = requests.post("http://localhost:11434/api/embeddings",
        json={"model": "nomic-embed-text:latest", "prompt": text}, timeout=30)
    return r.json()["embedding"]

def similarity(a, b):
    a, b = np.array(a), np.array(b)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))) if np.linalg.norm(a) and np.linalg.norm(b) else 0

def add_memory(text, user="jerry"):
    memories = json.loads(MEMORY_FILE.read_text()) if MEMORY_FILE.exists() else []
    mem = {"id": str(uuid.uuid4()), "text": text, "user": user,
           "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "embedding": embed(text)}
    memories.append(mem)
    MEMORY_FILE.write_text(json.dumps(memories, ensure_ascii=False, indent=2))
    MEMORY_FILE.with_suffix(".json.bak").write_text(json.dumps(memories, ensure_ascii=False, indent=2))
    return mem["id"]

def search(query, user="jerry", limit=5):
    q_emb = embed(query)
    memories = [m for m in (json.loads(MEMORY_FILE.read_text()) if MEMORY_FILE.exists() else [])
                if m.get("user") == user]
    scored = sorted([{"id": m["id"], "memory": m["text"], "score": similarity(q_emb, m["embedding"])}
                     for m in memories], key=lambda x: x["score"], reverse=True)
    return scored[:limit]
```

See `references/local-memory-json-ollama.md` for the full CLI interface with argparse.

**Key advantages over Mem0+Qdrant:**
- ✅ **No lock issues** — JSON file, single-writer, atomic writes
- ✅ **Auto-backup** — every save creates `.bak` alongside the main file
- ✅ **No external services** — just Ollama (already running) + JSON file
- ✅ **Portable** — move `memories.json` anywhere, it's plain JSON
- ✅ **Composable** — call from Python, CLI, or dashboard
- ❌ No graph relationships (Mem0's Neo4j feature) — but for 90% of use cases, semantic search on flat facts is sufficient

## Pitfalls

### 1. Large downloads timeout (>600s)
**Fix:** Use winget (resumes on restart) or background download with
`terminal(background=True, notify_on_complete=True)`. Do NOT use
foreground curl for >500MB files — it will time out eventually.

### 2. Silent install fails (/S does nothing)
**Root cause:** UAC blocks non-admin terminal. The `/S` flag may not work
even with admin (some Ollama versions have a GUI prompt before extracting).
**Fix:** Create a .bat that tries silent, then opens interactive on failure.
Tell user to double-click it (not run via terminal).

### 3. Qdrant on-disk on Windows: file lock blocks reconnection
**Root cause:** `portalocker` (used by `qdrant-client` on-disk mode) creates an
exclusive file lock via `msvcrt.locking()`. If the Python process crashes or
times out, the `.lock` file persists and blocks all future connections with
"Storage folder already accessed". `taskkill /F` does not release it.
The `mem0ai` library also creates a telemetry qdrant DB at `~/.mem0/migrations_qdrant`.
**Fix:** Avoid Mem0+Qdrant on Windows entirely. Use the JSON+Ollama approach in Step 6.
See `references/local-memory-json-ollama.md`.

### 4. Model downloads timeout in terminal (>600s)
**Root cause:** Models like qwen2.5:7b are 4.7 GB and download at ~3 MB/s — always
over 600 seconds. A foreground terminal command will timeout.
**Fix:** Always use `terminal(background=True, notify_on_complete=True)` for
`ollama pull`, then poll with `process(action='poll')` or run `ollama list` to
check progress. The download survives even if the parent conversation ends.

### 5. Config edit blocked by security guard
**Fix:** Use `hermes config set` CLI, never edit config.yaml directly.
The agent tool refuses writes to `config.yaml`.

## Verification

```bash
# Check Ollama is running
curl -s http://localhost:11434/api/tags

# Check models
ollama list

# Check Hermes config
hermes config get providers.ollama

# Check dashboard is live
curl -s -o /dev/null -w "%{http_code}" http://localhost:8501
```
