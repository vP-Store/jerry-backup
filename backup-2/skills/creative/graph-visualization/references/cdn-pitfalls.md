# CDN & Library Pitfalls

## 3d-force-graph (AVOID)

### Problem
The `3d-force-graph` library by vasturiano has multiple issues:

1. **unpkg.com serves wrong file** (GitHub issue #704)
   - Symptom: `<script src="https://unpkg.com/3d-force-graph@2">` loads but `ForceGraph3D` is `undefined`
   - Fix: Use `cdn.jsdelivr.net/npm/3d-force-graph/dist/3d-force-graph.min.js` instead
   - But even with the correct CDN, the library has more bugs...

2. **Camera position bug**
   - `cameraPosition()` returns z=1774 when set to z=200
   - onEngineTick camera override is ignored or behaves unpredictably
   - Nodes cluster at origin despite `warmupTicks(1000)` and initial random positions

3. **Silent rendering failure**
   - Canvas created, no JS errors, graphData shows 1136 nodes loaded
   - But only a single cyan dot visible on screen
   - d3-force simulation doesn't spread nodes despite `d3Force('charge').strength(-400)`

### Verdict
**Do not use 3d-force-graph.** Pure Three.js + Python pre-computed positions is more reliable and controllable.

## Three.js (RECOMMENDED)

### CDN URLs (verified working)
```html
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
or (for module imports):
<script type="importmap">{"imports": {"three": "..."}}</script>
```

### OrbitControls (non-module)
```html
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
```
Note: `r128` needed for compatibility. Newer versions may remove the non-module build.

### Important: No global THREE with 3d-force-graph
The 3d-force-graph library bundles its own THREE internally — `G.THREE` and `window.THREE` are both `undefined`. You cannot access `THREE.Scene`, `THREE.AmbientLight`, etc. from the global scope unless you load Three.js separately (which defeats the purpose).

## Performance Notes

- 1136 nodes × 12 segment spheres ≈ 600k triangles
- 1334 individual LineBasicMaterial instances — no significant perf impact
- Geometry updates per frame (node orbit + link follow) — fine at 60fps
- Stars (2000 points) — negligible overhead, but Scott prefers without
