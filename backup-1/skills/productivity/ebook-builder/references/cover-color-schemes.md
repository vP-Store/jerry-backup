# eBook Gradient Cover Color Schemes

Reference table for no-cost gradient covers. Each scheme uses two colors for the CSS `linear-gradient` and one accent color for gold-like accents.

## Table

| Theme | Gradient Start | Gradient End | Accent | Best for |
|-------|---------------|-------------|--------|----------|
| Default (Shadow Work) | `#1a1a2e` deep indigo | `#0f3460` midnight | `#c4a24a` gold | General purpose |
| Inner Child | `#2d1b2e` plum | `#d4a5b5` rose | `#e8b4c8` pink | Gentleness, nurture |
| Anger | `#1a0a00` near-black | `#c45a2a` burnt orange | `#d4883a` amber | Heat, fire |
| Sensitivity / HSP | `#1a1a2e` indigo | `#b8a9d4` lavender | `#c4a24a` gold | Depth, softness |
| Grief | `#0a0a1a` deep navy | `#6a8aaa` steel blue | `#8aaa6a` sage | Calm, mourning |
| Boundaries | `#0a1a0a` forest | `#4a8a7a` teal | `#6aaa8a` mint | Grounding, green |
| Burnout | `#1a1008` warm brown | `#9a7850` tan | `#d4a45a` honey | Warmth, rest |
| Nervous System | `#0a1a0a` pine | `#5a8a5a` sage | `#8aba7a` lime | Healing, renewal |
| Anxiety | `#0a0a2e` deep blue | `#6a9aba` sky blue | `#8abada` azure | Calm, peace |
| Emotions | `#1a0a2e` violet | `#daaa8a` peach | `#daaa6a` amber | Warmth, range |

## Usage

Add to `ebook_config.json`:
```json
{
  "slug": "example-slug",
  "title": "Example Title",
  "cover_gradient": "linear-gradient(135deg, #1a1a2e 0%, #0f3460 100%)",
  "cover_accent": "#c4a24a",
  "bg_color": "#f5f0e6"
}
```

The `bg_color` should match the light end of the gradient's complement — usually `#f5f0e6` (cream) or a tint of the accent.
