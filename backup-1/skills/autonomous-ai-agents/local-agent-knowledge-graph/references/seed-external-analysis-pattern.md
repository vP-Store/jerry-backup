# External Analysis Seed Pattern

How to take external research, market analysis, or Grok-generated documents and
seed them into Jerry's Brain graph as first-class knowledge.

## Trigger

Any external analysis arrives: Grok drops a file in Drive, a market report is
downloaded, research is found via web search, the user says "speicher das".

## When to Run

Whenever Scott says "speicher" / "speichere" — this means:
1. Hermes Memory (memory tool)
2. Jerry's Brain (copy file to `material/`)
3. Knowledge Graph (nodes + edges via seed script + rebuild)

## Step-by-Step

### 1. Copy the Source File

```bash
mkdir -p /d/jerrys-brain/material/market-research
cp "/path/to/source.xlsx" "/d/jerrys-brain/material/market-research/"
```

Always create a subdirectory matching the content type under `material/`.

### 2. Create a Seed Script

Follow the pattern in `D:\jerrys-brain\scripts\seed_grok_analysis.py`:

```python
import networkx as nx
import json, os

BRAIN_DIR = r"D:\jerrys-brain\brain"
EXPORT_FILE = os.path.join(BRAIN_DIR, "export.json")
GRAPHML_FILE = os.path.join(BRAIN_DIR, "brain.graphml")

# Load existing graph (idempotent — adds to what's there)
G = nx.MultiDiGraph()
if os.path.exists(GRAPHML_FILE):
    G = nx.read_graphml(GRAPHML_FILE)

def add_node(nid, ntype, **attrs):
    if not G.has_node(nid):
        attrs["type"] = ntype
        G.add_node(nid, **attrs)
        return True, "neu"
    return False, "existiert"

def add_edge(frm, to, etype, **attrs):
    attrs["type"] = etype
    G.add_edge(frm, to, **attrs)
```

### 3. Node Types for External Analysis

| Type | Node ID Prefix | Group | Use Case |
|------|---------------|-------|----------|
| **Project** (Hub) | `grok_*` | `Project` | Central analysis hub, linked to `material_vault` via `LIVES_IN` |
| **File** | `file_grok_*` | `File` | The actual file reference with path, size, mimeType |
| **Concept** (Category) | `cat_*` | `Concept` | Top-level categories from the analysis (e.g. `cat_oracle_cards`) |
| **Concept** (Detail) | `cat_detailed_*` | `Concept` | Sub-details linked to their parent via `DETAILS` edge |
| **Concept** (Strategy) | `grok_strategy` | `Concept` | Actionable strategy/playbook extracted from the analysis |

### 4. Standard Edge Types

| Edge | From | To | Meaning |
|------|------|----|---------|
| `BELONGS_TO` | File/Concept | Project Hub | Ownership |
| `DETAILS` | Detail Concept | Parent Concept | Elaboration |
| `RELATED_TO` | Concept | Deck/Concept | Thematic link |
| `LIVES_IN` | Project Hub | `material_vault` | Location in Jerry's Home |

### 5. Connect to Existing Decks

After adding category nodes, link them to relevant existing decks:

```python
existing_decks = [n for n, d in G.nodes(data=True) if d.get("group") == "Deck"]
for deck in existing_decks:
    deck_name = G.nodes[deck].get("name", "").lower()
    if "oracle" in cat_name and any(kw in deck_name for kw in ["oracle", "card"]):
        add_edge(deck, category_node_id, "RELATED_TO", label="RELATED_TO")
```

### 6. Link to Material Vault

```python
material_vault_nodes = [n for n in G.nodes() if n.startswith("material_vault")]
if material_vault_nodes:
    add_edge("grok_market_research", material_vault_nodes[0], "LIVES_IN",
        label="LIVES_IN", color="#ba68c8")
```

### 7. Save & Rebuild

```bash
# Run the seed script
/c/Users/kevin/AppData/Local/hermes/hermes-agent/venv/Scripts/python "D:/jerrys-brain/scripts/seed_grok_analysis.py"

# Rebuild brain.html
/c/Users/kevin/AppData/Local/hermes/hermes-agent/venv/Scripts/python "D:/jerrys-brain/scripts/rebuild_brain.py"

# Verify
curl -s -o /dev/null -w "%{http_code}" http://localhost:5000/brain.html
curl -s http://localhost:5000/brain.html | grep -c "new_node_id"
```

## Result

The analysis becomes searchable in the graph — click the Project node to see all
categories, click DETAILS edges to drill into specifics. The file itself lives
at `D:\jerrys-brain\material\market-research\` for direct access.

## Example: Grok Market Analysis (June 2026)

The `seed_grok_analysis.py` script added:
- 1 Project node: `grok_market_research` (📊 Grok Etsy Market Research)
- 1 File node: `file_grok_analysis_xlsx` (Spirituelle_Etsy_Produkte_Super_Details_2026.xlsx)
- 5 Top Category Concept nodes
- 8 Detail Category Concept nodes
- 1 Strategy Concept node
- 16 edges connecting everything

Total: 16 new nodes + 16 new edges (graph grew 373→389 Nodes, 1950→1966 Edges).
