# Community-Based Layout (Fibonacci Sphere)

Alternative to force-directed layout. Used when graph has community metadata and Scott wants wide, clean separation.

## Algorithm

### Phase 1: Community Centers on Fibonacci Sphere

```
golden_angle = π * (3 - √5) ≈ 2.39996
for i in sorted_communities:
    θ = golden_angle * i          # azimuth
    φ = acos(1 - 2 * (i+0.5) / N) # inclination (ensures even distribution)
    r = 500 + len(community) * 2   # bigger communities further out
    center = (r·sin(φ)·cos(θ), r·sin(φ)·sin(θ), r·cos(φ))
```

Why Fibonacci sphere: guarantees even spacing without clustering at poles (unlike random sampling).

### Phase 2: Nodes Within Community

```
spread = 60 + len(community) * 1.2
for node in community:
    # Uniform distribution within sphere
    r = √random() * spread
    pos = center + (r·sin(φ)·cos(θ), r·sin(φ)·sin(θ), r·cos(φ))
```

Using `√random()` (not `random()`) ensures uniform volume distribution.

### Phase 3: Cross-Community Overlap Resolution

Only check DIFFERENT communities — same-community nodes should stay clustered:

```python
for _ in range(5000):  # sampled random pairs
    a, b = random_nodes
    if same_community(a, b): continue
    if distance(a, b) < 40:
        push_apart(a, b, strength=0.3)
```

## Results

| Metric | Force-Directed | Community-Based |
|--------|---------------|-----------------|
| Spread | ~700 (then scaled) | ~1900 (native) |
| Center density | ~200 nodes <50u | ~0 nodes <50u |
| Community visibility | Mixed together | Clearly separated |
| Scott's reaction | "zu eng" | "richtig gut" ✅ |

## Scaling

After layout, multiply all positions by 1.5-2.0 for extra spread:
```python
for nid in pos:
    pos[nid] = [p * 1.6 for p in pos[nid]]
```
This preserves community structure while adding breathing room.

## When to Use

- **Community-based**: Graph has community metadata, user wants clear separation, highly connected graph (edges ≈ nodes), Scott says "weiter auseinander"
- **Force-directed**: No community data, natural clustering desired, less connected graph
