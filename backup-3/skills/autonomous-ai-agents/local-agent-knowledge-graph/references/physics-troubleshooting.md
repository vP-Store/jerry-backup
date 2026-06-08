# vis.js Physics Troubleshooting — Full History

## The Problem

vis.js Network graph (76 nodes, 94 edges) needs continuous gentle animation.
All manual approaches (moveNode, body.data.nodes.update, setInterval cycling)
produced stutter in real browsers (Edge) while appearing smooth in the
Hermes cloud browser preview.

## Root Cause (Found by Grok Composer 2.5 Fast)

vis.js's `PhysicsEngine` checks every frame:

```javascript
this.stabilized = maxNodeVelocity < this.options.minVelocity;
```

Default `minVelocity` is **0.75**. Once nodes settle below this velocity,
`stopSimulation()` runs and **unhooks the physics engine from the render
loop permanently** — regardless of `physics: { enabled: true }`.

This is why ALL restart approaches failed:
- `startSimulation()` after stabilization → velocities are ~0, nothing moves
- Timer-based stabilization bursts → converge and stop
- Parameter alternation → eventually converges
- The engine itself terminates, not the user-facing enabled flag

## THE FIX: minVelocity: 0 + gentle wind

```javascript
network.setOptions({
    physics: {
        enabled: true,
        solver: 'forceAtlas2Based',
        forceAtlas2Based: {
            gravitationalConstant: -40,
            springLength: 200,
            damping: 0.38,
        },
        stabilization: {
            enabled: true,
            iterations: 100,
            fit: false,
        },
        minVelocity: 0,          // critical: never auto-stop
        maxVelocity: 5,
        timestep: 0.35,
        adaptiveTimestep: true,
        wind: function(nodeId) {  // gentle perpetual force
            const t = Date.now() / 5000;
            const phase = (typeof nodeId === 'number' ? nodeId : 0) * 0.17;
            return {
                x: Math.sin(t + phase) * 0.2,
                y: Math.cos(t * 0.7 + phase) * 0.2,
            };
        },
    }
});
network.stabilize(100);
```

`minVelocity: 0` keeps simulation alive. `wind` keeps velocities above zero
with different phases per node for organic, non-uniform motion.

## All Approaches Tried (in order)

| # | Approach | Result | Why Failed |
|---|----------|--------|------------|
| 1 | Default 100-iteration stabilization → physics off | ✅ Perfect for 1s | Physics turns off after stabilization |
| 2 | Parameter cycling (gravitationalConstant/springLength) | 🟡 Ran few seconds | Eventually converged |
| 3 | stabilization: {iterations: 200} on click | ⚠️ 2-3s then stop | minVelocity kills after iterations |
| 4 | startSimulation() every 2s | ❌ Stopped immediately | Engine re-checks velocity=0 |
| 5 | Random moveNode ±20px + stabilize | ❌ Stutter | moveNode races physics engine |
| 6 | requestAnimationFrame + moveNode (20 nodes/frame) | ❌ Stutter in Edge | Canvas redraw on each call |
| 7 | body.data.nodes.update(batch) | ❌ Stutter in Edge | vis.js redraw still per-update |
| 8 | setInterval + moveNode (8 nodes, 120ms) | ❌ Stutter in Edge | Same canvas issue |
| 9 | CSS animation rotate(360deg) | ❌ User rejected | Rotates entire view, not nodes |
| 10 | **minVelocity: 0 + wind** (Grok solution) | ✅ **Works!** | Addresses root cause in vis.js engine |

## Key Lessons

- **Never trust the cloud browser preview** — Hermes browser tool uses a
  headless Chromium that renders differently than real Edge/Chrome on Windows.
  What's smooth in the preview may stutter in the real browser.
- **vis.js physics engine = black box** — the `minVelocity` parameter is
  poorly documented but controls whether the engine self-terminates.
- **The user's gaming laptop (Acer TUF A15) has plenty of GPU** — the stutter
  was NOT hardware. It was vis.js internals.
- **Grok (grok agent -m grok-composer-2.5-fast) knows vis.js internals** —
  Grok identified `minVelocity` as the root cause immediately. Use Grok for
  library-specific debugging.
