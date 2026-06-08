---
name: baoyu-visual-content
description: "Three visual content modes from the baoyu project: article illustrations, knowledge comics, and infographics. Shared pipeline: content analysis, reference extraction, image generation via image_generate tool."
version: 1.0.0
author: 宝玉 (JimLiu), ported by Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [baoyu, visual-content, image-generation, illustration, comic, infographic]
    related_skills: [claude-design, popular-web-designs]
---

# Baoyu Visual Content — Three Modes

This umbrella skill consolidates three baoyu visual content modes (article illustration, knowledge comic, infographic) formerly maintained as separate skills. They share a common pipeline (content analysis → reference extraction → image_generate → write files) but differ in layout and output structure.

> **Note:** `baoyu-article-illustrator` (active) and `baoyu-comic` + `baoyu-infographic` (archived as absorbed) were merged here. The `baoyu-article-illustrator` skill's original content is preserved at `references/article-illustrator.md` with its supporting references still in the source directory.

## Mode Selection

| Mode | SKILL.md | Best For | Archive Status |
|------|----------|----------|----------------|
| **Article Illustrator** | `references/article-illustrator.md` | Visualizing article content with Type × Style × Palette dimensions | Active (original skill retained, referenced here) |
| **Knowledge Comic** | `references/knowledge-comic.md` | Educational, biography, tutorial comics | **Archived** — content preserved in reference |
| **Infographic** | `references/infographic.md` | Data visualization with 21 layouts × 21 styles | **Archived** — content preserved in reference |

## Common Pipeline (All Modes)

1. **Content intake** — Read article/file/pasted text
2. **Reference extraction** — Analyze reference images via `vision_analyze` (if provided)
3. **Analysis** — Determine content type, structure, and optimal positions
4. **Outline** — Plan illustrations/comic pages/infographic sections
5. **Generation** — Use `image_generate(prompt=..., aspect_ratio=...)` for each visual
6. **Finalize** — Write files, insert references into source content

All modes use `image_generate` (FAL FLUX 2 Klein 9B default) which is prompt-only — no reference image support. Reference image traits must be extracted as text descriptions and embedded in prompts.

## Article Illustrator Mode

The richest mode: **Type × Style × Palette** three-dimensional design space.

**Types:** infographic, scene, flowchart, comparison, framework, timeline
**Styles:** 20+ including minimal-flat, sci-fi, hand-drawn, editorial, scene, poster, notion, blueprint, watercolor, elegant
**Palettes:** macaron, warm, neon, or style-default

Workflow: content analysis → outline → per-illustration prompt → `image_generate` → download → insert into article.

Full details: load `skill_view(name="baoyu-article-illustrator")` or `skill_view(name="baoyu-visual-content", file_path="references/article-illustrator.md")`

## Knowledge Comic Mode

Create educational/instructional comics as storyboard-style multi-panel layouts.

Each scene covers one key concept. Output: one image per scene (comic-style panel), saved with prompts for reproducibility.

Full details: `skill_view(name="baoyu-visual-content", file_path="references/knowledge-comic.md")`

## Infographic Mode

Two dimensions: **Layout** (information structure: bento-grid, timeline, comparison, flowchart, hierarchy, matrix, cycle) × **Style** (visual aesthetics: craft-handmade, modern-clean, cyberpunk, data-viz, editorial, minimalist).

Full details: `skill_view(name="baoyu-visual-content", file_path="references/infographic.md")`

## Pitfalls (All Modes)

1. **Data integrity** — never summarize or alter source statistics
2. **Strip secrets** — scan for API keys before writing any file
3. **No literal metaphors** — visualize the underlying concept, not the metaphor
4. **Prompt files are mandatory** — no image generation without a saved prompt file
5. **image_generate returns URL, not file** — always download via curl/terminal
6. **No backend selection from agent** — image_generate uses whatever model the user configured
7. **Aspect ratios map to enum** — landscape(16:9), portrait(9:16), square(1:1)
