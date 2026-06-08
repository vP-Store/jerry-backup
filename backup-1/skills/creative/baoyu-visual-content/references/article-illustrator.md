# Article Illustrator Mode (from baoyu-visual-content)

> This mode was originally the standalone `baoyu-article-illustrator` skill. It remains active on disk for backward compatibility. Load with `skill_view(name="baoyu-article-illustrator")` for the full reference with all linked support files.

## Type × Style × Palette Dimensions

| Dimension | Controls | Examples |
|-----------|----------|----------|
| **Type** | Information structure | infographic, scene, flowchart, comparison, framework, timeline |
| **Style** | Rendering approach | notion, warm, minimal, blueprint, watercolor, elegant |
| **Palette** | Color scheme (optional) | macaron, warm, neon — overrides style's default colors |

## Types

| Type | Best For |
|------|----------|
| `infographic` | Data, metrics, technical |
| `scene` | Narratives, emotional |
| `flowchart` | Processes, workflows |
| `comparison` | Side-by-side, options |
| `framework` | Models, architecture |
| `timeline` | History, evolution |

## Workflow Summary

1. Detect reference images (vision_analyze → extract traits)
2. Analyze content (type, purpose, core arguments, positions)
3. Confirm settings (use clarify; ask type/density/style/palette/language)
4. Generate outline.md
5. Generate per-illustration prompt files (mandatory before images)
6. Generate images via image_generate, download via curl
7. Finalize — insert `![desc](relative-path.png)` into source
