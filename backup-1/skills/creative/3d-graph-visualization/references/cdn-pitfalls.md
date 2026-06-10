# 3d-force-graph CDN Issues

## Known Bug: unpkg.com serves wrong file

**Status:** Confirmed (GitHub Issue #704, vasturiano/3d-force-graph)

When loading `3d-force-graph` from unpkg.com, the server serves an incorrect
or corrupted file. `ForceGraph3D` will be `undefined` at runtime despite the
`<script>` tag appearing in the DOM.

### Symptom
- HTML page loads (HUD, controls, stats visible)
- No canvas/WebGL rendering
- Console: `ForceGraph3D is not defined`
- Script tag appears in DOM with correct `src`
- No network error (status 200)

### Fix
Replace **all** unpkg URLs with jsDelivr:

| ❌ Broken (unpkg) | ✅ Working (jsDelivr) |
|---|---|
| `https://unpkg.com/3d-force-graph@2` | `https://cdn.jsdelivr.net/npm/3d-force-graph/dist/3d-force-graph.min.js` |
| `https://unpkg.com/3d-force-graph` | same jsDelivr URL |

No version pinning needed — jsDelivr serves the latest stable version.

### Why it happens
unpkg resolves the `@2` tag incorrectly for this specific package,
serving a non-functional bundle. The issue has been reported to the
library maintainer but remains open.

### References
- https://github.com/vasturiano/3d-force-graph/issues/704
- https://cdn.jsdelivr.net/npm/3d-force-graph/ — working CDN
