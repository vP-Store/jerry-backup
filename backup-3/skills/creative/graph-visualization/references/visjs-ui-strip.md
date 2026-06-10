# vis.js UI Strip (Clean brain.html)

## Goal
Remove ALL UI chrome from a vis-network page — header, sidebar, search, controls, welcome text, detail panel — to match the pure-graph look of a Three.js visualization.

## Before/After State

```
Before:                        After:
┌──────────────────┐           ┌──────────────────┐
│ Jerry's Brain     ×│           │                  │
│ Nodes: 419 · Edges│           │                  │
├─────────┬────────┤   →       │    vis-network   │
│ Graph   │🔍Suche │           │    (pure canvas)  │
│         │Uebersi │           │                  │
│         │⏸Physics│           │                  │
│         │↻ Reset │           │                  │
│         │────────│           │                  │
│         │Level 0 │           │                  │
│         │Level 1 │           │                  │
└─────────┴────────┘           └──────────────────┘
```

## Step-by-Step

### 0. CRITICAL: vis-network `navigationButtons`

vis-network has a built-in zoom control that renders +/- buttons at the bottom of the graph. This is controlled by the `interaction` option:

```js
var options = {
    interaction: {
        navigationButtons: true,   // ← THIS! Shows zoom +/- buttons
        hover: true,
        tooltipDelay: 150,
        keyboard: true,
    },
    ...
};
```

Set `navigationButtons: false` — if you miss this, the graph will still show zoom +/- buttons even after removing all HTML/CSS/JS UI elements. These are rendered by vis-network internally and are NOT in the HTML source.

**To verify**: After stripping, check the browser snapshot. If you still see clickable elements (ref=e2 through ref=e8), the navigation buttons are still active. The snapshot should show only 1 element (the vis-network canvas container).

### 1. CSS Changes

Remove these entire rule blocks:
- `#header` (gradient background, padding, flex layout)
- `#header h1` (title styling)
- `#header .stats` / `.stats span` (node count display)
- `#container` (flex layout wrapper)
- `#sidebar` (300px right panel)
- `#sidebar h3`
- `#search-box` / `#search-box:focus`
- `.controls` / `.controls button` / `.controls button:hover`
- `.node-detail` / `.node-detail.active`
- `.tag` / `.connection-item` / `.connection-item:hover`
- `#welcome` (if it has its own rule)

Change:
```css
body { background: #1a1a2e; }
#mynetwork { flex: 1; background: #16213e; ... }
```
To:
```css
body { background: #06061a; }
#mynetwork { width: 100vw; height: 100vh; ... }
```

### 2. HTML Changes

Before (simplified):
```html
<body>
<div id="header">...</div>
<div id="container">
    <div id="mynetwork"></div>
    <div id="sidebar">
        <input id="search-box" ...>
        <div class="controls">
            <button onclick="showOverview()">Uebersicht</button>
            <button id="physBtn" onclick="togglePhysics()">Physics</button>
            <button onclick="resetView()">Reset</button>
        </div>
        <div id="welcome">
            <h3>Konzentrisch:</h3>
            ...
        </div>
        <div id="detail" class="node-detail"></div>
    </div>
</div>
```

After:
```html
<body>
<div id="mynetwork"></div>
```

### 3. JavaScript Changes

Remove these entirely:

```js
// Variables
var physicsOn = true;

// Event handlers
network.on('click', function(params) {
    if (params.nodes.length > 0) {
        var d = DATA.nodes.find(function(n) { return n.id === params.nodes[0]; });
        if (d) showDetail(d);
    } else {
        showWelcome();
    }
});

// Functions
function showDetail(d) { ... }     // opens detail panel
function showWelcome() { ... }     // shows welcome text
function togglePhysics() { ... }   // physics button
function resetView() { ... }       // reset button
function showOverview() { ... }    // overview button

// Search
document.getElementById('search-box').addEventListener('input', function() { ... });
```

Also change the vis-network options object to set `navigationButtons: false`:
```js
interaction: {
    navigationButtons: false,  // ← REMOVES the zoom +/- buttons
    hover: true,
    tooltipDelay: 150,
    keyboard: true,
},
```

### 4. Remove Statistics References

After removing the header stats (nodeCount, edgeCount, lastUpdate), search for and remove these lines:
```js
document.getElementById('nodeCount').textContent = ...
document.getElementById('edgeCount').textContent = ...
document.getElementById('lastUpdate').textContent = ...
```

### 5. Cache Busting

The browser will likely show the OLD cached version. Add to `<head>`:

```html
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
<meta http-equiv="Pragma" content="no-cache">
<meta http-equiv="Expires" content="0">
```

AND use `?v=%random%` in the bat URL:
```bat
start "" msedge --app="http://localhost:5000/brain.html?v=%random%" --no-first-run
```

Combined launcher bat:
```bat
@echo off
title My Graphs
cd /d D:\path\to\web
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5000') do taskkill /f /pid %%a >nul 2>&1
start /min pythonw serve.py
:wait
timeout /t 2 /nobreak >nul
curl -s -o nul http://localhost:5000/brain.html && goto :open
goto :wait
:open
start "" msedge --app="http://localhost:5000/brain.html?v=%random%" --no-first-run
exit
```

This forces a fresh load even in aggressively caching `--app` mode.

## Verification

After cleanup, the browser snapshot should show only the vis-network canvas:
```
- generic [ref=e1] focusable [tabindex]
  - Canvas
```

If you see additional clickable elements (e8, e3, etc.), the navigation buttons are still active — check `navigationButtons: false`.

## Pitfalls

1. **navigationButtons: true is the #1 offender** — even with zero HTML UI, vis-network renders zoom +/- buttons via its internal canvas. Set to `false` explicitly.

2. **Click handler still references `showDetail`** — if you remove showDetail() but leave the network.on('click') handler, it throws "showDetail is not defined" silently in vis.js. Either empty the handler body or remove it.

3. **Stats labels in comments** — after removing `#nodeCount` and `#edgeCount`, search for `document.getElementById('nodeCount')` in the JS. Even a comment or dead code path referencing it is harmless, but remove it anyway for cleanliness.

4. **Background mismatch** — the clean 3D graph uses `#06061a`. Make sure brain.html uses the exact same hex value or the iframe split-view will show a visible seam.

5. **Cache persistence** — even with cache-control meta tags, `--app` mode Edge aggressively caches. The `?v=%random%` URL param is the only reliable fix. Without it, users will report "hat nicht funktioniert" even though the file is correct.
