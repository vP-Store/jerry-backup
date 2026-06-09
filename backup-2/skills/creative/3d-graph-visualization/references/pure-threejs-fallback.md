# Pure Three.js Fallback Implementation

Complete working approach when 3d-force-graph fails (camera jump to z=1774,
nodes clustering into single dot despite warmup/charge settings).

## Architecture

```
Python script:
  1. Read graph.json (networkx format)
  2. Compute force layout positions (200 iterations)
  3. Generate standalone HTML with embedded node positions + Three.js

HTML file:
  - three.min.js r128 + OrbitControls (via CDN)
  - Scene with ambient + directional lights
  - Starfield background (1500 points on sphere)
  - Node meshes: PhongMaterial spheres + glow halos
  - Link meshes: LineBasicMaterial segments
  - OrbitControls with autoRotate + damping
  - Raycaster for hover/click interaction
  - Pulse animation via scale.set() in render loop
```

## CDN URLs

```
✅ THREE.js:      https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js
✅ OrbitControls: https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js
```

## Key Settings

| Parameter | Value | Why |
|-----------|-------|-----|
| Camera FOV | 55 | Good balance of overview + depth |
| Camera position | (250, 100, 200) | ~1.5× graph extent away |
| Damping factor | 0.08 | Smooth but responsive |
| Auto-rotate speed | 2.5 | Visible motion, not dizzying |
| Node sphere size | 4 units | Visible but not overlapping |
| Node glow | 1.8× sphere size | Subtle aura |
| Links opacity | 0.06 | Shows structure without overwhelming |
| Star count | 1500 | Dense but not distracting |
| Pulse amplitude | ±4% scale | Subtle breathing effect |

## Force Layout Parameters (Standard Spread ~180 units)

| Parameter | Value | Effect |
|-----------|-------|--------|
| Repulsion strength | 800 | Spreads nodes apart |
| Attraction stiffness | 0.08 | Pulls connected nodes together |
| Ideal edge length | 80 units | Target distance for connected pairs |
| Center gravity | 0.01 | Keeps graph centered |
| Step size | 0.1 | Learning rate |
| Iterations | 200 | Enough for ~1000 nodes |
| Final scale | 180 / max_extent | Fits graph in view |

## Force Layout Parameters (Wide Spread ~380 units — for "breathing room")

When the user asks for nodes "weiter auseinander" or more spacing, use these stronger parameters:

| Parameter | Value | Effect |
|-----------|-------|--------|
| Repulsion strength | 2000 | Stronger repulsion for wider spread |
| Attraction stiffness | 0.05 | Weaker attraction for looser clusters |
| Ideal edge length | 140 units | Longer rest distance |
| Center gravity | 0.005 | Weaker center pull |
| Step size | 0.15 | Faster convergence |
| Iterations | 250 | More iterations for convergence |
| Final scale | 380 / max_extent | Wider viewport fit |
| Random init radius | 300-500 | Start already spread out |

The wide spread produces nodes spanning ±350-400 units. Pair with:
- Camera position: `(450, 180, 350)`
- Auto-rotate speed: 1.8 (slower to appreciate the space)
- Node sphere size: 5 (slightly larger to remain visible)

## Sample Force Layout (Python)

```python
import numpy as np, math, random

random.seed(42)
pos = {}
for node in nodes:
    theta = random.random() * 2 * math.pi
    phi = math.acos(2 * random.random() - 1)
    r = 150 + random.random() * 100
    pos[node['id']] = np.array([r*math.sin(phi)*math.cos(theta),
                                 r*math.sin(phi)*math.sin(theta),
                                 r*math.cos(phi)])

for iteration in range(200):
    forces = {nid: np.zeros(3) for nid in pos}
    ids = list(pos.keys())
    # Repulsion (first 500 nodes to keep O(n²) manageable)
    for i in range(min(500, len(ids))):
        for j in range(i+1, min(500, len(ids))):
            a, b = ids[i], ids[j]
            diff = pos[a] - pos[b]
            dist = max(np.linalg.norm(diff), 1)
            force = diff / (dist * dist) * 800
            forces[a] += force
            forces[b] -= force
    # Attraction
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
    # Apply
    for nid in pos:
        pos[nid] += forces[nid] * 0.1

# Scale to fit
max_extent = max(np.max(np.abs(pos[nid])) for nid in pos)
scale = 180 / max_extent
for nid in pos:
    pos[nid] *= scale
```

