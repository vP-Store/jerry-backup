# Knowledge Comic Mode (from baoyu-visual-content)

> This mode was originally the standalone `baoyu-comic` skill (archived). Content preserved here.

## Overview

Create original knowledge comics with flexible art style × tone combinations. Best for educational content, biographies, tutorials, and "Logicomix-style" narratives.

## When to Use

User asks to create a knowledge/educational comic, biography comic, tutorial comic. Terms: "知识漫画", "教育漫画", "Logicomix-style".

## Art Style × Tone

| Dimension | Options |
|-----------|---------|
| **Art Style** | vector-flat, hand-drawn, watercolor, sketch, pixel-art, retro-comic, woodblock, ukiyo-e, cyberpunk, biro, stencil, manga, storybook, ink-wash, paper-cut, geometric, soviet-poster, museum, frutiger-aero, mappa-mundi, propaganda |
| **Tone** | playful, serious, inspirational, minimalist, philosophical, reportage |

Choose one art style and one tone. Provide as a comma-separated pair, e.g., "watercolor, philosophical".

## Output Structure

```
{output-dir}/
├── scene-01-{slug}/           # One directory per scene
│   ├── panel-1.png
│   ├── panel-2.png
│   ├── ...
│   └── prompt.md
├── scene-02-{slug}/
└── ...
└── outline.md
```

## Workflow

1. Detect reference images if supplied
2. Analyze source content (break into scenes, each covering one concept)
3. Confirm settings: art style + tone pair, layout (storyboard/comic-page/manga-page), aspect ratio, density
4. Generate outline with scene breakdown
5. Generate per-scene prompt files (mandatory before images)
6. Generate images via image_generate, download via curl
7. Finalize — organize scenes into output directory
