---
name: ebook-builder
description: Build professional PDF eBooks for Etsy/Shopify. Content writing, gradient or user-provided cover, HTML+CSS layout, Playwright PDF rendering, and QA — for text-heavy A4 digital books with chapters, prompts, journal pages, and closing blessings.
version: 2.1.0
author: Jerry Smith
metadata:
  hermes:
    tags: [ebook, pdf, etsy, digital-product, content, html-css, playwright]
    related_skills: [html-pdf-builder, beth-qa-agent, affirmation-cards-builder]
---

# eBook Builder — PDF Digital Products for Etsy

## Overview

Build professional PDF eBooks for worldwide Etsy/Shopify sale. The workflow covers:

1. **Content writing** — 20-30 page thematic eBook with chapters, exercises, journal pages
2. **Cover image generation** via `image_generate` tool (pastel watercolor style)
3. **HTML+CSS→PDF rendering** via Playwright/Chromium
4. **QA** — automated page count, word count, chapter/prompt completeness checks

**Critical rule:** ALL eBooks for Etsy MUST be in English (worldwide sale). The Master xlsx may list German work titles — the deliverable is always English.

---

## Content Structure (25-page standard)

| Page | Section | Notes |
|------|---------|-------|
| 1 | **Cover** | Full-bleed image + title + subtitle + gold line |
| 2 | **Title Page** | Full title, subtitle, tagline, copyright |
| 3-4 | **Welcome / Introduction** | What this guide is, how to use it, gentle warning |
| 5-6 | **Chapter 1** | Foundational concepts (2 pages) |
| 7-8 | **Chapter 2** | Deeper theory (2 pages) |
| 9-10 | **Chapter 3** | Recognition/signals (2 pages) |
| 11-12 | **Chapter 4** | Tools/Practices (2 pages) |
| 13-18 | **Chapter 5** | Exercises/Prompts (6 pages, ~30 prompts) |
| 19-20 | **Chapter 6** | Integration (2 pages) |
| 21-22 | **Chapter 7** | Common challenges (2 pages) |
| 23-24 | **Chapter 8** | Daily practices (2 pages) |
| 25 | **Journal Page** | Blank template with writing lines |
| 26 | **Closing Blessing** | Final message + cross-sell link |

Tone: warm, compassionate, direct ("you"/"your"). Short paragraphs. Gentle but not fluffy.

---

## Content File Format

Content is written as Markdown with page markers:

```
<!-- Page 1: Title Page -->
# Full Title Here
Content...

<!-- Page 2: Welcome -->
# Chapter Title
More content...
```

`build_ebook.py` splits on `<!-- Page (\d+)[^>]*-->` to extract pages.

---

## Cover: Always Ask First!

**🚨 CRITICAL RULE:** `image_generate` costs real money per generation (FAL backend). NEVER generate a cover image without asking the user for budget approval first. Say: "Cover-Bild kostet via FAL — ist das okay oder soll ich ein HTML-Gradient-Cover machen?"

Prefer **no-cost gradient covers** (see below) unless the user explicitly requests a generated image.

### Option A: No-Cost Gradient Cover (Default)

Create a gradient cover with pure CSS — no image generation needed:

```python
COVER_GRADIENT = "linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%)"
COVER_ACCENT = "#c4a24a"  # gold
```

Cover HTML structure:
```html
<div class="cover-page" style="background: linear-gradient(135deg, #1a1a2e, #0f3460);">
    <div class="cover-accent-line"></div>
    <div class="cover-title">{Title}</div>
    <div class="cover-subtitle">{Subtitle}</div>
    <div class="cover-tagline">"Your journey begins here."</div>
</div>
```

**Color schemes per theme:**
| Theme | Gradient | Accent |
|-------|----------|--------|
| Inner Child | `#2d1b2e → #d4a5b5` | `#e8b4c8` pink |
| Anger | `#1a0a00 → #c45a2a` | `#d4883a` amber |
| Sensitivity | `#1a1a2e → #b8a9d4` | `#c4a24a` gold |
| Grief | `#0a0a1a → #6a8aaa` | `#8aaa6a` sage |
| Boundaries | `#0a1a0a → #4a8a7a` | `#6aaa8a` teal |
| Burnout | `#1a1008 → #9a7850` | `#d4a45a` warm |
| Nervous System | `#0a1a0a → #5a8a5a` | `#8aba7a` green |
| Anxiety | `#0a0a2e → #6a9aba` | `#8abada` sky |
| Emotions | `#1a0a2e → #daaa8a` | `#daaa6a` amber |

### Option C: User-Provided Grok Cover (Preferred When Available)

The user makes cover images externally with **Grok** (included in their subscription). When they provide a `cover.jpg`:
- Just drop it into the eBook directory
- Run `python build_ebook.py` — builder auto-detects it
- **Do NOT generate images yourself** via `image_generate` unless explicitly asked

### Cover Verification

When a user provides a cover image, always vision-check it for hallucinated text (e.g. garbled words like "WOBETIACEE" baked into the image). If present, ask the user to remake it via Grok. Never use `image_generate` (FAL) — it costs extra money and is not part of the user's subscription.

---

## HTML+CSS Template

Key CSS specs for A4 eBook:

```css
.page {
    width: 210mm;
    height: 297mm;
    padding: 25mm 28mm;
    overflow: hidden;
    page-break-after: always;
    break-after: page;
    position: relative;
    background: #f5f0e6;
}
```

