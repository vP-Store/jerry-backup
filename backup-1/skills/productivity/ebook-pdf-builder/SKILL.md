---
name: ebook-pdf-builder
description: "Generate professional eBook PDFs from Markdown content. Single continuous-text PDF (not card decks). Covers content writing, cover image generation, premium HTML+CSS design, Playwright rendering, and QA."
version: 1.0.0
author: Jerry Smith
tags: [ebook, pdf, html-css, playwright, content, publishing]
---

# eBook PDF Builder

## Overview

Generate professional eBook PDFs from Markdown content. Unlike the Oracle Deck builder (6 PDFs per deck), this produces a **single continuous-text PDF** with chapters, a cover page, and premium typography.

Use this when the user wants an **eBook** (not an Oracle Deck). Common products: "Shadow Work for Beginners", "Inner Child Healing: An Introduction", "Anger as a Messenger".

## Workflow

### Step 1: Clarify the eBook

- What's the topic? (check master xlsx at `D:\jerrys-brain\vpdeDigital_Product_Master.xlsx` sheet "eBooks (Ideen)")
- **ALL eBooks are in English** (worldwide Etsy sales)
- Target: 20-30 pages, 5,000-7,000 words, €5.99-€7.99
- Warm, gentle, compassionate tone — direct address ("you"/"your")

### Step 2: Write the Full Content

Content is too large for a single `write_file` call (times out at ~15K chars). **Use chunked Python scripts instead:**

1. Create project folder: `D:\jerrys-brain\ebooks\<slug>\`
2. Write content in 3-6 Python scripts, each appending to the same `content.md`
3. Each script writes one chunk (3-5 pages) using `open(path, 'a')` mode
4. Never use heredoc in terminal (single quotes clash with apostrophes in English text)

**Content structure for 25-page eBook:**

```
Page 1:  Title page (title + subtitle)
Pages 2-3: Welcome / Introduction
Pages 4-5: Chapter 1
Pages 6-7: Chapter 2
Pages 8-9: Chapter 3
Pages 10-11: Chapter 4 (Toolkit)
Pages 12-17: Chapter 5 (30 Prompts, 3 per page = 6 pages)
Pages 18-19: Chapter 6 (Integration)
Pages 20-21: Chapter 7 (Challenges)
Pages 22-23: Chapter 8 (Daily Practices)
Page 24: Journal template page
Page 25: Closing Blessing + Cross-Selling
```

Use `<!-- Page N: Description -->` markers to split content for the parser.

### Step 3: Cover Image

Generate via `image_generate` tool (FAL backend):
- **Aspect ratio:** `portrait` (for A4 book cover)
- **Style:** Pastel watercolor, ethereal, warm, mystical
- **Prompt:** Include title concept, mood, colors (deep indigo + gold works well)

**CRITICAL — prevent hallucinated text in the image:**
AI image generators often hallucinate garbled text (e.g. "WOBETIACEE", random letter strings) into the image. Add an explicit anti-text clause to the prompt:
- Append: *"No text, no letters, no writing, no typography visible anywhere in the image."*
- The title and subtitle are overlaid in HTML/CSS, so the image MUST be purely visual.

**Verify the image has no text:**
After saving the image, use `vision_analyze` to check for baked-in text:
```
vision_analyze(image_url="cover.jpg", question="Does this image contain any text, letters, or writing? Or is it purely visual/illustration?")
```
If text is found, regenerate with a stronger anti-text prompt.

Save to project folder as `cover.jpg`.

**Cover replacement (existing project):** If the cover image is replaced, no need to regenerate the HTML template — just overwrite `cover.jpg` and re-run the build script. The build script base64-encodes the image at runtime, so it picks up the new file automatically.

### Step 4: Build HTML + Render PDF

Create `build_ebook.py` with these key components:

**Cover handling:** Embed cover image as **base64 data URI** in the HTML (file:// paths don't always resolve in Playwright):
```python
import base64
with open(COVER_PATH, "rb") as f:
    cover_b64 = base64.b64encode(f.read()).decode()