## Raycaster Click-to-Focus

When user clicks a node, fly camera to it:

```javascript
renderer.domElement.addEventListener('click', function(e) {
    var rect = renderer.domElement.getBoundingClientRect();
    mouse.x = ((e.clientX-rect.left)/rect.width)*2-1;
    mouse.y = -((e.clientY-rect.top)/rect.height)*2+1;
    raycaster.setFromCamera(mouse, camera);
    var hits = raycaster.intersectObjects(nodeGroup.children);
    if(hits.length > 0) {
        var pos = hits[0].object.position;
        var dist = 60;
        var len = Math.sqrt(pos.x*pos.x+pos.y*pos.y+pos.z*pos.z);
        var ratio = 1 + dist / Math.max(0.1, len);
        camera.position.set(pos.x*ratio, pos.y*ratio, pos.z*ratio);
        controls.target.copy(pos);
    }
});
```

## Link Pulsing (Phase-Offset Opacity)

### Single Material (All Links Together)

All links share one material instance, so animate it in the render loop:

```javascript
// Shared material for all links (use same reference everywhere)
var linkMat = new THREE.LineBasicMaterial({color:0xa855f7, transparent:true, opacity:0.04});

// In animate(), alongside node pulse:
linkMat.opacity = 0.03 + Math.sin(pulseTime * 0.7 + 1.5) * 0.08 + 0.08;
```

The formula gives:
- **Range**: 0.03 (near-invisible) to 0.19 (clearly visible)
- **Phase offset** (`+1.5`): Links pulse slightly after nodes — creates a wave-like "breathing" effect
- **Speed factor** (`*0.7`): Links pulse slower than nodes for visual variety

### Per-Link Materials (Individual Rhythms — When User Requests Asynchronous Pulsing)

Each link gets its OWN material with random phase and speed. Requires storing references to update in render loop:

```javascript
var linkMats = [];          // per-link materials
var linkData = [];          // per-link {source, target} for geometry updates

E.forEach(function(l) {
    var s = nodeMap[l.s], t = nodeMap[l.t];
    if(s && t) {
        var mat = new THREE.LineBasicMaterial({
            color: 0xa855f7, transparent: true, opacity: 0.04
        });
        mat.userData = {
            phase: Math.random() * Math.PI * 2,    // random start point
            speed: 1.5 + Math.random() * 1.0        // 1.5x-2.5x base speed
        };
        linkMats.push(mat);
        linkData.push({s: l.s, t: l.t});

        var pts = new Float32Array(6);
        pts[0]=s.position.x; pts[1]=s.position.y; pts[2]=s.position.z;
        pts[3]=t.position.x; pts[4]=t.position.y; pts[5]=t.position.z;
        var g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.BufferAttribute(pts, 3));
        linkGroup.add(new THREE.Line(g, mat));
    }
});
```

**Animation loop** — faster, brighter, individualised:

```javascript
// In animate(), alongside node pulsing:
linkMats.forEach(function(mat) {
    var u = mat.userData;
    mat.opacity = 0.06 + Math.sin(pulseTime * u.speed + u.phase) * 0.12 + 0.12;
    // Range: 0.06 to 0.30 — brighter than shared version
});
```

## Node Orbital Floating (Drift Animation)

When the user asks for nodes to "move into each other" or "flow", make them gently orbit around their original positions:

### Store Original Positions

```javascript
mesh.userData = {
    name: n.n, community: n.c,
    ox: n.x, oy: n.y, oz: n.z,           // original position
    phase: Math.random() * Math.PI * 2,   // unique phase per node
    amp: 1.5 + Math.random() * 2.5        // 1.5-4.0 units amplitude
};
```

### Apply in Render Loop

```javascript
var t = pulseTime * 0.3;  // slow drift speed
nodeGroup.children.forEach(function(m) {
    var u = m.userData;
    m.position.x = u.ox + Math.sin(t + u.phase) * u.amp;
    m.position.y = u.oy + Math.sin(t * 0.7 + u.phase + 1.2) * u.amp;
    m.position.z = u.oz + Math.sin(t * 0.8 + u.phase + 2.5) * u.amp;
});
```

