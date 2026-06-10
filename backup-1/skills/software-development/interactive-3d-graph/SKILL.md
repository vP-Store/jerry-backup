---
name: interactive-3d-graph
description: Build interactive 3D force-directed graphs with pure Three.js (no 3d-force-graph). Python force-layout, compound animation, frameless display, clean UI.
---

# Interactive 3D Graph Visualization (Three.js)

Build production-quality 3D graph visualizations without the `3d-force-graph` library (which has known CDN bugs — unpkg bug #704, serve via jsdelivr instead). Uses pure Three.js + OrbitControls + Python numpy force-layout.

## When to use

- User wants a "cool 3D graph" with animated nodes, colored links, frameless window
- Graph has 100–2000+ nodes with edge connections
- Need organic, alive-feeling animation (pulsing, floating, rotating, glowing)
- Want clean frameless display with zero UI chrome

## Pipeline

### 1. Compute positions in Python (force layout)

```python
import numpy as np, random, math, json

# Load graph data (networkx JSON format)
with open('graph.json') as f:
    data = json.load(f)

nodes, links = data['nodes'], data['links']

# Initial positions on sphere
pos = {}
for node in nodes:
    theta = random.random() * 2 * math.pi
    phi = math.acos(2 * random.random() - 1)
    r = 400 + random.random() * 200
    pos[node['id']] = np.array([...])

# Force layout iterations (300)
# - Repulsion: random pairs (3000 per iter)
# - Attraction: along edges, rest length ~180
# - Center push: push nodes near center outward
# - Damping: 0.3 * (1 - iter/400)
```

**Key params:** spread target ~400 units, 300 iterations, random pair sampling (not first-N).

### 2. Build HTML with embedded JSON data

Use `json.dumps(..., ensure_ascii=False)` — embed nodes + links directly in `<script>var N=...;var E=...;</script>`.

### 3. Three.js setup

```html
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
```

- Scene bg: `#06061a` (Scott's preferred dark)
- Camera: 55° FOV, positioned at ~spread*2 distance
- OrbitControls: `autoRotate=true`, `autoRotateSpeed=0.9`, `enableDamping=true`
- Lights: AmbientLight(`0x404070`) + 2x DirectionalLight

### 4. Build nodes (spheres + glow halos)

```javascript
var size = 5;
var col = new THREE.Color(n.cl);
var mat = new THREE.MeshPhongMaterial({color:col, emissive:col, emissiveIntensity:0.15});
var mesh = new THREE.Mesh(new THREE.SphereGeometry(size, 12, 12), mat);
mesh.userData = {ox: n.x, oy: n.y, oz: n.z, phase: Math.random()*Math.PI*2, amp: 12+Math.random()*18};
// Glow halo
var gMat = new THREE.MeshBasicMaterial({color:col, transparent:true, opacity:0.08});
var glow = new THREE.Mesh(new THREE.SphereGeometry(size*1.8, 12, 12), gMat);
mesh.add(glow);
```

### 5. Build links (individual materials for async pulsing)

Each link gets its OWN material (not shared) with random phase + speed:

```javascript
var mat = new THREE.LineBasicMaterial({color: new THREE.Color(targetColor), transparent:true, opacity:0.04});
mat.userData = {phase: Math.random()*Math.PI*2, speed: 1.5+Math.random()*1.0, baseColor: new THREE.Color(targetColor)};
```

Link color = target node's community color. Store in `linkMats[]` array + `linkData[]` for position updates.

### 6. Compound animation loop

```javascript
function animate() {
    requestAnimationFrame(animate);
    if(pulsing) {
        pulseTime += 0.045;
        // Node motion: multiple sine waves per axis
        nodeGroup.children.forEach(function(m) {
            var u = m.userData, t = pulseTime * u.speed;
            m.position.x = u.ox + Math.sin(t*1.3 + u.phase)*u.amp*0.9 + Math.sin(t*2.7+u.phase*0.5)*u.amp*0.4;
            m.position.y = u.oy + Math.sin(t*0.9+u.phase*0.7)*u.amp*0.8 + Math.sin(t*1.8+u.phase*1.4)*u.amp*0.35;
            m.position.z = u.oz + Math.sin(t*0.7+u.phase*1.3)*u.amp*1.0 + Math.sin(t*2.1+u.phase*0.3)*u.amp*0.45;
            m.rotation.x = Math.sin(t*0.8+u.phase)*0.3;
            m.rotation.y = Math.cos(t*0.6+u.phase*0.9)*0.3;
            // Glow pulse + emissive shimmer
            if(m.children[0]) m.children[0].material.opacity = 0.04 + Math.sin(pulseTime*1.2+u.phase)*0.1;
            m.material.emissiveIntensity = 0.1 + Math.sin(pulseTime*0.9+u.phase)*0.08;
        });
        // Link opacity + color shimmer (each at its own speed/phase)
        linkMats.forEach(function(mat) {
            mat.opacity = 0.06 + Math.sin(pulseTime*u.speed+u.phase)*0.12 + 0.12;
            mat.color.copy(u.baseColor).multiplyScalar(0.7 + Math.sin(pulseTime*u.speed*0.5+u.phase+1.0)*0.3);
        });
        // Update link geometry positions to follow nodes
        linkGroup.children.forEach(function(line, i) {
            var d = linkData[i];
            var s = nodeMap[d.s], t = nodeMap[d.t];
            var pos = line.geometry.attributes.position.array;
            pos[0]=s.position.x; pos[1]=s.position.y; pos[2]=s.position.z;
            pos[3]=t.position.x; pos[4]=t.position.y; pos[5]=t.position.z;
            line.geometry.attributes.position.needsUpdate = true;
        });
    }
    controls.update();
    renderer.render(scene, camera);
}
```

### 7. Frameless display

- Remove all HUD elements (#h, #st, etc.)
- Only keep tooltip (#tt) for hover info
- Bat file uses: `start "" msedge --app="file:///D:/path/to/file.html" --no-first-run`
- Or via server: `start "" msedge --app="http://localhost:PORT/file.html" --no-first-run`

### 8. Cleaning vis-network graphs (brain.html)

- Remove `<div id="header">`, `<div id="sidebar">` and all children
- Remove CSS for header/sidebar/controls/search/detail
- Remove JS functions: showDetail, showWelcome, togglePhysics, resetView, showOverview, search listener
- Remove `physicsOn` variable, empty click handler, add doubleClick focus
- Set background to `#06061a`

## Pitfalls

- **unpkg.com bug #704**: 3d-force-graph library fails to load from unpkg. Use `cdn.jsdelivr.net/npm/3d-force-graph` instead.
- **Force layout clustering**: With 1000+ nodes and 1300+ edges, force layout creates dense center. Add center-push force for nodes within 200 of origin. Random pair sampling (not first-N) for repulsion.
- **Individual materials**: Shared material means all links pulse in sync. Each link needs its own `LineBasicMaterial` with unique `userData.phase` and `userData.speed`.
- **Link geometry**: When nodes float, link line geometries MUST be updated each frame or they disconnect from nodes.
- **THREE not global**: 3d-force-graph bundles THREE internally — `G.THREE` is `undefined`. Use separate Three.js CDN script for global access.
- **Snapshot 'empty page'**: Headless browser snapshots don't capture WebGL. Check `renderer.info.render.triangles` to verify rendering.
- **Memory: keep it tight**: User profile has 1375-char limit. Consolidate preferences aggressively.

## References

- `references/threejs-3d-graph-params.md` — animation parameters, force layout tunings from production session
