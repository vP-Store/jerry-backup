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

| Layer | Implementation | Speed | Scott's "lebendig" target |
|-------|---------------|-------|--------------------------|
| **Node Pulse** | `mesh.scale.set(f,f,f)` where `f=1+sin(t)*0.04` | 0.035/frame | ±8% (`0.08`) |
| **Node Orbit** (basic) | `pos = orig + sin(t*0.3 + phase) * amp` | 0.3x base | — |
| **Node Orbit** (compound) | Two sine waves per axis + rotation + glow pulse + emissive shimmer | 0.045/frame | ✅ |
| **Link Opacity** | `0.06 + sin(t*speed + phase) * 0.12 + 0.12` | **1.5-2.5x random per link** | Same |
| **Link Color** | `baseColor * (0.7 + sin(t*0.5*speed + phase+1) * 0.3)` | 0.5x speed | Same |
| **Camera Orbit** | `OrbitControls.autoRotate` | 0.9 speed (slower for wider graphs) | 0.9 |
| **Stars** | Static (background depth) | — | Remove on request |

### Position Shuffling (for organic/mixed look)

When the user finds community-clustered layouts too "organized" and wants a wilder look, **shuffle the position assignment**:

```python
positions = [(n['x'], n['y'], n['z']) for n in nodes]
random.shuffle(positions)
for i, n in enumerate(nodes):
    n['x'], n['y'], n['z'] = positions[i]
```

This preserves the good spread (~1900 units) but assigns positions randomly across nodes. Result: same total distribution, completely mixed communities — Scott's phrase was "das sieht viel cooler aus".

### Strategy D: Position Shuffling (mixed/organic look)

When the user finds organized layouts too "clean" and wants a messier look:

```python
positions = [(n['x'], n['y'], n['z']) for n in nodes]
random.shuffle(positions)
for i, n in enumerate(nodes):
    n['x'], n['y'], n['z'] = positions[i]
```

This preserves the good spread but assigns positions randomly across nodes. Creates the same spatial distribution but with communities thoroughly mixed — Scott's reaction: "das sieht viel cooler aus".

Apply this AFTER any force-directed or community-based layout. Works best when the user has already approved the total spread distance.

## Cache Busting

### Problem: Browser caches old HTML

When serving via Python HTTP server (`serve.py` on port 5000), the browser aggressively caches HTML pages. Even after editing, the old version shows. F5 may not help in `--app` mode.

### Solution A: Meta tags in HTML (in-page)

```html
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
<meta http-equiv="Pragma" content="no-cache">
<meta http-equiv="Expires" content="0">
```

Add to `<head>` of any served HTML. Works for subsequent loads but doesn't force-refresh the cached version.

### Solution B: Cache-busting query param in URL

```bat
start "" msedge --app="http://localhost:5000/brain.html?v=%random%" --no-first-run
```

`%random%` is a unique Windows batch variable on each launch. This forces the browser to treat each load as a new page, bypassing cache entirely. Works even for aggressively cached content.

Combine both solutions for bulletproof results.

### Strategy C: Simple Scale (quick spread multiplier)

When user just wants nodes "weiter auseinander" without re-running the slow force layout:

```python
# Multiply ALL positions by a factor
factor = 2.0  # or 1.5, 3.0 etc
for n in fn_out:
    n['x'] = round(n['x'] * factor, 1)
    n['y'] = round(n['y'] * factor, 1)
    n['z'] = round(n['z'] * factor, 1)
# Also scale camera proportionally
camera.position.set(orig_x * factor, orig_y * factor, orig_z * factor)
```

This works because the force layout already computed relative positions — scaling just adds breathing room. Scott's request for "3x" meant scaling the original ~700-spread to ~2100.

### Advanced Node Animation (compound motion — "lebendig")

For truly alive-looking nodes, use **compound sine waves** on each axis plus rotation and layer animation:

