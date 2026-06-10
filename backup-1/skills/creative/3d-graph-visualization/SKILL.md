---
name: 3d-graph-visualization
category: creative
description: >-
  ⚠️ DEPRECATED — prefer `graph-visualization` skill. This skill covers the
  older 3d-force-graph JS library approach which has known rendering bugs.
  The `graph-visualization` skill uses pure Three.js + Python pre-computed
  force layout, which is more reliable and gives full animation control.
  
  (Kept for reference — some working examples exist from before the bugs were discovered).

  Build interactive 3D force-directed graph visualizations from graph data.
  Converts networkx-format graph JSON (nodes + links arrays) into a
  standalone HTML using Three.js WebGL via the 3d-force-graph library.
  Includes auto-rotation, community-based coloring, node sizing by degree,
  particle effects, tooltip overlays, and interactive camera controls.
trigger:
  - "3d graph"
  - "3D visualization"
  - "force-directed graph"
  - "graphify 3d"
  - "interactive graph"
  - "network visualization"
  - "3d-force-graph"
---

# 3D Graph Visualization

Convert any graph dataset (networkx JSON format) into a standalone, self-contained 3D interactive HTML visualization using Three.js + WebGL.

## When to Use

- User asks for "3D graph", "animated graph", "cool network visualization"
- After running `graphify` (which produces `graph.json` in networkx JSON format)
- Any task: "make my knowledge graph interactive and 3D"
- You have nodes + links data and want a visually stunning browser-based render

## Workflow

### 1. Read the Graph Data

Graphify output follows this structure:

```python
with open('graph.json') as f:
    data = json.load(f)
# data keys: 'nodes', 'links', 'directed', 'multigraph', 'graph', 'hyperedges'
# nodes: [{id, label, community, file_type, repo, ...}]
# links: [{source, target, relation, weight, ...}]
```

Links use node `id` values directly for `source` and `target`.

### 2. Convert to 3d-force-graph Format

Build arrays of simplified node/link objects:

```python
# Nodes need: id, label, color (community-based), val (size = degree)
# Links need: source, target
```

