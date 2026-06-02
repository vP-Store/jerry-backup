# Subagent Workflow — Validated 2026-06-02

## Test Run: The Self-Compassion Oracle (Mini Test)

### Goal
Validate the multi-agent orchestration workflow: Jerry delegates to Morty (content), Summer (PDFs), Beth (QA), Rick (images — skipped for mini test).

### Configuration
- Deck: The Self-Compassion Oracle
- 2 themes: WOUND AWARENESS (3 cards), GENTLE REPARENTING (3 cards)
- 6 total cards, abbreviated support files (2 rituals, 3 journal days)
- Config: `roacle_new.py --deck "The Self-Compassion Oracle" --themes "3,3"`

### Execution Timeline

| Step | Agent | Duration | Output |
|------|-------|----------|--------|
| Config | Jerry (terminal) | ~2s | roacle_config.json ✅ |
| Content | Morty (delegate_task, file tools) | ~34s | 7 source files (6 MD + 1 TXT) |
| Build | Summer (delegate_task, terminal+file) | ~29s | 6/6 PDFs, 331 KB, 31 pages |
| QA | Beth (delegate_task, terminal+file) | ~2:38min | QA_REPORT.md, 2 findings |
| **Total** | | **~3:40min** | |

### Beth's QA Findings (Mini Test)

| Check | Result | Details |
|-------|--------|---------|
| Page Count | ✅ PASS | All 6 PDFs match expected |
| Markdown Artifacts | ✅ PASS | No `**` or `__` leaked |
| Merged Words | ✅ PASS | No `[a-z][A-Z]` patterns |
| Gold Frame | ❌ FAIL | Product v1 p2 & p11: text overflows 79mm usable width |
| Card Format | ❌ FAIL | Cards.pdf: "Card N" / "Title" on 2 lines instead of em-dash format |
| Content Sanity | ✅ PASS | Deck name present in all PDFs |

### Lessons Learned

1. **Morty needs explicit format instructions** — double-asterisk `**Card N — Title**`, exact `**Prompts**` header, exact filenames. Include a format example in the task context.
2. **Summer runs roacle_build.py without modification** — config + source MDs → build. No extra steps needed.
3. **Beth's QA is the longest step (~2:38min)** — she runs PyMuPDF on all 6 PDFs and saves a QA_REPORT.md. This is the bottleneck for full decks (28 cards = more pages to scan).
4. **Gold frame overflow on compact format** is a recurring issue on pages 2 (cover back) and the last page. Known pitfall — font size reduction in `generate_product_v1.py` `cover_page()` function.
5. **Card format quirk** — the PDF generator renders "Card N" and "Title" as separate lines rather than as `**Card N — Title**`. This is a generator issue, not a source-MD issue, and should be fixed in `generate_cards_pdf_v5.py`.

### Scaling to Full Decks

For a full 28-card deck:
- Morty: ~2-3 minutes (28 cards + 5 support files)
- Rick: ~8-15 minutes (image generation via Grok)
- Summer: ~2-3 minutes (33-page Product v1 takes longer to render)
- Beth: ~4-6 minutes (more pages to scan)
- **Estimated total: ~15-25 minutes**

## Test Run 2: With Rick + Image Embedding

### Goal
Validate the full 4-agent pipeline including Rick's image generation (pastel watercolor cards WITH text) and Summer's image-embedding modifications to roacle_build.py.

### Configuration
- Deck: The Self-Compassion Oracle (mini test, 6 cards)
- Rick: Grok-composer-2.5-fast, pastel feminine watercolor, NOT photorealistic, 1/min rate limit
- Summer: Modified roacle_build.py to embed images in Product v1.pdf and Cards.pdf

### Execution Timeline

| Step | Agent | Duration | Output |
|------|-------|----------|--------|
| Config | Jerry | ~2s | roacle_config.json |
| Content | Morty | ~55s | 7 source files |
| Images | Rick (6× Grok) | **~10min** | 6 card images, 896×1280px, ~2.6MB total |
| Build | Summer | ~1:28min | **6/6 PDFs, 5.4 MB total** (was 331 KB text-only) |
| QA | Beth | ~1:37min | **ALL PASS** ✅ |

### Summer's Image Embedding — Modified roacle_build.py

| Format | Change | Image Size | DPI | 
|--------|--------|-----------|-----|
| **Product v1.pdf (89×127mm)** | Image fills card page (79% coverage) | 224×320 pt | 288 DPI |
| **Cards.pdf (A4)** | Left-image + right-text layout | 255×364 pt | 253 DPI |
| **Other 4 PDFs** | Unchanged (text-only) | N/A | N/A |

Image sizing: 896×1280px sources → embedded at high DPI, no pixelation. File size: ~2.6 MB each for image-bearing PDFs, ~40-50 KB for text-only ones.

### Rick's Performance Data

| Metric | Value |
|--------|-------|
| Per-image generation | 80-120 seconds |
| Rate-limit wait | 60 seconds |
| Total per card | ~2-3 minutes |
| 6 cards total | ~10-12 minutes (interrupted at card 5, card 6 done separately) |
| Image sizes | 254 KB - 2.0 MB, avg ~500 KB |
| Style consistency | Pastel watercolor maintained across all 6 |
| Text rendering | Title, affirmation, prompts visible — some formatting variation |

### Path Pitfall
⚠️ **Critical:** When delegating to Rick, the target save path MUST be specified as the FULL absolute path:
`C:\Users\kevin\Desktop\Rick Sanchez\Jerry\images\card_07.png`
If relative or shortened paths are used, subagents save to `C:\Users\kevin\images\` instead.

### Beth's QA Findings (Image-Enhanced)

| Check | Result | Detail |
|-------|--------|--------|
| Product v1 images | ✅ PASS | All 6 card images correctly ordered, 79% page coverage, 288 DPI |
| Cards.pdf images | ✅ PASS | Left-image (255×364pt) + right text, 253 DPI |
| Image ordering | ✅ PASS | xref sequential (xref 25→Card1, 26→Card2…30→Card6) |
| No clipping | ✅ PASS | Bbox fully within page boundaries |
| Theme labels | ✅ PASS | WOUND AWARENESS (cards 1-3) / GENTLE REPARENTING (cards 4-6) |
| Other 4 PDFs | ✅ PASS | Unchanged, correct page counts |
| **Verdict** | **ALL PASS** | |

### Lessons Learned

1. **Rick needs batching** — 600s timeout limits single delegation to ~3-4 cards. Use 3-card batches.
2. **Absolute paths required** — Always specify full `C:\Users\kevin\Desktop\Rick Sanchez\Jerry\images\card_XX.png`
3. **Image embedding works well** — 896×1280px is sufficient for both compact (89×127mm) and A4 formats
4. **Grok CLI works in subagent Docker** but NOT in local Windows git-bash — must delegate, can't run directly
5. **Card images vary in size** (250KB-2MB) depending on art complexity — all are 896×1280px
