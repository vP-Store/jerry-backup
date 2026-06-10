# CDN & Library Pitfalls

## 3d-force-graph (AVOID)

### Problem
The `3d-force-graph` library by vasturiano has multiple issues:

1. **unpkg.com serves wrong file** (GitHub issue #704)
   - Symptom: `<script src="https://unpkg.com/3d-force-graph@2">` loads but `ForceGraph3D` is `undefined`
   - Fix: Use `cdn.jsdelivr.net/npm/3d-force-graph/dist/3d-force-graph.min.js` instead
   - But even with the correct CDN, the library has more bugs...

2. **Camera position bug**
   - `cameraPosition()` returns unexpected values (e.g., z=1774 when orbit radius should be ~200)
   - `onEngineTick` camera manipulation may not work as expected

3. **Force layout spread bug**
   - Nodes cluster at origin (~±100 range) despite `warmupTicks(1000)` and `d3Force('charge').strength(-400)`
   - Results in a single visible dot on screen instead of a spread graph

4. **THREE not exposed**
   - `G.THREE` and `window.THREE` are both `undefined`
   - Cannot access `THREE.Scene`, `THREE.AmbientLight`, `THREE.DirectionalLight`, etc.
   - Loading Three.js separately causes version conflicts

**Conclusion**: Use pure Three.js + Python-computed force layout instead. See main `graph-visualization` skill for the complete approach.

## Three.js (RECOMMENDED)

### CDN URLs (verified working)
```html
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
```

### Why r128
- Works reliably with the non-module script pattern (`THREE.OrbitControls` via `examples/js/`)
- Never use `type="module"` or `import` syntax with these CDN URLs — they are UMD/global-script builds
- Module imports (`import * as THREE from "three"`) require `importmap` which has compatibility issues in `--app` mode

### Alternatives (not needed)
- **THREE.js r152+**: Requires module imports, importmap may fail in frameless mode
- **Local copy**: Not needed — CDN caching is reliable once the correct URL is used

## Fastest path to a working 3D graph

1. Force layout + embed positions in Python (200-300 iterations)
2. Write standalone HTML with Three.js r128 + OrbitControls (non-module scripts)
3. Double-click HTML file to test — no server needed

## Browser Cache (server-served graphs)

When serving HTML via Python HTTP server (e.g., `serve.py` on port 5000), browsers aggressively cache `--app` mode pages. Even after editing the HTML file, the cached old version persists — and F5 does NOT help.

### Fix A: Cache-busting query parameter (in .bat URL)

```bat
start "" msedge --app="http://localhost:5000/page.html?v=%random%" --no-first-run
```

`%random%` is a unique Windows batch variable on each launch. Browser treats each URL as a new request.

### Fix B: Cache-Control meta tags (in HTML `<head>`)

```html
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
<meta http-equiv="Pragma" content="no-cache">
<meta http-equiv="Expires" content="0">
```

**Use both fixes** — meta tags prevent future caching, `?v=%random%` breaks the currently cached version.

## Performance Notes

- 1136 nodes × 12 segment spheres ≈ 600k triangles
- 1334 links × 1 line each = 1334 draw calls with individual materials
- Using a single shared material for ALL links = 1 draw call (but loses per-link color/phase control)
- For Scott's builds, per-link materials are worth the performance cost (still < 600k triangles on RTX 3050)
