---
name: graph-visualization
description: Build interactive 3D graph visualizations from node-edge data — force layout in Python, render with Three.js, animate with multiple effect layers.
---

# Interactive 3D Graph Visualization

Build stunning, animated 3D network graphs from node-edge JSON data. Standalone HTML — no server needed, just double-click.

## Architecture

```
graph.json (nodes + links)
    │
    ▼
Python Force Layout ──► positions (x,y,z per node)
    │                         │
    │  300 iterations         │
    │  random pair repulsion  │
    │  edge spring attraction │
    │  center push-out        │
    │                         │
    ▼                         ▼
  Three.js HTML ◄──── embedded JSON in <script>
    │
    ├── Scene: dark bg, stars, directional lights
    ├── Nodes: MeshPhongMaterial spheres + glow halos
    ├── Links: LineBasicMaterial, one per edge
    └── Animations: orbit, pulse, shimmer, auto-rotate
```

## Layout Strategies

### Strategy A: Force-Directed (dense/interconnected graphs)

**Key parameters** for well-spaced graphs (prevent center crowding):

```python
# Initial positions on wide sphere
pos[node] = random_on_sphere(radius=400-600)

# Per iteration (300x):
# 1. Repulsion: 3000 RANDOM pairs (not first N!)
#    -> force = diff/dist * 300/(1 + dist*0.01)
# 2. Attraction along edges (rest length ~180)
#    -> force = diff/dist * (dist - 180) * 0.03
# 3. Anti-gravity: push nodes <200 from center outward
#    -> force += pos/dist * 3.0 * (1 - dist/200)
# 4. Damping: 0.3 * (1 - iter/400)
```

**Critical**: random-pair repulsion covers ALL nodes — using `range(min(500, N))` only processes first N and creates lopsided layout.

### Strategy B: Community-Based (clear separation, Scott's preference)

For graphs with community metadata, place each community in its own region:

```python
# 1. Place community centers on a Fibonacci sphere
golden_angle = math.pi * (3 - math.sqrt(5))
for i, comm in enumerate(sorted(communities)):
    theta = golden_angle * i
    phi = math.acos(1 - 2 * (i + 0.5) / n_comms)
    radius = 500 + len(comm_members) * 2  # bigger = further out
    centers[comm] = (radius * sin(phi)*cos(theta), ...)

# 2. Place nodes within each community's region (small sphere)
for member in community:
    r = random**0.5 * (60 + len(community) * 1.2)  # uniform in sphere
    pos[member] = center + (r*sin(phi)*cos(theta), ...)

# 3. Optional: push apart cross-community nodes that overlap (< 40 units)
# Only check DIFFERENT communities (same-community nodes stay close)
```

Result: 91 communities clearly separated, each as a tight cluster. Spread ~1400-1900 units depending on scale factor. Much cleaner visual than force-directed for highly-connected graphs.

## Three.js HTML

### Libraries (CDN)
```html
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
```

