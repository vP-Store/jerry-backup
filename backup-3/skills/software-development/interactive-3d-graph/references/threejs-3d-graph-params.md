# Three.js 3D Graph — Session Parameters

## Force Layout (Python, ~1,136 nodes, ~1,334 edges)

```python
import numpy as np, random, math

random.seed(42)
pos = {}

# Initial: sphere radius 400-600
for node in nodes:
    theta = random.random() * 2 * math.pi
    phi = math.acos(2 * random.random() - 1)
    r = 400 + random.random() * 200
    pos[node['id']] = np.array([r*math.sin(phi)*math.cos(theta),
                                 r*math.sin(phi)*math.sin(theta),
                                 r*math.cos(phi)])

# 300 iterations
for iteration in range(300):
    forces = {nid: np.zeros(3) for nid in pos}
    
    # Repulsion: 3000 random pairs per iteration
    ids = list(pos.keys())
    for _ in range(3000):
        i = random.randint(0, len(ids)-1)
        j = random.randint(0, len(ids)-1)
        if i == j: continue
        diff = pos[ids[i]] - pos[ids[j]]
        dist = max(np.linalg.norm(diff), 1)
        force = diff / dist * 300 / (1 + dist * 0.01)
        forces[ids[i]] += force
        forces[ids[j]] -= force
    
    # Attraction (edges, rest length 180)
    for l in links:
        if l['source'] in pos and l['target'] in pos:
            diff = pos[l['target']] - pos[l['source']]
            dist = np.linalg.norm(diff)
            if dist > 0.1:
                force = diff / dist * (dist - 180) * 0.03
                forces[l['source']] += force
                forces[l['target']] -= force
    
    # Center push (nodes within 200 of origin)
    for nid in pos:
        dist = np.linalg.norm(pos[nid])
        if dist < 200:
            forces[nid] += pos[nid] / max(dist, 1) * 3.0 * (1 - dist/200)
    
    # Apply + damping
    damping = 0.3 * (1 - iteration/400)
    for nid in pos:
        pos[nid] += forces[nid] * damping

# Scale to 400 units max
extent = max(np.max(np.abs(pos[nid])) for nid in pos)
scale = 400 / extent
for nid in pos:
    pos[nid] *= scale
```

## Animation Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| pulseTime increment | 0.045/frame | Base speed |
| Scale pulse | ±8% | Node breathing |
| Float amplitude | 12-30 units | Orbital range per node |
| Float speed | 0.4-1.0x | Per-node speed multiplier |
| Rotation | ±0.3 rad | Gentle wobble on 3 axes |
| Glow opacity | 0.04-0.14 | Halo pulse range |
| Emissive intensity | 0.1-0.18 | Color shimmer range |
| Link opacity | 0.06-0.30 | Connection fade range |
| Link color bright | 0.7-1.3x | Color shimmer multiplier |
| Link speed | 1.5-2.5x | Link pulse speed |
| Link phase | 0-2π random | Async start per link |
| Node phase | 0-2π random | Async start per node |

## Layout Strategies

| Strategy | When | Result |
|----------|------|--------|
| Force-directed (random pairs) | Default organic look | Mixed, natural clusters |
| Community-based (Fibonacci sphere) | Wants organized view | Clean community separation |
| Position shuffle | Wants chaos | Same spread, random assignment |

## CDN URLs (working)

```html
<!-- Three.js (global THREE) -->
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>

<!-- 3d-force-graph (if needed - but has CDN issues) -->
<script src="https://cdn.jsdelivr.net/npm/3d-force-graph/dist/3d-force-graph.min.js"></script>
<!-- NOT: https://unpkg.com/3d-force-graph@2 (bug #704) -->
```

## Frameless Bat (Edge --app)

```bat
@echo off
title Jerry 3D
start "" msedge --app="http://localhost:5000/brain-3d.html" --no-first-run --no-default-browser-check
```

## Combined View (side-by-side iframes)

```html
<!DOCTYPE html>
<html><body style="display:flex;margin:0;background:#06061a">
<iframe src="http://localhost:5000/graph-a.html" style="width:50%;height:100vh;border:none" allow="webgl"></iframe>
<iframe src="http://localhost:5000/graph-b.html" style="width:50%;height:100vh;border:none" allow="webgl"></iframe>
</body></html>
```
