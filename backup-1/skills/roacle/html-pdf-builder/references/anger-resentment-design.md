# Anger & Resentment Release Oracle — Design System

## Overview
This deck uses a bolder, warmer design variant compared to the v3 Anxiety Relief standard. Suitable for anger, resentment, shadow work, and boundary-setting themes.

## Origin
Reverse-engineered from existing PDFs (no Markdown sources existed). Claude generated 1:1 HTML replicas from PyMuPDF analysis. HTML files saved under `Rick Sanchez/anger-resentment-html/`.

## 6-PDF Structure

| PDF | HTML File | Format | Pages | 
|-----|-----------|--------|-------|
| Product v3 | 06_ProductV3.html | 89×127mm (compact) | 33 |
| Welcome Guide | 01_WelcomeGuide.html | A5 | 3 |
| Gentle Ritual Companion | 02_RitualCompanion.html | A4 | 6 |
| 30-Day Journal | 04_Journal.html | A4 | 42 |
| Closing Blessing | 03_ClosingBlessing.html | A4 | 1 |
| Print Guidebook | 05_PrintGuidebook.html | A4 | 38 |

## Color Palette

| Role | Hex | Usage |
|------|-----|-------|
| Primary Red | `#A84848` | Header bars, labels, section headers (Journal, Print) |
| Gold/Amber | `#C4A24A` | Diamond ornaments, bold labels, decorative rules |
| Cream BG (light) | `#F5F0E6` | Welcome Guide background |
| Cream BG (medium) | `#F2EBE3` | Closing Blessing background |
| Cream BG (card) | `#F7F0E6` | Journal background |
| Dark Text | `#2A2A2A` / `#2E1E18` / `#2A1A14` | Titles and body text (warm dark) |
| Mid Text | `#5A5A5A` / `#6B5C54` / `#9A8878` | Footers, labels, secondary text |
| Circle Tan | `#C8B49A` / `#D4B5A0` / `#D9C4B5` | Decorative blobs, quote boxes, thank-you box |
| Circle Blue-Gray | `#B8C0CC` | Divider page blobs |
| Rule Color | `#D8CECC` / `#D6C8B8` / `#B0978A` | Horizontal separators |
| Light Text on Red | `#F7F0E6` | Text on red header backgrounds |

### Theme Section Colors (Product v3 & Print)

| Theme | Background | Label Color |
|-------|-----------|-------------|
| Honouring Your Anger | `#EDD8D8` / `#F7EAED` | `#9B5555` / `#B85050` |
| Understanding the Root | `#E4DCF0` / `#F0EBE2` | `#7060A0` / `#8A7850` |
| Expressing Safely | `#EDE4D4` / `#F5EDE4` | `#9A8050` / `#C08040` |
| Releasing Resentment | `#D8E0EC` / `#E5EEE8` | `#5878A0` / `#507858` |
| Making Peace | `#D4E8E0` / `#E5EAF2` | `#488070` / `#6878A8` |

## Typography

| Element | Font | Size | Weight | Style |
|---------|------|------|--------|-------|
| Cover title | EB Garamond / Georgia | 46-56px | 700 | Bold + Italic mix |
| Card title (compact) | Georgia | 32px | 700 | Italic |
| Card title (print) | Jost | 28px | 600 | Normal |
| Theme label | Arial / Jost | 9-9.5px | 400 | Uppercase, spaced |
| Affirmation / Quote | EB Garamond / Georgia | 13.5-17px | 400 | Italic |
| REFLECT label | Arial | 9px | 400 | Uppercase, spaced |
| Prompt text | Georgia / Jost | 13.5-14.5px | 400 | Normal |
| Body text | EB Garamond / Georgia | 14-16px | 400 | Italic (welcome letter) |
| Footer | Arial / Jost | 9-12px | 300-400 | Italic |

## Layout Conventions

### Product v3 (Compact, 89×127mm — 560px CSS)
- Section label (top, colored per theme)
- Concentric circle icon (center)
- Card title (center, italic)
- Dot divider (─ ● ─)
- Quote in italics
- Dot divider
- "R E F L E C T" label
- 4 bullet questions with ◆ prefix

### Journal (A4 — 794px CSS)
- Red header bar (`#A84848`) on each page
- Gold diamond corner brackets (◆)
- Card pages: title → diamond divider → "What does this card want to say to you today?" → 24 writing lines
- Writing lines: 30px height each, #D6C8B8 borders
- "My thoughts · My space · My truth" label bottom-left
- Page number footer (bottom-right)

### Welcome Guide (A5 — 559×794px CSS)
- Decorative cream circles (blobs) in background
- Simple typography, no header bar
- "W e l c o m e  L e t t e r" eyebrow
- Begins with "Dear One Carrying Anger,"
- Numbered step circles (1-5) for practice section

### Ritual Companion (A4 — 620px CSS)
- EB Garamond font
- Decorative circles top-left/bottom-right alternating
- Header: "R I T U A L  X  O F  4"
- Time pill badge (rounded)
- Quote box with cream background
- Short center divider + full-width rule
- Numbered steps with circled numbers (1-5)

### Print Guidebook (A4 — 620px CSS)
- Dark cover page (inverted, `#3A2C22` background)
- Each card: theme label + underline + card number → title → quote → "Reflect" label → bullet list
- Section divider pages between themes
- Theme color dots in contents page
- Per-theme card colors (Honour: #B85050, Root: #8A7850, etc.)

### Closing Blessing (A4 — 620px CSS)
- Decorative circles (top-left, bottom-right)
- Dot circle with "· · ·" 
- "Dear Burning Heart," opening
- Thank-you box with rounded corners (`#D9C4B5` background)

## 5 Healing Themes

| # | Theme | Cards | Description |
|---|-------|-------|-------------|
| 1 | Honouring Your Anger | 6 | Validating anger as a real and worthy signal |
| 2 | Understanding the Root | 5 | Finding what the anger is really protecting |
| 3 | Expressing Safely | 6 | Moving anger through your body without harm |
| 4 | Releasing Resentment | 5 | Putting down the weight carried long enough |
| 5 | Making Peace | 6 | Moving toward freedom on your own terms |

Total: 28 cards

## Key Differences from v3 Standard (Anxiety Relief)

| Aspect | Anger & Resentment | v3 Standard (Anxiety) |
|--------|-------------------|----------------------|
| Salutation | "Dear One Carrying Anger" / "Dear Burning Heart" | "Dear Worried Heart" |
| Bullet style | ◆ diamond, N (ZapfDingbats), • dot | x bullet |
| Color mood | Bold reds, golds, crisp sections | Soft pastels, cream, gentle |
| Header bar | Red strip (`#A84848`) on Journal | No header bar |
| Decorations | Decorative circles/blobs | Gold frames with diamond corners |
| Welcome format | 3 pages with blob decorations | A5 letter format |
| Journal writing | 24 writing lines per page | Journaling space with prompts |
| Print version | 38 pages with section dividers | Not always included |
| Card page (compact) | Section label + icon + dot dividers | Theme + title + affirmation + prompts |