cover_data_uri = f"data:image/jpeg;base64,{cover_b64}"
```

**HTML Structure:**
- Cover page: `.cover-page` with background image + gradient overlay + title overlaid
- Content pages: `.page` divs with `page-break-after: always` and `overflow: hidden`
- Footer on each content page: "Title — Brand | Page N"

**CSS Design System (Premium):**
- Google Fonts: Playfair Display (headings), Cormorant Garamond (body), Dancing Script (accents)
- Colors: #1a1a2e (dark indigo), #c4a24a (gold), #f5f0e6 (cream background)
- Gold accent line dividers: `linear-gradient(to right, transparent, #c4a24a, transparent)`
- Gold bullet ◆ for lists
- Chapter headers in gold (#c4a24a)
- Cover: full-bleed background image + dark overlay (`rgba(26,26,46,0.7)`) + gold line

**Playwright PDF rendering:**
```python
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(f"file:///{html_path}", wait_until="networkidle", timeout=60000)
    page.pdf(path=PDF_PATH, width="210mm", height="297mm",
             margin={"top":"0","bottom":"0","left":"0","right":"0"},
             print_background=True)
    browser.close()
```

**CRITICAL:** Always set `margin={"top":"0","bottom":"0","left":"0","right":"0"}` — Chromium adds default print margins otherwise.

### Step 5: QA

Run the QA script to verify:
- Page count (should be 26 = 1 cover + 25 content)
- Cover image embedded
- All chapters present (Ch 1-8)
- All 30 prompts present
- Closing Blessing present
- Journal page present
- Branding (vpdeDigital) present
- Cross-selling link present
- No markdown artifacts (** leaks)
- Word count (~6,000+ words for 25 pages)

**Visual cover check (after first build):** Use `vision_analyze` on the rendered PDF cover page to confirm no hallucinated text is visible. The QA script detects image presence but cannot detect baked-in garbled text.

## Pitfalls

### 0. Cover Image Costs Real Money

**🚨 ALWAYS ask before generating a cover image.** `image_generate` uses FAL backend and costs per generation. Default to no-cost gradient covers instead:
```css
background: linear-gradient(135deg, #1a1a2e 0%, #0f3460 100%);
```
See `ebook-builder` skill for full color-scheme reference and universal build script with gradient support.

### 1. write_file/timeout for large content
Content >15K chars causes write_file to time out. **Always use chunked Python scripts** that append to the file. Each chunk = 3-5 pages = ~8KB.

### 2. Single-quote clash in terminal heredoc
English text has apostrophes (don't, can't, it's). These break `<< 'EOF'` heredocs in bash. Use Python scripts written via write_file instead.

### 3. Cover image rendering
- Use base64 data URI for cover background (most reliable in Playwright)
- Use `background-image` via inline style, NOT in CSS class (CSS `background` shorthand overrides inline)
- Add `background-size: cover; background-position: center;` in CSS class
- Cover page needs `overflow: hidden` like all pages

### 4. Page-break reliability
- Each `.page` div needs `overflow: hidden` AND `page-break-after: always` AND `break-after: page`
- Do NOT use `display: flex` on body/page containers — it breaks page-break in Chromium PDF
- Set explicit A4 dimensions: `width: 210mm; min-height: 297mm`

### 5. Content split regex
Content uses `<!-- Page N: Description -->` format. The regex to split:
```python
pages = re.split(r'<!-- Page \\d+[^>]*-->', text)
```
Skip the first element (pre-first-marker content, handled by cover in HTML).

### 6. AI hallucinated text in cover images (critical)
AI image generators (FAL, DALL-E, etc.) frequently hallucinate garbled text (random letter strings like "WOBETIACEE", partial titles, placeholder words) into generated images — especially portrait-format book covers. This text is baked into the pixels and visible even behind HTML overlays.

**Prevention:** Always include `No text, no letters, no writing, no typography visible anywhere in the image.` in the image prompt. Never assume the AI will omit text on its own.

**Detection:** Visual inspection with `vision_analyze` on the raw image OR on a rendered PDF page screenshot. The automated QA script detects image *presence* but cannot detect garbled text in the image.

**Fix if already happened:** Regenerate the image with a stronger anti-text prompt, overwrite `cover.jpg`, and re-run the build script. HTML rebuild is not needed — the cover image is read at build time.

## Related Skills

- `html-pdf-builder` — Oracle deck PDFs (card-based, 6 PDFs per deck). Shares Playwright rendering engine.
- `canva-mcp-designer` — Canva-based design for manual premium polish.
