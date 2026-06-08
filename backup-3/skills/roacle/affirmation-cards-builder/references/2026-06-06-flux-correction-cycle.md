# FLUX Template Correction Cycle (2026-06-06)

## Background
Scott wanted a birth affirmation deck with FLUX-quality cards. The first FLUX image (XtrGRvbtgLOXZKSUu5RQe_aJFFvD6e.png) was beautiful but had the body text baked in. The goal was to make a reusable template where body text could be swapped.

## The Four Failed Iterations

### Iteration 1: "Used FLUX colors, not the FLUX image"
- **What I did:** Analyzed FLUX card colors with PIL, updated fpdf2 color palette to match, rendered everything with EB Garamond + glow layers
- **Scott said:** "du hast einfach die alten karten gemacht du solltest das was du mit flux erschaffen hast übernehmen"
- **Why it failed:** User wanted the actual FLUX-generated typography/borders/ornaments, not a fpdf2 recreation

### Iteration 2: "Cropped FLUX image"
- **What I did:** Cropped FLUX image from 576x1024 to 576x822 (A5 aspect ratio 0.7), used as card background with cover rectangle over body text
- **Scott said:** "das ist nicht das flux templete" + "was ist da schief gelaufen?"
- **Why it failed:** Cropping removed the gold border elements and distorted the layout

### Iteration 3: "Uncropped FLUX + cover rectangle"
- **What I did:** Used uncropped FLUX image (576x1024, placed with h=150), added cream cover rectangle from 75-111mm to hide old body text
- **Scott said:** "du hast schonmal die richtige karte aber den neuen text hast du da einfach in einem hässlichen block reinkopiert"
- **Why it failed:** The solid-color cover rectangle (RGB 212,195,163) was visible as a block on the FLUX card's gradient background

### Iteration 4: "No cover, text over old text"
- **What I did:** Removed cover rectangle, rendered new body text at exact position of old FLUX text (102-115mm)
- **Scott said:** "auf jeder karte steht stark und fähig mein kin zur welt zu bringen"
- **Why it failed:** Old FLUX body text was still in the template image, showing through

### Iteration 5 (definitive): "Clean FLUX template, no body text"
- **What I did:** Generated a NEW FLUX image with "I AM" + gold divider + empty cream space (no body text). Placed with h=150 (auto width). No cover needed. Rendered body text centered in the empty area.
- **Scott said:** (working — no rejection)
- **Why it worked:** Clean template had nothing to cover, no old text to show through

## Key Technical Details

### The fpdf2 image() stretching bug
```python
# WRONG — stretches image:
pdf.image(path, x, y, w=105, h=150)  # 576x1024 → distorted to 105x150

# CORRECT — maintains aspect ratio:
pdf.image(path, x, y, h=150)  # auto-width = 84.4mm, centered in 105mm card
```

### Body text positioning (clean template)
- Empty area spans from ~48mm (below divider) to ~134mm (above bottom gold)
- Safe body text range: 60-120mm from card top
- Font: EB Garamond Regular, 11.5pt
- Centered horizontally at BODY_CENTER_X = MARGIN_X + 52.5

### Text slice index by language
- "ICH BIN " = 8 chars: `body = text[8:]`
- "I AM " = 4 chars: `body = text[4:]`

## How to Replicate Cleanly
1. Generate FLUX with image_generate — prompt must say "no body text, just HEADING + divider + empty space"
2. Save as `images/flux_clean_template.png`
3. In build script: `pdf.image(path, x, y, h=CARD_H)` — height only, auto width
4. No cover rectangle
5. Render body text at 60-120mm with EB Garamond 11.5pt
6. Grid (A4 3×3) keeps full fpdf2 rendering