The multi-axis sine offsets (each axis with slightly different frequency multiplier and starting phase) create organic, non-repeating orbital paths.

### Link Geometry Updates (CRITICAL — Links Must Follow Nodes)

When nodes drift, static link lines stay at their original endpoints. Update per-frame:

```javascript
linkGroup.children.forEach(function(line, i) {
    var d = linkData[i];
    if(!d) return;
    var s = nodeMap[d.s], t = nodeMap[d.t];
    if(!s || !t) return;
    var pos = line.geometry.attributes.position.array;
    pos[0] = s.position.x; pos[1] = s.position.y; pos[2] = s.position.z;
    pos[3] = t.position.x; pos[4] = t.position.y; pos[5] = t.position.z;
    line.geometry.attributes.position.needsUpdate = true;
});
```

Without this, the links disconnect from their nodes and the graph looks broken. Run this AFTER the node position updates in the render loop.

## Animation Architecture (Combined)

Full animate() template with all effects:

```javascript
var pulseTime = 0, pulsing = true;

function animate() {
    requestAnimationFrame(animate);

    if(pulsing) {
        pulseTime += 0.035;

        // 1. Node pulsing (scale)
        var f = 1 + Math.sin(pulseTime) * 0.04;
        nodeGroup.children.forEach(function(m) {
            // 2. Orbital floating (position)
            var u = m.userData;
            var t = pulseTime * 0.3;
            m.position.x = u.ox + Math.sin(t + u.phase) * u.amp;
            m.position.y = u.oy + Math.sin(t * 0.7 + u.phase + 1.2) * u.amp;
            m.position.z = u.oz + Math.sin(t * 0.8 + u.phase + 2.5) * u.amp;
            // 3. Scale pulse
            m.scale.set(f, f, f);
        });

        // 4. Link opacity pulsing (individual rhythms)
        linkMats.forEach(function(mat) {
            var u = mat.userData;
            mat.opacity = 0.06 + Math.sin(pulseTime * u.speed + u.phase) * 0.12 + 0.12;
        });

        // 5. Link geometry updates (follow node drift)
        linkGroup.children.forEach(function(line, i) {
            var d = linkData[i];
            if(!d) return;
            var s = nodeMap[d.s], t = nodeMap[d.t];
            if(!s || !t) return;
            var pos = line.geometry.attributes.position.array;
            pos[0] = s.position.x; pos[1] = s.position.y; pos[2] = s.position.z;
            pos[3] = t.position.x; pos[4] = t.position.y; pos[5] = t.position.z;
            line.geometry.attributes.position.needsUpdate = true;
        });
    }

    controls.update();
    renderer.render(scene, camera);
}
animate();
```

## User Preferences (Scott/vp-store — Specific Animation Tastes)

When Scott is the user:
- **Link color**: Purple (`0xa855f7`) not blue
- **Link pulsing**: Fast (speed 1.5-2.5), bright (0.06-0.30), individual phases (not synchronous)
- **Node motion**: Orbital drift (not just pulsing), links MUST follow
- **Rotation speed**: Slower (~0.9 autoRotateSpeed)
- **Spread**: Wide (±350-400) not tight (±180)

## Building HTML from Python (Avoid f-string Pitfalls)

When generating HTML with embedded JSON from Python, **never use f-strings** — JavaScript template literals `${...}` and object braces `{...}` conflict with Python f-string syntax.

**Use string concatenation instead:**

```python
# ❌ BAD: f-string with JS code
html = f'''<script>
  var obj = {{x: {val}, y: {val2}}};  // {{{}}} are confusing
</script>'''

# ✅ GOOD: list join (no escaping issues)
parts = []
parts.append('<script>')
parts.append('var D = ' + json.dumps(data) + ';')
parts.append('var E = ' + json.dumps(links) + ';')
parts.append('</script>')
html = ''.join(parts)
```

The list-join approach also lets you build the HTML step by step with debug prints between sections.

## Verified Working

Tested with:
- Graph: 1,136 nodes, 1,334 edges, 91 communities
- Three.js r128 via CDN (Cloudflare + jsDelivr)
- Chrome-based browser (Hermes Browser Use)
- File opened both via HTTP server (localhost:8899) and file:// protocol

Expected render stats for this size:
- Triangles: ~600,000
- Draw calls: ~3,600
- File size: ~410 KB (HTML with embedded JSON)
