"""
Reusable force layout for graph visualization.
Takes graph.json (networkx JSON format), produces positioned nodes.
"""

import json, math, random
import numpy as np

def compute_force_layout(graph_path, iterations=300, target_scale=400, seed=42):
    """
    Compute 3D force-directed layout for a graph.
    
    Args:
        graph_path: path to graph.json (networkx format: {nodes: [{id,...}], links: [{source,target}]})
        iterations: force layout iterations
        target_scale: scale final positions so max extent = this value
        seed: random seed
    
    Returns:
        fn_out: list of dicts [{id, x, y, z, color, ...}]
        fl_out: list of dicts [{s, t}]
    """
    with open(graph_path, 'r') as f:
        data = json.load(f)
    
    nodes, links = data['nodes'], data['links']
    random.seed(seed)
    
    # === INITIAL POSITIONS ===
    pos = {}
    for node in nodes:
        theta = random.random() * 2 * math.pi
        phi = math.acos(2 * random.random() - 1)
        r = 400 + random.random() * 200  # wide initial sphere
        pos[node['id']] = np.array([
            r * math.sin(phi) * math.cos(theta),
            r * math.sin(phi) * math.sin(theta),
            r * math.cos(phi)
        ])
    
    ids = list(pos.keys())
    n_nodes = len(ids)
    
    # === FORCE ITERATIONS ===
    for iteration in range(iterations):
        forces = {nid: np.zeros(3) for nid in pos}
        
        # Repulsion: random pairs (covers ALL nodes, not just first N)
        for _ in range(3000):
            i = random.randint(0, n_nodes - 1)
            j = random.randint(0, n_nodes - 1)
            if i == j: continue
            a, b = ids[i], ids[j]
            diff = pos[a] - pos[b]
            dist = max(np.linalg.norm(diff), 1)
            force = diff / dist * 300 / (1 + dist * 0.01)
            forces[a] += force
            forces[b] -= force
        
        # Attraction along edges
        for l in links:
            if l['source'] in pos and l['target'] in pos:
                diff = pos[l['target']] - pos[l['source']]
                dist = np.linalg.norm(diff)
                if dist > 0.1:
                    force = diff / dist * (dist - 180) * 0.03
                    forces[l['source']] += force
                    forces[l['target']] -= force
        
        # Anti-gravity (push nodes near center outward)
        for nid in pos:
            dist = np.linalg.norm(pos[nid])
            if dist < 200:
                forces[nid] += pos[nid] / max(dist, 1) * 3.0 * (1 - dist / 200)
        
        # Apply with damping
        damping = 0.3 * (1 - iteration / 400)
        for nid in pos:
            pos[nid] += forces[nid] * damping
    
    # === SCALE ===
    extent = max(np.max(np.abs(pos[nid])) for nid in pos)
    scale = target_scale / extent
    for nid in pos:
        pos[nid] *= scale
    
    # === BUILD OUTPUT ===
    import colorsys
    cc = []
    communities = set(n.get('community', 0) for n in nodes)
    for i in range(max(communities) + 1):
        h, s, l = i / max(1, max(communities)), 0.75, 0.55
        r, g, b = colorsys.hls_to_rgb(h, l, s)
        cc.append(f'#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}')
    
    fn_out = []
    for n in nodes:
        c = n.get('community', 0)
        p = pos.get(n['id'], np.zeros(3))
        fn_out.append({
            'id': n['id'],
            'n': n.get('label', n['id'])[:30],
            'c': c,
            'cl': cc[c % len(cc)],
            't': n.get('file_type', ''),
            'x': round(float(p[0]), 1),
            'y': round(float(p[1]), 1),
            'z': round(float(p[2]), 1)
        })
    
    fl_out = [{'s': l['source'], 't': l['target']} for l in links]
    
    return fn_out, fl_out
