# Jerry's Brain 3D — Parameter Reference (2026-06-09)

Final build location: `D:\jerrys-brain\web\graph-3d.html`
Launcher: `D:\jerrys-brain\web\Jerry-3D.bat` + Desktop copy

## Source Data
- Graph: graphify merge of 6 sub-graphs from `D:\jerrys-brain/` (scripts, labor, pinterest-pins, brain, web, material)
- Nodes: 1,136 | Edges: 1,334 | Communities: 91
- Format: networkx JSON (nodes[].{id,label,community}, links[].{source,target,weight})

## Layout (Python Force-Directed)
- Seed: 42
- Initial positions: sphere radius 400-600
- 300 iterations, 3000 random repulsion pairs per iteration
- Edge rest length: 180
- Center anti-gravity: nodes <200 from center pushed outward (strength 3.0)
- Final spread: ~1900 units (3× original)
- **Positions shuffled** (not community-clustered) for organic look

## Three.js Scene
- Version: r128 (cdnjs)
- OrbitControls: autoRotate=true, speed=0.9, damping=0.08
- Camera: FOV=55, initial position (1200, 500, 950)
- Lights: AmbientLight(0x404070, 0.8), 2× DirectionalLight
- Background: #06061a (no stars)

## Nodes
- Size: 5 units, SphereGeometry(12 segments)
- Material: MeshPhongMaterial(opacity=0.85, emissiveIntensity=0.15)
- Glow halo: MeshBasicMaterial child sphere at 1.8× size, opacity 0.04-0.14 (pulsing)
- Per-node userData: phase (random), amp (12-30), speed (0.4-1.0)

## Node Animation (compound, 3 layers)
- Scale: f = 1 + sin(t) × 0.08 (±8%)
- Position: 2 sine waves per axis (different frequencies create figure-8 orbits)
- Rotation: 3-axis, amplitudes 0.15-0.3 rad
- Glow: opacity + scale pulse
- Emissive intensity: 0.1 ± 0.08
- Node opacity: 0.75 ± 0.1
- Color shimmer: brightness 0.7 ± 0.15 (per-node phase)
- pulseTime increment: 0.045/frame

## Links
- Color: target node's community color (per link)
- Material: per-link LineBasicMaterial instance (not shared)
- Per-link userData: phase (random 0-2π), speed (1.5-2.5), baseColor
- Opacity pulse: 0.06 + sin(t × speed + phase) × 0.12 + 0.12 (range 0.06-0.30)
- Color shimmer: brightness 0.7 + sin(t × speed × 0.5 + phase + 1.0) × 0.3
- Geometry: updated each frame to follow node drift (needsUpdate = true)

## Scott's Preferences (iterated through session)
1. Purple/lila links → then per-target-node colors
2. Fast link pulse, individual phases per link
3. Wide spread (3× original), no center crowding → community layout then shuffled
4. No background stars
5. Slow camera auto-rotation (0.9 speed)
6. Shuffled positions (not community-organized) — "das sieht viel cooler aus"
7. "Lebendig" = compound motion + rotation + multi-layer animation
8. After "mehr": bigger amplitude (12-30) + second sine wave = "dancing" not "bobbing"
9. HUD removed: no title, no stats bar on final version
10. Frameless window via `msedge --app=` 
11. Further apart: 3× scale (from original ~700 to ~2100 units)
12. Both graphs in ONE window: iframe split-view + Python server
13. No HUD at all — pure visualization, no text overlays
14. Frameless `msedge --app=` window

## Files (Final)
- `D:\jerrys-brain\web\graph-3d.html` — 3D graph (standalone, served via Python)
- `D:\jerrys-brain\web\brain.html` — old knowledge graph (served via Python)
- `D:\jerrys-brain\web\brain-3d.html` — split-view with both in iframes
- `D:\jerrys-brain\web\serve.py` — Python HTTP server on port 5000
- `C:\Users\kevin\Desktop\Jerry-3D.bat` — one-click launcher (server + frameless window)
