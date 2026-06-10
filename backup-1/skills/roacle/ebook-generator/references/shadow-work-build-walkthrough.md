# Shadow Work for Beginners — Complete Build Walkthrough

First ebook produced with the ebook-generator pipeline. All lessons learned here.

## Timeline

1. **Content**: Wrote 25 pages of "Shadow Work for Beginners" content in English
   - 8 chapters + 30 prompts + journal + closing + resources
   - Warm, gentle, direct-address tone ("you")
   - Originally had 25 PAGE markers but content was unevenly distributed

2. **Content restructure (v2)**: Rewrote content.md to fix near-empty pages
   - Moved from `<!-- Page N: Title -->` to `<!-- PAGE N -->` (ALL CAPS, no colon)
   - Each page targeted 250-400 words for A4
   - ZERO text before the first `<!-- PAGE 1 -->` marker
   - Combined small sections, split long chapters

3. **Cover generation**: `image_generate` (FAL/Flux) — pastel watercolor style
   - Cost: EXTRA (not included in Nous subscription — Scott confirmed "die haben extra geld gekostet")

4. **Premium PDF build**: `build_premium.py` → HTML → Playwright Chromium → PDF
   - Base64-embedded cover image (1MB data URI)
   - Premium CSS: gold accents (#c4a24a), Playfair Display headings, Cormorant Garamond body
   - Cover: full-bleed image + dark gradient overlay + gold accent line
   - A4 format with zero margins, `overflow: hidden` on every page

5. **QA**: Python script checks page count, cover image, chapters, prompts, branding
   - QA passed: 26 pages (1 cover + 25 content), 0 errors, 0 warnings

6. **Generator creation**: `generate_ebook.py` with `_templates/`
   - `--init "Name"` creates directory + copies parametrized templates
   - `--build slug` runs build + QA
   - Templates stored in `D:\jerrys-brain\ebooks\_templates\`

## Page Structure (25 Content + 1 Cover = 26 PDF pages)

| PDF Page | Content | Words | Notes |
|----------|---------|-------|-------|
| 1 | Cover (image + overlay) | 41 | Full-bleed pastel watercolor + gradient |
| 2 | Title + Welcome | 235 | H1 + subtitle + intro + copyright |
| 3 | Why Shadow Work Matters | 235 | Benefits, warning, call to start |
| 4 | Ch1: Origins of the Shadow | 333 | Jung, personal/collective shadow |
| 5 | Western Culture + Daily Life | 281 | Triggers, projection, dreams |
| 6 | Ch2: How Shadow Forms | 348 | 7 sources of shadow formation |
| 7 | Shadow Grows in Dark + Cost | 327 | Repression cost, good news |
| 8 | Ch3: Recognizing Shadow | 305 | 7 signals |
| 9 | Relationships + Trigger Log | 270 | Exercise + layers of recognition |
| 10 | Ch4: Toolkit (Journaling) | 304 | Tools 1-3 |
| 11 | Body, Dreams, Compassion | 262 | Tools 4-6, practice rhythm |
| 12 | Ch5: Intro + Prompts 1-10 | 212 | First 10 prompts |
| 13 | Prompts 11-20 | 179 | |
| 14 | Prompts 21-30 | 151 | |
| 15 | Working with Prompts | 212 | How to handle hard prompts |
| 16 | Deepening Practice | 243 | Variations + ritual |
| 17 | What to Expect | 228 | Resistance, memories, emotions |
| 18 | Ch6: Integration (4 Steps) | 293 | Recognition → Integration |
| 19 | Integration Ritual + Timeline | 244 | Step-by-step ritual |
| 20 | Ch7: Challenges 1-2 | 261 | Resistance + overwhelm |
| 21 | Challenges 3-5 | 286 | Inner critic, relationships, feeling worse |
| 22 | Ch8: Morning + Micro Practices | 271 | Pause, check-in, curiosity switch |
| 23 | Weekly + Monthly + Container | 269 | Integration review, paradox |
| 24 | Journal Page | 59 | Writing lines (intentionally empty) |
| 25 | Closing Blessing | 220 | Blessing + quote |
| 26 | Resources + Imprint | 230 | Cross-sell, about author, Carl Jung quote |

## Key Files Generated

```
D:\jerrys-brain\ebooks\shadow-work-for-beginners\
├── content_v2.md           ← V2 after restructuring (source)
├── content.md              ← Same as v2 (symlink/copy)
├── cover.jpg               ← Pastel watercolor cover (1MB)
├── build_premium.py        ← Hardcoded build script (prototype)
├── build_ebook.py          ← Template-based build script
├── qa_ebook.py             ← QA script
├── ebook_premium.html      ← Generated HTML (1.4MB with embedded cover)
├── _vision_test/           ← QA screenshots (4 pages)
├── Shadow_Work_for_Beginners_PREMIUM.pdf  ← FINAL PDF (2.1MB)
├── write_content_p*.py     ← Write scripts (temporary)
└── canva_premium.py        ← Canva MCP attempt (didn't work via subprocess)
```

## Cost Log

| Action | Count | Cost |
|--------|-------|------|
| image_generate (cover) | 1 | FAL credits (extra) |
| image_generate (10 test covers) | 10 | FAL credits (extra!) |
| vision_analyze (cover test) | 1 | Nous subscription |
| vision_analyze (4 QA pages) | 4 | Nous subscription |
| LLM calls (content creation) | ~50 | Nous subscription |
| Playwright PDF render | 3 | 0 (local) |