```js
// In userData (per node):
mesh.userData = {
    ox, oy, oz,                          // original position
    phase: Math.random() * Math.PI * 2,  // 0..2PI
    amp: 12 + Math.random() * 18,        // 12..30 units (big!)
    speed: 0.4 + Math.random() * 0.6     // 0.4..1.0 — unique tempo per node
};

// Per frame (inside animate loop):
var t = pulseTime * u.speed;
var s = Math.sin, c = Math.cos;

// COMPOUND position: two sine waves per axis = organic figure-8 paths
m.position.x = u.ox
    + s(t * 1.3 + u.phase) * u.amp * 0.9
    + s(t * 2.7 + u.phase * 0.5 + 1.0) * u.amp * 0.4;
m.position.y = u.oy
    + s(t * 0.9 + u.phase * 0.7 + 1.2) * u.amp * 0.8
    + s(t * 1.8 + u.phase * 1.4 + 2.3) * u.amp * 0.35;
m.position.z = u.oz
    + s(t * 0.7 + u.phase * 1.3 + 2.5) * u.amp * 1.0
    + s(t * 2.1 + u.phase * 0.3 + 0.5) * u.amp * 0.45;

// 3-AXIS rotation
m.rotation.x = s(t * 0.8 + u.phase) * 0.3;
m.rotation.y = c(t * 0.6 + u.phase * 0.9) * 0.3;
m.rotation.z = s(t * 0.4 + u.phase * 1.2 + 1.0) * 0.15;

// GLOW halo pulse (child mesh)
if (m.children[0]) {
    var g = m.children[0];
    g.material.opacity = 0.04 + s(pulseTime * 1.2 + u.phase) * 0.1;
    g.scale.set(f * 1.3, f * 1.3, f * 1.3);  // breathe with node + extra
}

// COLOR shimmer & emissive pulse
var bright = 0.7 + s(pulseTime * 0.6 + u.phase * 1.1) * 0.15;
m.material.emissiveIntensity = 0.1 + s(pulseTime * 0.9 + u.phase) * 0.08;
m.material.opacity = 0.75 + s(pulseTime * 0.5 + u.phase * 0.8) * 0.1;
```

**Tuning tips (Scott-tested)**:
- Each animation layer has a different frequency multiplier (0.5x to 1.3x) so they drift relative to each other
- `pulseTime` increment: 0.045/frame (slightly faster than default 0.035)
- Scale pulse `f = 1 + sin(pulseTime) * 0.08` (±8% size)
- Combine with per-link async pulsing (individual phase + speed) for maximum organic feel
- When the user says "mehr" after you've already made it lively, the biggest lever is **compound motion** (second sine wave) — it changes the qualitative feel from "bobbing" to "dancing"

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
        // If HUD/indicator exists:
        // document.getElementById('rs').textContent = pulsing ? 'LEBENDIG' : 'STATISCH';
    }
});
```

**Note**: If you remove the HUD overlay (title, stats bar), also remove the `document.getElementById('rs')` reference or it causes a silent JS error. The final Jerry 3D build has no HUD, so the toggle handler was removed entirely.

### Camera Distance Formula

For graph with total spread `W`, set camera distance for optimal view:

```
d = W / (2 * tan(FOV/2))
// With FOV=55°, tan(27.5°) ≈ 0.52:
d ≈ W / 1.04 ≈ W * 0.96
```

Example: spread ~1900 → camera at ~1800 units distance.

### Creating a .bat Launcher

Since the output is a standalone HTML file (no server needed), create a `.bat` for desktop access.

**Simple version** (opens in default browser with full chrome/tabs/address bar):
```bat
@echo off
start "" "D:\path\to\graph-3d.html"
```

**Frameless version** (opens in Edge app mode — no address bar, no tabs, clean fullscreen):
```bat
@echo off
title My Graph
start "" msedge --app="file:///D:/path/to/graph-3d.html" --no-first-run --no-default-browser-check
```

The `--app=` flag creates an app-style frameless window that hides all browser chrome. Works with Chrome too (`chrome --app="..."`). Place one .bat next to the HTML and one on the desktop for quick launch.

### Combined Launcher: Server + Two Windows

When you need a Python HTTP server AND two graph windows (e.g., brain.html on server + standalone 3D graph):

```bat
@echo off
title My Graphs

