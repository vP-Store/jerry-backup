# Zoom-Based Label Visibility for vis.js Brain.html

## Problem

File-name labels on 373 tiny dots clutter the view at default zoom. Scott wants them invisible until the user scrolls in close enough to read them.

## Solution

Listen to vis.js zoom events and dynamically adjust the global node font size.

## Implementation (in rebuild_brain.py's f-string template)

### 1. Global font starts at size 0 (invisible)

```javascript
// In network options:
nodes: {
    font: {color: '#eee', size: 0, strokeWidth: 1, strokeColor: '#1a1a2e'}
}
```

### 2. Per-node font MUST NOT be set

If any node definition in `nodeDefs` has `font: {size: ...}`, it overrides the global `setOptions()` update and labels never appear. Remove `font` from every node in the map function.

### 3. Event listeners + update function

```javascript
var fontSize = 0;

function updateLabels() {
    var scale = network.getScale();
    var s = Math.max(0, (scale - 0.2) * 10);  // threshold at 0.2 zoom
    s = Math.min(s, 14);                       // cap at readable size
    if (Math.abs(s - fontSize) > 0.5) {        // avoid jitter
        fontSize = s;
        network.setOptions({nodes: {font: {size: s}}});
    }
}

// Listen to BOTH events — focus() only fires viewportChanged, not zoom:
network.on('zoom', updateLabels);
network.on('viewportChanged', updateLabels);
```

### 4. Initial state after fit()

Call `updateLabels()` once after the initial `network.fit()`:

```javascript
setTimeout(function() {
    network.fit({animation: false});
    updateLabels();   // ← CRITICAL: sets font size based on start zoom level
}, 200);
```

Without this, the font stays at size 0 until the first zoom event fires.

## Verifying

- At default zoom (scale ~0.2), font size should be 0 — no labels visible
- Scroll in with mouse wheel — labels fade in at ~size 4 when scale > 0.6
- Focus a specific node: `network.focus(0, {scale: 3.0})` — labels should appear at size ~14
- Check `fontSize` variable in browser console to see current calculated size

## Pitfalls

- **Only 'zoom' event**: `network.focus()` does NOT fire 'zoom'. It fires 'viewportChanged'. Listen to both.
- **Per-node font override**: The MOST COMMON BUG. If labels never appear, check that no nodeDef has a `font` property.
- **Threshold too high**: If user has to zoom way in before labels appear, lower the `0.2` threshold to `0.1`.
- **Scale at stabilization**: After physics stabilization + fit(), the scale may be as low as 0.23. The formula needs a threshold below this to show labels on moderate zoom.
