# Infographic Mode (from baoyu-visual-content)

> This mode was originally the standalone `baoyu-infographic` skill (archived). Content preserved here.

## Overview

Two dimensions: **Layout** (information structure) × **Style** (visual aesthetics). Freely combine any layout with any style.

## When to Use

User asks to create an infographic, visual summary, information graphic. Terms: "信息图", "可视化", "高密度信息大图".

## Options

| Option | Values |
|--------|--------|
| Layout | 21 options including: bento-grid, timeline, comparison, flowchart, hierarchy, matrix, cycle, venn, radial, pyramid, roadmap, table, list, cards, map, scatter, bar-chart, line-chart, pie-chart, network, freestyle |
| Style | 21 options including: craft-handmade, modern-clean, cyberpunk, data-viz, editorial, minimalist, corporate, playful, nature, vintage, neon, paper, glass, isometric, 3d, retro, tech, abstract, vibrant, monochrome, watercolor |
| Aspect | Named: landscape (16:9), portrait (9:16), square (1:1). Custom: any W:H ratio |

## Workflow

1. Analyze source content (data points, hierarchy, narrative)
2. Confirm settings: layout, style, aspect ratio, density
3. Generate structured content template
4. Generate prompt file (mandatory before image)
5. Generate infographic via image_generate, download via curl
6. Finalize — save with structured content reference for reproducibility