cd /d D:\path\to\web

:: Kill old server
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5000') do taskkill /f /pid %%a >nul 2>&1

:: Start server
start /min pythonw serve.py

:: Wait for server
:wait
timeout /t 2 /nobreak >nul
curl -s -o nul http://localhost:5000/graph-a.html && goto :open
goto :wait

:open
:: Window 1 (served, cache-busted)
start "" msedge --app="http://localhost:5000/brain.html?v=%random%" --no-first-run

:: Window 2 (standalone, cache-busted)
start "" msedge --app="file:///D:/path/to/graph-3d.html?v=%random%" --no-first-run
exit
```

The `?v=%random%` cache-busting is critical — without it, `--app` mode aggressively caches and F5 won't help. `%random%` generates a unique number on every launch, forcing a fresh HTTP request.

### vis.js UI Strip (clean up brain.html)

When cleaning up a vis-network graph to match the pure-Three.js look:

1. **CSS**: Remove `#header`, `#sidebar`, `#search-box`, `.controls`, `.node-detail`, `.connection-item`, `.tag`, `#welcome` rules. Change `body { background }` to `#06061a`.

2. **HTML**: Keep only `<div id="mynetwork"></div>` in body. Remove all other divs, buttons, inputs.

3. **vis-network options**: Set **`navigationButtons: false`** in the `interaction` block. Without this, vis-network renders zoom/+ buttons internally (not in HTML DOM) that persist even after stripping all visible UI.

4. **Cache**: Add `<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">` to <head> AND use `?v=%random%` in the bat URL.

### "Mehr!" Tuning Levers (when user wants more life)

When Scott says "mach es lebendiger, es muss mehr", apply these levers in priority order:

| # | Lever | Effect | Starting | Step to |
|---|-------|--------|----------|---------|
| 1 | **Amplitude** | Orbit width | 5-13 units | **12-30** (3x) |
| 2 | **Compound motion** | Second sine wave per axis | Single wave | Double wave (figure-8 paths) |
| 3 | **Rotation** | Node spinning | None | **0.3 rad** on 3 axes |
| 4 | **Glow pulse** | Halo breathing | Static | 0.04±0.10 + scale pulse |
| 5 | **Emissive shimmer** | Core brightness variation | Static 0.15 | 0.1±0.08 |
| 6 | **Opacity pulse** | Node transparency fade | Static 0.85 | 0.75±0.10 |
| 7 | **Scale pulse** | Size breathing | ±6% (f=1±0.06) | **±8%** (f=1±0.08) |
| 8 | **pulseTime increment** | Overall animation speed | 0.035/frame | 0.045/frame |

Levers 1-5 together achieve the "richtig lebendig" effect. The biggest qualitative jump is #2 (compound motion) — it changes from "bobbing" to "dancing".

### No-HUD Cleanup (Scott's final preference)

Scott wants **zero on-screen chrome** — just the graph, nothing else. When he says "die Schrift soll auch weg":

1. Remove `<div id=h>...</div>` (title + stats) and `<div id=st>...</div>` (status bar) from body
2. Remove `#h`, `#h .t`, `#st` CSS rules from `<style>`
3. Remove the pulse toggle handler that references `document.getElementById('rs')` — it will error silently since `#rs` is gone
4. Keep `#tt` (tooltip) CSS and JS — hover info is still useful

**Toggle handler to remove**:
```js
document.body.addEventListener('click', function(e) {
    if (e.target === renderer.domElement || e.target === document.body) {
        pulsing = !pulsing;
        document.getElementById('rs').textContent = pulsing ? 'LEBENDIG' : 'STATISCH';
    }
});
```

### Starfield Removal

When user says "Weltraum Hintergrund entfernen", delete the starfield THREE.Points block (everything from the `// Stars` comment to the blank line before `// Build node meshes`).

### Iframe Split-View (two graphs in one window)

For showing two graphs side by side in a single frameless window:

1. Create an HTML splitter page
2. Serve BOTH HTML files from the same Python HTTP server
3. Use iframes with `allow="webgl"` attribute

