# 3D Force-Directed Graph Visualization

Vollständiges HTML-Template für graphify's merged graph als 3D interaktive Visualisierung mit `3d-force-graph` (Three.js/WebGL).

## Quick Reference

**Ausgangsdaten:** `D:\jerrys-brain\graphify-merged\graphify-out\graph.json` (NetworkX JSON)
**Ziel:** `D:\jerrys-brain\graphify-merged\graphify-out\graph-3d.html`
**Kopie:** `D:\jerrys-brain\web\graph-3d.html`

## Datenformat

graphify's `graph.json` hat:
```python
{
  "directed": false,
  "multigraph": false,
  "nodes": [
    {"id": "scripts::brain", "label": "brain.py", "community": 47,
     "file_type": "code", "repo": "scripts", "local_id": "brain", ...}
  ],
  "links": [
    {"source": "scripts::brain", "target": "scripts::brain_brain",
     "relation": "contains", "weight": 1.0, ...}
  ]
}
```

**Wichtig:** source/target sind Strings (Node-IDs), kein Object-Format. `3d-force-graph` akzeptiert beide Formate.

## Vollständiger Build-Code (Python)

```python
import json, colorsys, os
from collections import Counter

# Daten laden
with open(r'D:\jerrys-brain\graphify-merged\graphify-out\graph.json') as f:
    data = json.load(f)

nodes = data['nodes']
links = data['links']

# Community-Farben generieren
def generate_palette(n):
    colors = []
    for i in range(n):
        hue = i / n
        sat = 0.75 + 0.25 * (i % 3 / 3)
        light = 0.55 + 0.15 * (i % 5 / 5)
        r, g, b = colorsys.hls_to_rgb(hue, light, sat)
        colors.append(f'#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}')
    return colors

community_colors = generate_palette(91)

# Nodes konvertieren
f_nodes = []
for n in nodes:
    comm = n.get('community', 0)
    f_nodes.append({
        'id': n['id'],
        'label': n.get('label', n['id']),
        'community': comm,
        'color': community_colors[comm % 91],
        'val': 3,
        'file_type': n.get('file_type', ''),
        'repo': n.get('repo', '')
    })

# Links konvertieren
f_links = []
for l in links:
    f_links.append({
        'source': l['source'],
        'target': l['target'],
        'relation': l.get('relation', ''),
        'weight': l.get('weight', 1)
    })

# Degree für Node-Grösse berechnen
deg = Counter()
for l in f_links:
    deg[l['source']] += 1
    deg[l['target']] += 1

max_deg = max(deg.values()) if deg else 1
for n in f_nodes:
    d = deg.get(n['id'], 1)
    n['val'] = 2 + (d / max_deg) * 10
```

## HTML-Template (JS + CSS)

Das HTML enthält vier Komponenten:

### 1. CSS Overlay (HUD + Stats + Tooltip + Controls)
```css
#hud      — Titel-Leiste oben (zentriert, transparent)
#stats    — Infos unten (Nodes/Edges/Controls-Hinweis)
#tooltip  — Floating-Tooltip folgt der Maus
#controls — Side-Buttons rechts (Auto-Rotate, Reset, Warm-Mode)
```

### 2. 3d-force-graph Konfiguration
```javascript
const Graph = ForceGraph3D()(container)
    .graphData(graphData)
    .nodeLabel(node => node.label)
    .nodeColor(node => node.color)
    .nodeVal(node => node.val)
    .nodeOpacity(0.85)
    .nodeResolution(12)
    .linkColor(() => 'rgba(255,255,255,0.08)')
    .linkWidth(0.8)
    .linkOpacity(0.25)
    .linkDirectionalParticles(2)
    .linkDirectionalParticleWidth(2)
    .linkDirectionalParticleSpeed(0.008)
    .linkDirectionalParticleColor(() => '#667eea')
    .backgroundColor('#0a0a0f')
    .d3AlphaDecay(0.02)
    .d3VelocityDecay(0.3)
    .d3AlphaMin(0.001)
    .warmupTicks(200)
    .cooldownTicks(0);   // ← NEVER stop simulating
```

