# Seed Auto-Discovery: Python Tools & Scripts

## Was es macht

Seit Upgrade Night (09.06.2026) scannt `seed_second_brain.py` automatisch zwei Verzeichnisse nach Python-Tools und Scripts:

- `D:/jerrys-brain/mem0/*.py` — Meine aktiven Helfer (memory.py, graph_query.py, deck_inventory.py, etc.)
- `D:/jerrys-brain/scripts/*.py` — Seed/Build-Scripts (seed_*, rebuild_brain, cleanup_graph, etc.)

## Wie es funktioniert

```python
TOOL_DIRS = [
    r"D:\jerrys-brain\mem0",
    r"D:\jerrys-brain\scripts",
]
```

Für jede `.py` Datei (ausser `test_*` und `_*`):
1. Prüft ob der Node bereits existiert (idempotent)
2. Holt Description aus `TOOL_DESCRIPTIONS`-Dict oder extrahiert Docstring
3. Erzeugt Node mit `type="Tool"`, `color="#ff8a65"`, `size=28`
4. Verbindet mit `Tool-Kategorie: {dir_name}` (Concept-Node)
5. Verbindet mit `🔧 Jerry's Tools` (Project-Node)
6. Bekannte Tools bekommen spezifische Edges (READS, SCANS, IMPLEMENTS)
7. Cross-referenziert gegen Second-Brain-Notes (REFERENCES)

## Spezifische Edges pro Tool

| Tool | Edge | Ziel |
|------|------|------|
| `graph_query.py` | READS | `brain/export.json` |
| `deck_inventory.py` | SCANS | `deck-references/` Ordner |
| `memory.py` | IMPLEMENTS | Memory Vault Project |

Diese werden via Namens-Matching in `seed_second_brain.py` gesetzt:

```python
if fname == "graph_query.py":
    # Findet export.json im Graph
    for nid, ndata in G.nodes(data=True):
        if ndata.get("name", "").endswith("export.json"):
            G.add_edge(node_id, nid, type="READS")
```

## Neue Tools hinzufügen

Einfach die `.py` Datei in `mem0/` oder `scripts/` ablegen, dann:

```bash
python /d/jerrys-brain/scripts/seed_second_brain.py
python /d/jerrys-brain/scripts/rebuild_brain.py
```

Das Tool wird automatisch erkannt, kategorisiert und in den Graphen eingetragen. Optional: `TOOL_DESCRIPTIONS`-Dict in `seed_second_brain.py` erweitern für bessere Beschreibung.

## Query im Graph

```bash
graph_query "Welche Tools habe ich?"
graph_query "Was macht das Deck Inventory?"
graph_query "Welche Tools sind in mem0?"
graph_query "Was ist mit Jerry's Tools verbunden?"
```
