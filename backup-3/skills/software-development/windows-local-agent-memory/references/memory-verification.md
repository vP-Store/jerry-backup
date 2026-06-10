# Memory.py — Smoke-Test Protokoll

Vollständiger Funktionstest in <60 Sekunden. Alle 4 CLI-Kommandos müssen fehlerfrei durchlaufen.

## Voraussetzung

```bash
# Ollama läuft?
curl -s http://localhost:11434/api/tags | head -c 100
# → {"models":[{"name":"nomic-embed-text:latest",...}} OK

# memory.py existiert?
ls -la /d/jerrys-brain/mem0/memory.py
# → muss existieren
```

## 1. Add

```bash
python /d/jerrys-brain/mem0/memory.py add \
  "Smoke-Test: funktioniert das System?" \
  --user scott
```

**Erwartet:**
```json
{
  "status": "ok",
  "action": "add",
  "memory_ids": ["..."],
  "count": 1
}
```

Timeout: ~10-20s (Ollama Embedding). Bei Timeout → Ollama neustarten (`ollama serve` prüfen).

## 2. Search

```bash
python /d/jerrys-brain/mem0/memory.py search \
  "Smoke-Test funktioniert" \
  --user scott \
  --limit 3
```

**Erwartet:**
```json
{
  "status": "ok",
  "action": "search",
  "results": [
    {"id": "...", "memory": "Smoke-Test: funktioniert das System?", "score": 0.8+}
  ]
}
```

Score ≥ 0.7 ist gut. Score > 0.9 → perfekter Match. Bei 0 Ergebnissen → Embedding-Modell prüfen.

## 3. History

```bash
python /d/jerrys-brain/mem0/memory.py history \
  --user jerry \
  --limit 2
```

**Erwartet:**
```json
{
  "status": "ok",
  "action": "history",
  "user": "jerry",
  "count": 2,
  "memories": [
    {"id": "...", "memory": "...", "created_at": "2026-..."},
    {"id": "...", "memory": "...", "created_at": "2026-..."}
  ]
}
```

## 4. Delete (Cleanup)

```bash
# MEMORY_ID aus dem add-Output oder search-Resultat kopieren
python /d/jerrys-brain/mem0/memory.py delete "MEMORY_ID" --user scott
```

**Erwartet:**
```json
{
  "status": "ok",
  "action": "delete",
  "memory_id": "...",
  "deleted": true
}
```

## Fehler-Checkliste

| Symptom | Ursache | Fix |
|---------|---------|-----|
| `ModuleNotFoundError: numpy` | venv ohne numpy | `pip install numpy` |
| Timeout >30s bei add/search | Ollama nicht bereit | `curl localhost:11434/api/tags` prüfen |
| Score 0.0 bei search | Embedding fehlerhaft | nomic-embed-text neupullen |
| `Connection refused` | Ollama läuft nicht | `ollama serve` starten |
| `venv/Scripts/python` fehlt | venv nicht erstellt | `python -m venv venv` + pip installs |

## Schnell-Check (ein Befehl)

```bash
# Läuft der Kern? Add + Search + Delete in einer Zeile
python /d/jerrys-brain/mem0/memory.py add "ping" --user test && \
python /d/jerrys-brain/mem0/memory.py search "ping" --user test --limit 1 | grep -q "score" && \
echo "✅ MEMORY SYSTEM OK" || echo "❌ MEMORY SYSTEM DEFEKT"
```