### 3. Auto-Rotation
```javascript
let autoRotate = true;
let rotateAngle = 0;

Graph.onEngineTick(() => {
    if (autoRotate) {
        rotateAngle += 0.0025;
        const cam = Graph.cameraPosition();
        const radius = Math.sqrt(cam.x*cam.x + cam.y*cam.y + cam.z*cam.z);
        Graph.cameraPosition({
            x: radius * Math.sin(rotateAngle),
            y: cam.y + (Math.sin(rotateAngle * 0.5) * 0.3),  // leichter Y-Bounce
            z: radius * Math.cos(rotateAngle)
        });
    }
});
```

### 4. Interaktions-Buttons
- **Auto-Rotate Toggle:** `autoRotate = !autoRotate` + Button-Styling
- **Reset View:** `Graph.cameraPosition({x:300,y:100,z:300}, {x:0,y:0,z:0}, 2000)`
- **Warm Mode:** Tauscht `backgroundColor` + `linkColor` + `linkDirectionalParticleColor` auf orange/rot

## Performance-Hinweise

- ~1000-1500 Nodes laufen flüssig auf moderner Hardware mit WebGL
- `d3AlphaDecay: 0.02` hält die Simulation sanft aktiv aber nicht chaotisch
- `warmupTicks: 200` lässt den Graphen vor der ersten Anzeige einschwingen
- Bei >5000 Nodes: `nodeResolution` auf 6 reduzieren, `linkDirectionalParticles` auf 1

## Bekannte Einschränkungen

### ⚠️ KRITISCH: 3d-force-graph Rendering-Probleme (Juni 2026)

**Problem 1: unpkg.com CDN ist BROKEN** (GitHub Issue #704)
ForceGraph3D bleibt `undefined` — der Graph rendert nicht, nur das HTML-Overlay ist sichtbar.

**Fix:** IMMER jsDelivr statt unpkg verwenden:
```html
✅ <script src="https://cdn.jsdelivr.net/npm/3d-force-graph/dist/3d-force-graph.min.js"></script>
❌ <script src="https://unpkg.com/3d-force-graph@2"></script>  <!-- BROKEN -->
❌ <script src="https://unpkg.com/3d-force-graph"></script>     <!-- auch broken -->
```

**Problem 2: `G.THREE` ist undefined**
Die Bibliothek macht THREE nicht global. Für eigene Lights/Stars: separate Three.js-CDNs laden ODER auf Pure Three.js wechseln.

**Problem 3: `cameraPosition()` Bug im `onEngineTick`**
Beim Setzen der Kamera via `onEngineTick` springt die Position plötzlich auf extreme Werte (z.B. z=1773 statt z=180). Tritt nicht immer auf. Workaround: Pure Three.js + OrbitControls verwenden.

**Wenn diese Probleme auftreten → Pure Three.js Alternative verwenden** (siehe Haupt-SKILL.md Abschnitt "Alternative: Pure Three.js")

**`unpkg.com/3d-force-graph` liefert die falsche Datei aus** (GitHub Issue #704).
ForceGraph3D bleibt `undefined` — der Graph rendert nicht, nur das HTML-Overlay ist sichtbar.

**Fix:** IMMER jsDelivr statt unpkg verwenden:
```html
✅ <script src="https://cdn.jsdelivr.net/npm/3d-force-graph/dist/3d-force-graph.min.js"></script>
❌ <script src="https://unpkg.com/3d-force-graph@2"></script>  <!-- BROKEN -->
❌ <script src="https://unpkg.com/3d-force-graph"></script>     <!-- auch broken -->
```

- **Kein Labels immer sichtbar:** 3d-force-graph zeigt Labels nur bei Hover. Anders als vis.js
  gibt es kein Zoom-Level-basiertes Einblenden.
- **Embedding-Grösse:** Das Graph-Daten-JSON (~1.1 MB bei 1136 Nodes) wird direkt in die HTML
  eingebettet. Die resultierende Datei ist ~500 KB (komprimiert durch fehlende vis.js-Bibliothek).