```html
<!DOCTYPE html>
<html><body style="margin:0;display:flex;width:100vw;height:100vh">
<iframe src="http://localhost:5000/graph-a.html" style="width:50%;border:none" allow="webgl"></iframe>
<iframe src="http://localhost:5000/graph-b.html" style="width:50%;border:none" allow="webgl"></iframe>
</body></html>
```

Server + launcher bat:
```bat
cd /d D:\path\to\web
start /min pythonw serve.py
:wait
timeout /t 2 /nobreak >nul
curl -s -o nul http://localhost:5000/graph-a.html && goto :open
goto :wait
:open
start "" msedge --app="http://localhost:5000/combined.html" --no-first-run
```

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
- `references/frameless-launcher.md` — .bat file with `msedge --app=` for frameless window, cache-busting via `?v=%random%`, combined two-window launcher
- `references/jerry-brain-3d-params.md` — full parameter reference for Jerry's Brain 3D build
- `references/visjs-ui-strip.md` — stripping UI from vis-network graphs (header, sidebar, controls) to match pure-Three.js look

## User Preferences (Scott)
- Lila/purple color palette preferred (`#a855f7`)
- Links in target-node colors, not uniform
- Wide spacing — hates dense/crowded center
- Slow rotation, fast link pulse
- Individual phases per element (organic feel)
- Multiple animation layers running simultaneously = "lebendig"

## Pitfalls

### 0. Browser Console Verification (3D graph health check)

After opening `graph-3d.html` in a browser, always verify via console:

```js
// Data loaded?
typeof N !== 'undefined' ? N.length + ' nodes' : 'N undefined'
typeof E !== 'undefined' ? E.length + ' edges' : 'E undefined'

// Rendering active?
renderer.info.render.triangles + ' triangles'

// Node/Link meshes exist?
nodeGroup.children.length + ' meshes'
linkGroup.children.length + ' lines'

// Auto-rotation on?
controls.autoRotate  // should be true

// Animation running?
pulsing  // should be true
```

**Common patterns:**
- `0 triangles` → WebGL context failed (check CDN URLs, console for errors)
- `data loaded but blank canvas` → WebGL context issue (blocked by extension, GPU driver)
- `N undefined` → JSON embedding failed (check for syntax errors in the embedded data)
- The text snapshot will show "(empty page)" for any WebGL content — this is NORMAL.
  Do NOT trust the browser snapshot for WebGL graphs.

### 1. Closing-brace doubling with `patch`
When using the `patch` tool to replace a code block in an HTML file, if the old_string ends with a closing brace `});` and the new_string also has one, the patch tool appends rather than replaces — leaving `});\n});` which causes a JS syntax error.
**Fix**: Reread the file after patching and check for consecutive `});` or `}}}` sequences. Better: replace a larger unique context window that includes the line after the target block.

### 2. Headless browser snapshots show "(empty page)" for WebGL
The browser tool's text snapshot cannot capture WebGL content. The canvas will appear empty in the snapshot even when 500k+ triangles are rendering perfectly. Always verify via:
- `browser_console(expression='renderer.info.render.triangles')` to confirm rendering
- `browser_vision()` for actual visual (if API is available)
- Direct user testing

### 3. 3d-force-graph library vs pure Three.js
The `3d-force-graph` JS library has several unresolved issues:
- unpkg.com serving the wrong file (GitHub issue #704)
- Camera bugs: position jumps to unexpected locations (z=1774 instead of z=200)
- Nodes cluster at origin despite warmupTicks
- Silent failure: canvas exists, no visible graph
- **Always prefer pure Three.js** with Python-computed force layout for reliable results.

## Overlapping Skills

This skill overlaps with `3d-graph-visualization` (which uses the JS `3d-force-graph` library). **Prefer this skill** — the JS library has known bugs (unpkg CDN serving wrong file #704, camera positioning issues, silent rendering failures). Pure Three.js + Python layout is more reliable and gives full control over animation.

## File Output
- Single standalone `.html` file with embedded JSON data
- No `file://` restrictions — CDN resources load via HTTPS
- Output to `web/` directory for quick access