- **Cover page** (`#1a1a2e` dark background) with `::before` gradient overlay for text readability
- **Body font**: Cormorant Garamond 11.5pt, line-height 1.6
- **Headings**: Playfair Display 22pt/16pt/13pt
- **Gold accents**: `#c4a24a` for h2 and hr dividers
- **Footer**: `position: absolute; bottom: 8mm;` — "Title — Brand | PageNumber"
- **Google Fonts**: Playfair Display + Cormorant Garamond (loaded via `<link>`)

---

## PDF Rendering (Playwright)

```python
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(f"file:///{html_path}", wait_until="networkidle")
    page.pdf(
        path=pdf_path,
        width="210mm",
        height="297mm",
        margin={"top": "0", "bottom": "0", "left": "0", "right": "0"},
        print_background=True
    )
    browser.close()
```

**Critical:** Zero margins are REQUIRED — Chromium adds ~10mm default margins that split every page into 2. Always set `margin={"top":"0","bottom":"0","left":"0","right":"0"}`.

---

## QA Checklist

Run `qa_ebook.py` after each build. Checks:

| Check | Method |
|-------|--------|
| Page count | `len(doc) == expected` (26 for full book) |
| Cover image | `len(doc[0].get_images()) > 0` |
| Empty pages | Text + image check on each page |
| Chapter presence | String search in full extracted text |
| 30 prompts | Regex `^N. ` at line start (multiline) |
| Closing Blessing | String search |
| Branding | "vpdeDigital" |
| Cross-sell | "vp-store.de" or "oracle deck" |
| Total words | Should exceed 5000 for 25 pages |
| File size | Should exceed 500KB (image included) |

---

## Related Files

This skill ships with reusable resources:

| File | Purpose |
|------|---------|
| `scripts/build_universal.py` | Drop-in builder for any eBook — gradient or image cover, config-driven |
| `scripts/qa_ebook.py` | Automated QA: page count, chapters, prompts, branding |
| `references/shadow-work-build-example.md` | Full build example from first eBook |
| `references/cover-color-schemes.md` | 10 gradient color schemes for no-cost covers |

---

## When to Use vs. html-pdf-builder

| This skill | html-pdf-builder |
|------------|-----------------|
| A4 text eBooks | Oracle Decks (6 PDFs, cards in 89×127mm, etc.) |
| Chapters + Prompts | Cards + Rituals + Journal |
| Single PDF | 6 PDFs per deck |
| Cover image on page 1 | No cover PDF |

---

## Mass Production: Multiple eBooks at Once

When the user asks for ALL eBooks from the Master xlsx (`vpdeDigital_Product_Master.xlsx` sheet `eBooks (Ideen)`):

### 🚨 Cost-Saving Rule: Do NOT Use Parallel Subagents

Parallel `delegate_task` with 3+ subagents is **extremely token-expensive** — each subagent gets a full system prompt + context independently. Always process eBooks **1 by 1, sequentially**. It takes longer but costs much less, and the user has time.

### Step 1: Config-Driven Universal Builder

Place `build_universal.py` in `D:\\jerrys-brain\\ebooks\\` — it reads an `ebook_config.json` per project:
```json
{
  "slug": "inner-child-healing-an-introduction",
  "title": "Inner Child Healing: An Introduction",
  "cover_gradient": "linear-gradient(135deg, #2d1b2e 0%, #d4a5b5 100%)",
  "cover_accent": "#e8b4c8",
  "bg_color": "#faf0f5",
  "page_count": 20,
  "subtitle": "Reconnect with the Youngest Parts of You",
  "tagline": "Your journey to healing begins here."
}
```

### Step 2: Write Content + Build — 1 eBook at a Time

For each eBook (sequentially, one after another):

1. Copy `build_universal.py` into the eBook directory as `build_ebook.py`
2. Write `content.md` with `<!-- PAGE N -->` markers
3. Check if user has provided a `cover.jpg` (from Grok externally)
   - If YES → `build_ebook.py` auto-detects it and embeds as image cover
   - If NO → `build_ebook.py` uses the gradient cover from config (no cost)
4. Run `cd {dir} && python build_ebook.py`
5. Verify the PDF was created

### Step 3: When User Provides Grok Covers

The user makes cover images externally with Grok (in their subscription). When they drop a `cover.jpg` into an eBook directory:
- Rebuild just that one PDF: `cd {dir} && python build_ebook.py`
- The builder auto-detects the image and uses it instead of the gradient

### Step 4: Verify All PDFs

```bash
for d in /d/jerrys-brain/ebooks/*/; do
  pdf=$(ls "$d"/*_PREMIUM.pdf 2>/dev/null)
  [ -n "$pdf" ] && echo "✅ $(basename $d)" || echo "❌ $(basename $d)"
done
```

---

## Build Script: Universal Pattern

Permanent location: `D:\jerrys-brain\ebooks\build_universal.py`

Key features:
- Detects `cover.jpg` → image cover; missing → gradient cover (no-cost)
- Reads `ebook_config.json` for title, subtitle, tagline, colors
- Uses Playwright with **zero margins** (critical!)
- Google Fonts: Playfair Display (headings), Cormorant Garamond (body), Dancing Script (accents)
- Gold accent color from config
- Footer on every content page: "Title — vpdeDigital | Page N"
- Cover has NO footer (automatic via CSS `.cover-page .page-footer { display: none; }`)