### Avoid: `3d-force-graph` library
Known bugs:
- unpkg.com serves wrong file (issue #704) — use `cdn.jsdelivr.net` instead if trying
- Camera position bugs (z=1774 instead of z=200)
- Nodes cluster at origin despite warmupTicks
- Rendering fails silently (canvas but no visible graph)
- **Solution**: Skip it entirely. Use pure Three.js.

### Scene Setup
- `PerspectiveCamera(55, ...)` with `OrbitControls`
- `controls.autoRotate = true` with `autoRotateSpeed` (default 0.9-1.5)
- Ambient + directional lights for depth
- Starfield: `THREE.Points` on sphere radius 800-1600

### Nodes
- `MeshPhongMaterial` with emissive color for glow
- Add glow halo: `MeshBasicMaterial` transparent child sphere at 1.8x size
- Store `ox, oy, oz` (orig pos) + `phase, amp` in `userData` for orbit animation

### Links (Edges)
- Each link gets its OWN `LineBasicMaterial` instance (for individual colors/phases)
- Color = target node's community color (visual flow — shows which community data flows to)
- Store `phase, speed, baseColor` in material's `userData`
- Store `linkData` array (`[{s: sourceId, t: targetId}, ...]`) for geometry updates when nodes orbit
- Each link gets random `phase: Math.random() * PI * 2` and `speed: 1.5 + Math.random() * 1.0` for organic async effect

### Link Geometry Update (required when nodes orbit)
Since nodes move in their orbit animation, link line endpoints must follow:

```js
// Each frame, after updating node positions:
linkGroup.children.forEach(function(line, i) {
    var d = linkData[i];
    var s = nodeMap[d.s], t = nodeMap[d.t];
    var pos = line.geometry.attributes.position.array;
    pos[0]=s.position.x; pos[1]=s.position.y; pos[2]=s.position.z;
    pos[3]=t.position.x; pos[4]=t.position.y; pos[5]=t.position.z;
    line.geometry.attributes.position.needsUpdate = true;
});
```

Without this, links will point at the static initial positions while nodes drift away.

## Animation Layers (all in `requestAnimationFrame` loop)

| Layer | Implementation | Speed |
|-------|---------------|-------|
| **Node Pulse** | `mesh.scale.set(f,f,f)` where `f=1+sin(t)*0.04` | 0.035/frame |
| **Node Orbit** | `pos = orig + sin(t*0.3 + phase) * amp` (1.5-4.0 units) | 0.3x base |
| **Link Opacity** | `0.06 + sin(t*speed + phase) * 0.12 + 0.12` | **1.5-2.5x random per link** |
| **Link Color** | `baseColor * (0.7 + sin(t*0.5*speed + phase+1) * 0.3)` | 0.5x speed |
| **Camera Orbit** | `OrbitControls.autoRotate` | 0.9 speed (slower for wider graphs) |
| **Stars** | Static (background depth) | — |

### Position Shuffling (for organic/mixed look)

When the user finds community-clustered layouts too "organized" and wants a wilder look, **shuffle the position assignment**:

```python
positions = [(n['x'], n['y'], n['z']) for n in nodes]
random.shuffle(positions)
for i, n in enumerate(nodes):
    n['x'], n['y'], n['z'] = positions[i]
```

This preserves the good spread (~1900 units) but assigns positions randomly across nodes. Result: same total distribution, completely mixed communities — Scott's phrase was "das sieht viel cooler aus".

### Hover + Click Interactions

```js
// Hover: boost emissive for glow highlight
.onNodeHover((node) => {
    if (node) {
        node.__threeObj.material.emissiveIntensity = 0.5;  // was 0.15
    } else {
        if (hovered) hovered.material.emissiveIntensity = 0.15;
    }
})

// Click: camera flies to node
.onNodeClick((node) => {
    const dist = 100;
    const ratio = 1 + dist / Math.hypot(node.x, node.y, node.z);
    G.cameraPosition(
        { x: node.x * ratio, y: node.y * ratio, z: node.z * ratio },
        node, 1200  // 1200ms animation
    );
})
```

### "Lebendig/Statisch" Toggle

Click on empty space toggles ALL animation layers on/off:

```js
document.body.addEventListener('click', function(e) {
    if (e.target === renderer.domElement || e.target === document.body) {
        pulsing = !pulsing;
        document.getElementById('rs').textContent = pulsing ? 'LEBENDIG' : 'STATISCH';
    }
});
```

### Camera Distance Formula

For graph with total spread `W`, set camera distance for optimal view:

```
d = W / (2 * tan(FOV/2))
// With FOV=55°, tan(27.5°) ≈ 0.52:
d ≈ W / 1.04 ≈ W * 0.96
```

Example: spread ~1900 → camera at ~1800 units distance.

### Creating a .bat Launcher

Since the output is a standalone HTML file (no server needed), create a `.bat` for desktop access:

```bat
@echo off
start "" "D:\path\to\graph-3d.html"
```

Place one next to the HTML and one on the desktop for quick launch.

### Key Detail: Per-Link Individual Timing
Links must NOT pulse in unison. Give each link material its own random phase and speed multiplier:

```js
mat.userData = {
    phase: Math.random() * Math.PI * 2,       // 0..2PI
    speed: 1.5 + Math.random() * 1.0,         // 1.5..2.5
    baseColor: new THREE.Color(targetNodeColor)
};

// In animation loop:
mat.opacity = 0.06 + Math.sin(pulseTime * u.speed + u.phase) * 0.12 + 0.12;
// Color shimmer slightly offset from opacity:
var bright = 0.7 + Math.sin(pulseTime * u.speed * 0.5 + u.phase + 1.0) * 0.3;
mat.color.copy(u.baseColor).multiplyScalar(bright);
```

Link position update each frame — `line.geometry.attributes.position.needsUpdate = true`.

## Reference Files
- `references/community-layout.md` — Fibonacci sphere layout algorithm, cross-community overlap resolution, comparison with force-directed
- `references/cdn-pitfalls.md` — CDN bugs, library selection rationale, verified working URLs

## User Preferences (Scott)
- Lila/purple color palette preferred (`#a855f7`)
- Links in target-node colors, not uniform
- Wide spacing — hates dense/crowded center
- Slow rotation, fast link pulse
- Individual phases per element (organic feel)
- Multiple animation layers running simultaneously = "lebendig"

## Overlapping Skills

This skill overlaps with `3d-graph-visualization` (which uses the JS `3d-force-graph` library). **Prefer this skill** — the JS library has known bugs (unpkg CDN serving wrong file #704, camera positioning issues, silent rendering failures). Pure Three.js + Python layout is more reliable and gives full control over animation.

## File Output
- Single standalone `.html` file with embedded JSON data
- No `file://` restrictions — CDN resources load via HTTPS
- Output to `web/` directory for quick access