Key conversion steps:
- **Colors**: Generate a palette via `colorsys.hls_to_rgb()` — divide hue by community count for distinct colors (91 communities → hue=index/91)
- **Node size**: Calculate degree from link counts, normalize to range 2–12
- **Node opacity**: 0.85 works well for dense graphs
- **Link source/target**: Pass through directly (they're already node IDs)

### 3. Build the HTML

**Important: Never use Python f-strings to build HTML with embedded JavaScript.** JS uses `${...}` for template literals and `{...}` for object braces, which collide with f-string syntax. Use string concatenation (list join) instead:

```python
# ✅ DO THIS
parts = []
parts.append('<script>')
parts.append('var D = ' + json.dumps(data, ensure_ascii=False) + ';')
parts.append('</script>')
html = ''.join(parts)
```

Use the `3d-force-graph` library from **jsDelivr CDN only** (see Pitfalls).

Template structure:
```html
<!DOCTYPE html>
<html>
<head>
  <title>🧠 Graph 3D</title>
  <style>/* dark theme, HUD, tooltip, controls */</style>
</head>
<body>
  <!-- HUD overlay, stats bar, controls, tooltip div -->
  <div id="graph-container"></div>
  <script src="https://cdn.jsdelivr.net/npm/3d-force-graph/dist/3d-force-graph.min.js"></script>
  <script>
    const graphData = {json_embedded_here};
    
    const Graph = ForceGraph3D()(document.getElementById('graph-container'))
      .graphData(graphData)
      .nodeColor(n => n.color)
      .nodeVal(n => n.val)
      .nodeLabel(n => n.label)
      .linkColor(() => 'rgba(255,255,255,0.08)')
      .linkDirectionalParticles(2)
      .linkDirectionalParticleWidth(2)
      .linkDirectionalParticleSpeed(0.008)
      .linkDirectionalParticleColor(() => '#667eea')
      .backgroundColor('#0a0a0f')
      .d3AlphaDecay(0.02)
      .d3VelocityDecay(0.3)
      .d3AlphaMin(0.001)
      .warmupTicks(200)
      .cooldownTicks(0);  // never stop, keeps gentle motion
    
    // Auto-rotation via onEngineTick
    let autoRotate = true;
    let rotateAngle = 0;
    Graph.onEngineTick(() => {
      if (autoRotate) {
        rotateAngle += 0.0025;
        const cam = Graph.cameraPosition();
        const radius = Math.sqrt(cam.x**2 + cam.y**2 + cam.z**2);
        Graph.cameraPosition({
          x: radius * Math.sin(rotateAngle),
          y: cam.y + Math.sin(rotateAngle * 0.5) * 0.3,
          z: radius * Math.cos(rotateAngle)
        });
      }
    });
    
    // Tooltip tracking
    const tooltip = document.getElementById('tooltip');
    document.addEventListener('mousemove', e => {
      tooltip.style.left = (e.clientX + 16) + 'px';
      tooltip.style.top = (e.clientY + 16) + 'px';
    });
    Graph.onNodeHover(node => {
      tooltip.classList.toggle('visible', !!node);
      if (node) tooltip.innerHTML = `<b>${node.label}</b><br><small>${node.file_type || ''} · Community ${node.community}</small>`;
    });
  </script>
</body>
</html>
```

### User Preferences (Scott/vp-store)

- **Animation style**: "Lebendig" — nodes + links should BOTH animate (pulsing, breathing, flowing particles). Static graphs look unfinished to Scott.
- **Link color**: Scott prefers **lila/purple** (`0xa855f7`) for the cosmic/neural aesthetic over default blue.
- **Link animation**: Should pulse fast (speed 1.5-2.5x), with **each link having its own rhythm** (random phase), and be **brighter** than the shared-material default (range 0.06-0.30 opacity).
- **Node motion**: Nodes should **float/drift** gently (orbital sine-wave motion), not just pulse in place. Links must follow the drifting nodes.
- **Spacing**: Nodes should have breathing room. Default spread of ±180 is too tight — use wider spread (±350-400) when Scott requests it.
- **Rotation**: Slower auto-rotate speed (~0.9) for a more contemplative feel.
- **Visual richness**: Starfield background, glow halos, particle effects on links — more is better. Scott enjoys the "wow factor" of complex visuals.
- **Interaction**: Click-to-focus on nodes is essential. Hover tooltips need to show name + community + connection count.

## 4. Features to Include

| Feature | Implementation |
|---------|---------------|
| **Auto-rotation** | `onEngineTick` manipulating camera position (smooth orbital motion with slight vertical bob) |
| **Node coloring** | Community-based via HSL palette (91 colors max looks good) |
| **Node sizing** | By degree (connection count), clamped 2–12 |
| **Particle effects** | `linkDirectionalParticles(2)` with colored trails |
| **Tooltips** | `onNodeHover` + mousemove tracking |
| **Click-to-focus** | `onNodeClick` → `Graph.cameraPosition()` with animate duration |
| **Warm/cool toggle** | Switch backgroundColor and particleColor between blue and orange |
| **Reset camera** | `Graph.cameraPosition({x:300,y:100,z:300}, {x:0,y:0,z:0}, 2000)` |
| **HUD overlay** | Fixed top bar with graph title + node/edge counts |
| **Stats bar** | Fixed bottom with rotation state + interaction hints |

### 5. Save Results

Save two copies:
1. Next to the existing graph output: `graphify-out/graph-3d.html`
2. In the user's web directory: `web/graph-3d.html`

## CRITICAL: CDN Pitfall

**UNPKG IS BROKEN for 3d-force-graph.** Do NOT use:
```
❌ https://unpkg.com/3d-force-graph@2        — serves WRONG file
❌ https://unpkg.com/3d-force-graph          — also broken
```

Always use **jsDelivr**:
```
✅ https://cdn.jsdelivr.net/npm/3d-force-graph/dist/3d-force-graph.min.js
```

The unpkg bug is documented at github.com/vasturiano/3d-force-graph/issues/704.
Without this fix, ForceGraph3D will be `undefined` and the canvas won't render
(only the HTML overlay/HUD appears).

## CRITICAL: 3d-force-graph Camera/Rendering Bugs

Even with the correct CDN (jsDelivr), 3d-force-graph has additional bugs:

1. **Engine-tick camera malfunction**: Setting camera via `onEngineTick` can cause the camera to jump to extreme positions (e.g., z=1774) instead of the intended orbit. The camera position math (`sin`/`cos` orbit) doesn't always produce the expected result.
2. **Warmup/force layout bugs**: Despite setting `warmupTicks(1000)` and `d3Force('charge').strength(-400)`, nodes may fail to spread beyond ~±100 units, clustering into a single visible dot.
3. **Undefined G.THREE**: The library bundles Three.js internally but does NOT expose `THREE` globally. `G.THREE` is `undefined`. Attempting `G.scene().add(...)` with ambient lights may fail silently.

### What works anyway
- Basic graph rendering (nodes + links visible as colored spheres and lines)
- hover/click events
- link directional particles
- d3-force simulation (within its limits)

### When to abandon 3d-force-graph

If any of the above bugs appear, **switch to pure Three.js** (see next section). The fallback produces more reliable results and gives full control over rendering, lighting, and animation.

## Pure Three.js Fallback (When 3d-force-graph Fails)

If 3d-force-graph has camera/rendering issues, use this approach:
- Pre-compute force layout in Python (200 iterations of simple repulsion/attraction)
- Render with pure Three.js + OrbitControls
- No external graph library dependency

### 1. Compute Force Layout in Python

Default parameters for ~1000 nodes spreading to ±180 units:

| Parameter | Value | Effect |
|-----------|-------|--------|
| Repulsion | 800 | Spreads nodes apart |
| Attraction | 0.08 | Pulls connected nodes together |
| Ideal edge length | 80 | Target distance for connected pairs |
| Center gravity | 0.01 | Keeps graph centered |
| Step size | 0.1 | Learning rate |
| Iterations | 200 | Enough for ~1000 nodes |
| Init radius | 150-250 | Random sphere |
| Final scale | 180/max_extent | Viewport fit |

**Wider spread** (when user says "weiter auseinander" or wants breathing room):
- Repulsion: 2000, Attraction: 0.05, Edge length: 140
- Center gravity: 0.005, Step: 0.15, Iterations: 250
- Init radius: 300-500, Final scale: 380/max_extent
- Camera: `(450, 180, 350)`, node size: 5

```python
import numpy as np, math, random

# Initialize random positions on a sphere (radius 150-250)
pos = {}
for node in nodes:
    theta = random.random() * 2 * math.pi
    phi = math.acos(2 * random.random() - 1)
    r = 150 + random.random() * 100
    pos[node['id']] = np.array([r*math.sin(phi)*math.cos(theta),
                                 r*math.sin(phi)*math.sin(theta),
                                 r*math.cos(phi)])

# Build adjacency
adj = {node['id']: [] for node in nodes}
for l in links:
    adj[l['source']].append(l['target'])
    adj[l['target']].append(l['source'])

# Force layout: 200 iterations
for iteration in range(200):
    forces = {nid: np.zeros(3) for nid in pos}
    ids = list(pos.keys())
    # Repulsion (sample if >500 nodes)
    for i in range(min(500, len(ids))):
        for j in range(i+1, min(500, len(ids))):
            a, b = ids[i], ids[j]
            diff = pos[a] - pos[b]
            dist = max(np.linalg.norm(diff), 1)
            force = diff / (dist * dist) * 800
            forces[a] += force
            forces[b] -= force
    # Attraction along edges
    for l in links:
        if l['source'] in pos and l['target'] in pos:
            diff = pos[l['target']] - pos[l['source']]
            dist = np.linalg.norm(diff)
            if dist > 0.1:
                force = diff / dist * (dist - 80) * 0.08
                forces[l['source']] += force
                forces[l['target']] -= force
    # Center gravity
    for nid in pos:
        forces[nid] -= pos[nid] * 0.01
    # Apply + cool down
    for nid in pos:
        pos[nid] += forces[nid] * 0.1

# Scale to fit in view
max_extent = max(np.max(np.abs(pos[nid])) for nid in pos)
scale = 180 / max_extent
for nid in pos:
    pos[nid] *= scale
```

### 2. Node Data with Embedded Positions

```python
fn_out = []
for n in nodes:
    p = pos.get(n['id'], [0, 0, 0])
    fn_out.append({
        'id': n['id'], 'n': n.get('label', n['id'])[:30],
        'c': community, 'cl': community_color,
        't': n.get('file_type', ''),
        'x': round(float(p[0]), 1), 'y': round(float(p[1]), 1), 'z': round(float(p[2]), 1)
    })
```

### 3. Three.js CDN Setup

Use `THREE.js r128` from CDN with `OrbitControls`:

```html
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
```

Key setup:
```javascript
var scene = new THREE.Scene();
scene.background = new THREE.Color(0x06061a);
var camera = new THREE.PerspectiveCamera(55, w/h, 0.1, 3000);
camera.position.set(250, 100, 200);
var renderer = new THREE.WebGLRenderer({antialias:true});

var controls = new THREE.OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.autoRotate = true;
controls.autoRotateSpeed = 2.5;
controls.target.set(0, 0, 0);
```

### 4. Node Meshes with Glow Halos

```javascript
var col = new THREE.Color(n.cl);
var mat = new THREE.MeshPhongMaterial({
    color: col, emissive: col, emissiveIntensity: 0.15,
    shininess: 40, transparent: true, opacity: 0.85
});
var mesh = new THREE.Mesh(new THREE.SphereGeometry(size, 12, 12), mat);
mesh.position.set(n.x, n.y, n.z);
mesh.userData = {name: n.n, community: n.c};

// Glow halo
var gMat = new THREE.MeshBasicMaterial({color:col, transparent:true, opacity:0.08, depthWrite:false});
var glow = new THREE.Mesh(new THREE.SphereGeometry(size*1.8, 12, 12), gMat);
mesh.add(glow);
```

### 5. Links as Lines

```javascript
var linkMat = new THREE.LineBasicMaterial({color:0x667eea, transparent:true, opacity:0.06});
E.forEach(function(l) {
    var s = nodeMap[l.s], t = nodeMap[l.t];
    if(s && t) {
        var g = new THREE.BufferGeometry();
        var pts = new Float32Array([s.position.x,s.position.y,s.position.z,
                                    t.position.x,t.position.y,t.position.z]);
        g.setAttribute('position', new THREE.BufferAttribute(pts, 3));
        linkGroup.add(new THREE.Line(g, linkMat));
    }
});
```

### 6. Visual Effects

**Starfield background:**
```javascript
var sg = new THREE.BufferGeometry();
var sp = new Float32Array(1500*3);
for(var i=0; i<1500; i++) {
    var r = 500+Math.random()*600, th=Math.random()*6.28, ph=Math.acos(2*Math.random()-1);
    sp[i*3]=r*Math.sin(ph)*Math.cos(th);
    sp[i*3+1]=r*Math.sin(ph)*Math.sin(th);
    sp[i*3+2]=r*Math.cos(ph);
}
sg.setAttribute('position', new THREE.BufferAttribute(sp,3));
scene.add(new THREE.Points(sg, new THREE.PointsMaterial({
    color:0xffffff, size:0.6, transparent:true, opacity:0.4,
    blending:THREE.AdditiveBlending, depthWrite:false
})));
```

**Node pulsing (breathing animation):**
```javascript
var pulseTime = 0;
function animate() {
    requestAnimationFrame(animate);
    pulseTime += 0.02;
    var f = 1 + Math.sin(pulseTime) * 0.04;
    nodeGroup.children.forEach(function(m) { m.scale.set(f, f, f); });
    controls.update();
    renderer.render(scene, camera);
}
```

**Link pulsing (phase-offset opacity oscillation):**
Links share a single `LineBasicMaterial` instance, so changing `opacity` animates all edges simultaneously. Use a different phase offset (`+ 1.5`) so links pulse slightly after nodes for a wave-like feel:

```javascript
// In the animate() function, alongside node pulsing:
linkMat.opacity = 0.03 + Math.sin(pulseTime * 0.7 + 1.5) * 0.08 + 0.08;
// Range: 0.03 (dim) to 0.19 (bright), period slower than node pulse
```

**For per-link individual rhythms** (asynchronous, brighter, faster, each link with random phase + speed), see `references/pure-threejs-fallback.md` § Per-Link Materials.

**For node orbital floating** (nodes gently drifting around their original positions), see `references/pure-threejs-fallback.md` § Node Orbital Floating. Requires link geometry updates (same section) to keep connections following the drifting nodes.

**Color customization for links:** Users often request specific colors. Common choices:
- Lila/Purple: `0xa855f7` (Scott's preference — matches the cosmic/neural theme)
- Default blue: `0x667eea`
- Warm orange: `0xff6b35`

**Click + hover via Raycaster:**
```javascript
var raycaster = new THREE.Raycaster();
var mouse = new THREE.Vector2();
renderer.domElement.addEventListener('mousemove', function(e) {
    mouse.x = ((e.clientX-rect.left)/rect.width)*2-1;
    mouse.y = -((e.clientY-rect.top)/rect.height)*2+1;
    raycaster.setFromCamera(mouse, camera);
    var hits = raycaster.intersectObjects(nodeGroup.children);
    // Show tooltip, highlight on hover
});
renderer.domElement.addEventListener('click', function(e) {
    raycaster.setFromCamera(mouse, camera);
    var hits = raycaster.intersectObjects(nodeGroup.children);
    if(hits.length > 0) {
        var pos = hits[0].object.position;
        camera.position.set(pos.x*ratio, pos.y*ratio, pos.z*ratio);
        controls.target.copy(pos);
    }
});
```

### 7. Advantages over 3d-force-graph

| Aspect | 3d-force-graph | Pure Three.js |
|--------|---------------|---------------|
| Camera bugs | Known (jump to extreme z) | None (OrbitControls) |
| Force layout | Built-in, unreliable >500 nodes | Pre-computed in Python |
| THREE access | `G.THREE` undefined | Full global THREE |
| Custom meshes | Limited via `nodeThreeObject` | Total control |
| Auto-rotate | Manual engineTick math | Built-in |

## Embedding Data Size

- Graph JSON up to ~1.1 MB can be embedded directly as a JS object literal
- For larger graphs (>2 MB), consider loading via `fetch()` from a separate file
- 1,136 nodes + 1,334 edges ≈ 520 KB HTML file (JSON ≈ 1.1 MB raw, compressed in HTML)

## Community Color Palette

For N communities, generate colors via:

```python
import colorsys
def generate_palette(n):
    colors = []
    for i in range(n):
        hue = i / n
        sat = 0.75 + 0.25 * (i % 3 / 3)
        light = 0.55 + 0.15 * (i % 5 / 5)
        r, g, b = colorsys.hls_to_rgb(hue, light, sat)
        colors.append(f'#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}')
    return colors
```

## Verification

Open the HTML file in a browser. Check:
- [ ] Canvas renders (WebGL active)
- [ ] Nodes visible and colored by community
- [ ] Auto-rotation smooth (not jerky)
- [ ] Hover shows tooltip with label + metadata
- [ ] Click zooms to node
- [ ] Buttons toggle rotation/reset/warm-mode
- [ ] Particle trails visible on edges
