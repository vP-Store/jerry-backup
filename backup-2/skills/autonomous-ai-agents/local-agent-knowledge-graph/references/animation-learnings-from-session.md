# Animation Learnings — Session 2026-06-07

## What the User Wants

Scott wants the graph to **continuously, smoothly move** — like the initial
stabilization "birth" animation. NOT physics-based jitter. NOT start/stop.

Key quote: *"wenn ich die seite neu lade dann läuft es für eine sekunde genau
so wie ich es haben will"* — the initial vis.js stabilization (100 iterations)
is EXACTLY the look he wants.

## ✅ FINAL WORKING SOLUTION (minVelocity: 0)

Discovered via Grok Composer (model grok-composer-2.5-fast). The root cause was
vis.js's internal `minVelocity` check (default 0.75). Setting it to 0 prevents
the engine from ever auto-stopping.

**Code in build.py** (initial setup):
```javascript
network = new vis.Network(container, {nodes, edges}, {
    physics: {
        enabled: true,
        solver: 'forceAtlas2Based',
        forceAtlas2Based: {
            gravitationalConstant: -40,
            springLength: 200,
            damping: 0.2
        },
        minVelocity: 0,          // ← THE KEY
        stabilization: { iterations: 150 }
    }
});
physics = true;  // runs from start
```

**Toggle button** (startSimulation pulse every 8s):
```javascript
let physPulse = null;
function togglePhysics() {
    physics = !physics;
    if (physics) {
        network.setOptions({
            physics: { enabled: true, minVelocity: 0, damping: 0.2,
                       stabilization: { enabled: false } }
        });
        network.startSimulation();
        physPulse = setInterval(() => {
            if (!physics) { clearInterval(physPulse); return; }
            network.startSimulation();
        }, 8000);
    } else {
        network.setOptions({ physics: { enabled: false } });
        network.stopSimulation();
        clearInterval(physPulse);
    }
}
```

User verdict: **"es ist perfekt so soll es bleiben nichts mehr ändern"**

## Approaches TRIED AND REJECTED (before minVelocity: 0 discovery)

| # | Approach | Verdict | Issue |
|---|----------|---------|-------|
| 1 | Default vis.js physics (100 iterations) | ✅ Birth animation perfect but stops | minVelocity kills engine |
| 2 | Gentle params (damping:0.04-0.15) | ❌ Stops after 2s | Same root cause |
| 3 | 4-phase parameter cycling | ❌ Stops after ~10s | Same root cause |
| 4 | Off/on toggle (50ms gap) | ❌ Visible jolt | Hard restart |
| 5 | rAF + subset sine waves | ❌ Jittery/moveNode overhead | Too many canvas redraws |
| 6 | rAF + all-node batch update | ❌ Jittery in Edge | body.data.nodes.update overhead |
| 7 | setInterval + 4 nodes/tick orbits | ❌ Too fast then stops | Same minVelocity issue |
| 8 | cyclePhysics (scramble→stabilize→repeat) | ❌ Stops after 2-3s | stabilization terminates |
| 9 | Timer-based stabilization (20 iterations/400ms) | ❌ Stops after a while | Engine converges |
| 10 | CSS rotation animation | ❌ Not what user wanted | Wrong visual effect |

## Key Insights

1. **minVelocity is THE root cause** — vis.js terminates physics when velocities drop
   below 0.75. ALL approaches failed because they didn't address this.
2. **Never use stabilizationIterationsDone** for auto-disable — fires on every
   stabilization, including user-toggled ones. Use `afterDrawing` + `setTimeout`
   for the initial one-time freeze.
3. **Never toggle physics off/on** (even with 50ms gap) — creates visible jolt.
4. **Never use moveNode for continuous animation** — creates jitter because each
   call triggers a canvas redraw. Use native vis.js physics only.
5. **Never trust the Hermes browser preview** for animation smoothness — the
   cloud browser renders differently than the user's real Windows Edge.
6. **The HTTP server dies silently** every 2-5 minutes. This caused major
   frustration because Scott reloaded and saw old content. Always verify with
   `curl` before asking user to reload.

## HTTP Server: Root Cause of Repeated Failure Reports

During this session, the HTTP server (`python3 -m http.server 5000`) died silently
at least 8 times. Each time, Scott reloaded his browser, saw stale content, and
reported "es funktioniert nicht". This was misattributed to animation code problems
when the actual issue was server death.

**Protocol**: After EVERY build + server restart:
```bash
curl -s -o /dev/null -w "%{http_code}" http://localhost:5000/brain.html  # MUST be 200
curl -s http://localhost:5000/brain.html | grep "minVelocity"            # MUST match
```
Both must pass BEFORE telling user "F5".
