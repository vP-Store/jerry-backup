---
name: roacle-oracle-generator
description: "Use when the user wants to create a new Roacle Gentle Healing Oracle deck. Generates complete products with exactly 33 cards in a consistent soft, nurturing, trauma-informed tone. PREFERRED: update roacle_config.json + roacle_build.py = 2 calls. When user says 'mach alles fertig dann melde dich' or 'make everything ready', persist until every file is in the target folder before final report."
version: 1.13.0
author: Hermes Agent + User
license: MIT
metadata:
  hermes:
    tags: [roacle, oracle-decks, product-generation, etsy, trauma-informed, automation]
    related_skills: [hermes-agent-skill-authoring, writing-plans]
---

# Roacle Oracle Generator

## Overview
This skill contains the complete knowledge and workflow to generate new Roacle Oracle products in consistent high quality. All decks must have **exactly 33 cards** and follow the gentle, nurturing, trauma-informed Roacle voice.

The generator produces a full product bundle consisting of 6 main files.

## When to Use
- User wants a new Oracle deck (e.g. "Mother Wound", "Father Wound", "Inner Child", etc.)
- User says "generate a new product", "create complete oracle deck", or "use the generator"
- User wants to systematize and automate Roacle product creation

## Core Rules (Non-Negotiable)

**1. Card Count & Page Structure (Hard Rule)**
- Always exactly 28 Oracle Cards + 5 support pages = exactly 33 total pages.
- Never generate 33 illustrated cards. Always 28 + 5.

**2. Language: ENGLISH only (Hard Rule)**
- All deck content in English only: cards, guides, rituals, journals, blessings, Etsy listings.
- Chat can be in German, but generated files must be English.

**3. Tone**
- Soft, warm, nurturing, trauma-informed. Never push. Always validate.

**4. Fixed Bundle Structure**
Every product has 6 files:
1. Etsy Listing.txt
2. Welcome Guide.pdf (A5)
3. Gentle Ritual Companion.pdf (A4, 1 ritual/page)
4. 30-Day Journal.pdf (A4, 33p)
5. Closing Blessing.pdf (A4)
6. Product v1.pdf (33p, 89x127mm, compact format)

Optional: Cards.pdf (A4, 29p, 1 card/page with 4 prompts)

## CRITICAL PITFALL: Card Source MD Format

The `roacle_build.py` parser in `load_cards_from_source()` expects **`**Card N — Title**`** format (double-asterisk wrapped).

**DO NOT use** `### Card N: Title` — the parser will silently fail and Cards.pdf (Format B) will be skipped with "no card source found". The Product v1.pdf (Format A) uses its own card page generator and is NOT affected — so you'll get 5 PDFs instead of 6 without noticing.

**Correct format for card source MD:**
```
**Card 1 — The Pattern You Didn't Choose**
**Affirmation:** Text here.

**Prompts**
1. First prompt
2. Second prompt
3. Third prompt
4. Fourth prompt
```

**Wrong format (will silently fail Cards.pdf):**
```
### Card 1: The Pattern You Didn't Choose
**Affirmation:** Text here.

**Gentle Prompts for Reflection:**
1. ...
```

The keyword must be exactly `**Prompts**` or `**REFLECT**` (not `**Gentle Prompts for Reflection:**`) for the parser to recognize prompt sections.

**Quick fix if you already wrote cards in wrong format:**
```python
# Convert ### Card N: Title → **Card N — Title**
line = re.sub(r'^### Card (\d+): (.+)$', r'**Card \1 — \2**', line)
# Replace prompt headers
line = line.replace('**Gentle Prompts for Reflection:**', '**Prompts**')
```

## Product Format Variants

**Format A — 33-Page Compact (Product v1.pdf, DEFAULT)**
28 cards + 5 support pages in 89x127mm booklet format.
Structure: Cover | Welcome | How to Use | Contents | 28 cards (in themes) | Closing Blessing
- Script: `generate_product_v1.py`
- Contents page must list each theme with correct card count
- Cards drawn from source MD (use existing REFLECT prompts or write 4 per card)

**Format B — 1 Card Per Page A4 (Cards.pdf, optional)**
Each card on own A4 page with title + affirmation + 4 numbered prompts.
- Script: `generate_cards_pdf_v5.py`
- 1 cover + 28 cards = 29 pages
- Parse REFLECT prompts from source MD if available

**Format C — Ritual Companion A4 (Gentle Ritual Companion.pdf)**
Each ritual on its own full A4 page.
- Script: `generate_ritual_pdf.py`
- Parse two MD variants: 1) `### Ritual N - Title` 2) `## RITUAL N OF N` + `### Title`
- Stop parsing at `---` or "All rituals should" lines
- Body text may have numbered lists (1. 2. 3.) — render as paragraphs

**Format D — Welcome Guide A5 (Welcome Guide.pdf, 3 pages)**
A5 (148x210mm): cover + welcome content + how-to/important note.
- Script: `generate_welcome_guide.py`
- CRITICAL: call lm() before multi_cell() — text starts at default margin otherwise
- Footer at y=195mm (A5)

**Format E — 30-Day Journal A4 (Journal.pdf, 33 pages)**
Cover + intro + 30 daily pages + closing = 33 pages.
- Script: `generate_journal_pdf.py`
- Parse `**Day N** - [prompt]` from source MD
- CRITICAL: strip `**` from closing text before multi_cell() — the source MD has bold markers
- Each day page: Day N header, gold divider, prompt box, journaling lines

**Format F — Closing Blessing A4 (Closing Blessing.pdf, 2 pages)**
Cover + blessing page with rich text rendering (bold/italic).
- Script: `generate_closing_blessing.py`
- Uses _render_mixed_text() for inline **bold** and *italic* markers
- Footer at y=276-278mm (NOT y=283)

## fertig für claude Folder Convention

Each finished product at `C:\Users\kevin\Desktop\Rick Sanchez\fertig für claude\` gets:
- `PDFs/` subfolder — all 6 PDFs
- `MDs/` subfolder — all source MDs + Etsy listing TXT

The roacle_build.py script handles this automatically via copy_to_fertig().

2. **Footer position**: set_y(278) for A4, NOT 283. Outer box ends at y=283. Footer at 283+ is outside the gold frame.

3. **lm() before multi_cell()**: After cell(align="C"), cursor resets to default left margin. Always set_x(MARGIN) before multi_cell() on content pages.

4. **cell() line breaks**: cell() does NOT advance to next line in fpdf2 v2.5+. Use new_x=XPos.LMARGIN, new_y=YPos.NEXT.

5. **Strip ** markers**: Source MD files have **bold** markers. Strip with s.replace("**","").strip() in ALL body, ritual, journal, and closing functions.

6. **Journal closing text**: The closing reflection in the 30-day journal MD has ** markers. Strip before passing to multi_cell().

7. **Ritual parsing boundaries**: Stop at --- or All rituals should. Two MD variants exist.

8. **Journal Day regex**: The 30-Day Journal MD uses `**Day N — Title**` format where both `**` pairs wrap the ENTIRE line. The regex `r'\*\*Day\s+(\d+)\s*[–—]\s*(.+?)\*\*'` is correct. Do NOT use `r'\*\*Day\s+(\d+)\*\*'` which expects `**` after the number — there is a space+dash before the closing `**`.

10. **Cover title overflow**: On 89x127mm pages (Product v1), the 20pt title font is too wide for 79mm usable width. Reduce to 13pt when PW < 100mm. Check cover_page() for the font size fallback.

11. **REFLECT prompt formats**: Card source MDs use two formats for prompts: numbered (1. text) and dashed (- text). Both must be supported in the card parser. Inspect the source MD before writing the parser.

## Token-Efficiency Patterns (Added 2026-06-02)

### Batch Operations via execute_code

- Use execute_code instead of individual tool calls for 2+ operations
- Keep memory under 800 chars - use second_brain/ for detailed knowledge

```python
import sys, os
sys.path.insert(0, r"C:\Users\kevin\Desktop\Rick Sanchez\Jerry")
from jerry_tools import JerryTools

j = JerryTools("Deck Name")
mds = j.read_mds(["Product v1.md", "Welcome Guide.md"])  # batch read
j.build_all()                                              # build 6 PDFs
j.copy_to_fertig()                                         # copy + organize
j.report()                                                 # summary
```

**Why**: 3 internal tool calls but only 1 API roundtrip to DeepSeek. Previously: N individual read_file calls = N roundtrips.

### Available Theme Sets for roacle_new.py

The script `roacle_new.py` has 4 theme arrays in `THEME_NAMES`:

**5 themes** (Father Wound / Cycle Breaker pattern):
WOUND AWARENESS, GENTLE REPARENTING, RELEASING THE PAST, CLAIMING YOURSELF, HEALING & NEW BEGINNINGS
→ Use with `--themes "6,6,5,6,5"` etc.

**6 themes** (Inner Child / Gentle pattern):
GENTLE BEGINNINGS, SOFT SAFETY, TENDER HEALING, WARM REPARENTING, LOVING SELF-COMPASSION, GENTLE HOPE & GROWTH
→ Use with `--themes "4,5,5,5,5,4"` etc.

**Custom generational healing themes** (for Cycle Breaker-style decks):
SEEING THE PATTERNS, HONORING THE ROOTS, GENTLE SEPARATION, BREAKING THE CHAIN, CLAIMING YOUR TRUTH, A NEW LEGACY
→ These are NOT in roacle_new.py — set them manually in config after generation. See `references/cycle-breaker-themes.md`.

### execute_code Sandbox Workaround
`execute_code` runs in a temp directory. Import local modules via:
```python
sys.path.insert(0, r"C:\Users\kevin\Desktop\Rick Sanchez\Jerry")
from jerry_tools import JerryTools
```

## Rick's Image Generation Workflow (Grok)

Rick generates oracle card images using Grok Imagine — EACH image includes the full card text (title, affirmation, and all 4 prompts) rendered on the card art itself.

**Key rules (non-negotiable):**
- Style: `pastel feminine watercolor, NOT photorealistic` — always
- Rate limit: **1 image per minute** — insert `sleep 60` between Grok calls
- Include ALL text in the prompt: title, affirmation, 4 numbered prompts
- Output: `images/card_NN.png` (896×1280px, 250KB-2MB)
- Command: `grok -m grok-composer-2.5-fast -p "..." --output-format json` (works in subagent Docker only, NOT in local git-bash)
- **CRITICAL: --output-format json flag is REQUIRED** — without it, `grok -p` opens the interactive TUI/browser on Windows and hangs. This flag forces headless text+image mode. If a subagent reports Grok opening a browser, they forgot the flag.
- **Path: use ABSOLUTE path** — `C:\\Users\\kevin\\Desktop\\Rick Sanchez\\Jerry\\images\\card_XX.png`. Subagents that use relative paths or omit the full path save to the wrong folder (`C:\\Users\\kevin\\images\\` instead of the Jerry folder). Verify after every batch.

**Batch approach (critical):** `delegate_task` timeout is 600s. At ~2-3 min per card (generation + 60s wait), a delegation can handle **at most 3 images** (tested: 3 cards succeed in ~6.6 min, 4 cards risk timeout). For a 28-card deck, use **10 batches of 3 cards each**. Each delegation must include the full prompt text for each card — don't assume the subagent has context from a previous batch.

**Fallback when images aren't ready:** If Rick's image generation is paused or fails mid-way, the rest of the pipeline (Summer + Beth) can still run. Revert roacle_build.py to text-only mode by replacing the image-card sections with text-rendering code (title, affirmation, prompts as PDF text instead of embedded PNGs). The text-only card renderer produces ~50KB PDFs (vs ~2.6MB with images) and passes all QA checks.

See `references/image-generation-setup.md` for full prompt templates and timing data.

## Summer's Image Embedding (roacle_build.py)

Since 2026-06-02, `roacle_build.py` embeds Rick's card images into the PDFs:

- **Product v1.pdf (89×127mm)**: Card pages show the Grok-generated card image at 79% page coverage (224×320pt, 288 DPI). Text labels (theme, card number) and footer remain as live PDF text.
- **Cards.pdf (A4)**: Left-image (255×364pt) + right supplementary text layout. Image at 253 DPI.
- **Other 4 PDFs**: Unchanged text-only format.
- File size jumps from ~50KB to ~2.6MB per PDF when images are embedded.
- Image files must exist at `images/card_01.png` through `images/card_28.png` before running build.

## Mini-Test Preference

When Scott says "testlauf" or "mini test": run a reduced version first with ~6 cards (2 themes × 3 cards) and abbreviated support files (2 rituals, 3 journal days) before committing to a full 28-card production build. This validates the content, image pipeline, and build before full token investment.

See `references/mini-test-workflow.md` for the exact agent delegation pattern and timeout planning.

## Agent Workflow (Verified 2026-06-02)

Tested end-to-end:
1. Jerry → Config + orchestration
2. Morty → Writes all source MDs (cards, welcome, ritual, journal, closing, etsy)
3. Rick → Generates full card images with text via Grok (1/min, watercolor style)
4. Summer → Builds 6 PDFs via roacle_build.py
5. Beth → QA-Review with QA-Checkliste.md
6. Jerry → Decides on fixes or completion

### Available Batch Helpers (jerry_tools.py)

| Method | What | Replaces |
|--------|------|----------|
| `read_mds(filenames)` | Batch-read multiple files | N x read_file |
| `write_files(file_map)` | Write multiple files | N x write_file |
| `patch_files(patches)` | Batch patch | N x patch |
| `run(command)` | Single terminal | 1 x terminal |
| `run_script(script)` | Run Python script | terminal |
| `build_all()` | Run roacle_build.py | multiple calls |
| `build_with_config(deck, themes)` | Config + build in one | multiple calls |
| `copy_to_fertig()` | Copy to fertig fur claude | shutil calls |
| `clean_pycache()` | Remove __pycache__ | rm -rf |

### Memory Compaction Strategy
- Memory is sent with EVERY API call. Keep it under 800 chars if possible.
- Use second_brain/ files for detailed knowledge - only memory for absolute essentials.
- Replace verbose entries with compact key=value format.

### second_brain Knowledge Base
Located at `C:\Users\kevin\Desktop\Rick Sanchez\second_brain\`:
- `fpdf2/critial-pitfalls.md` - All PDF generation errors (never repeat!)
- `fpdf2/design-patterns.md` - Color palette, borders, diamonds, footer patterns
- `roacle/produkt-struktur.md` - The 6-PDF bundle, pricing, branding
- `user/preferences.md` - Communication style, working preferences
- `workflows/roacle-deck-erstellung.md` - Schritt-fur-Schritt workflow

**Replace skill_view() with second_brain reads:**
- `skill_view("roacle-oracle-generator")` ~ 15K tokens
- `read_file("second_brain/roacle/produkt-struktur.md")` ~ 1.3K tokens (~90% less)

### Priority Order for Token Efficiency
1. Execute_code with batch operations (1 roundtrip)
2. Second brain instead of skill_view (90% less per load)
3. Compact memory (under 800 chars recommended)
4. Minimal toolset loading (avoid browser/vision/x tools when not needed)

## Workflow

### Subagent Workflow (validated 2026-06-02 — multi-agent orchestration)

When the user wants to **test or see the agent system in action**, use delegated subagents instead of the single command. Ideal for test runs, new workflow validation, or when the user wants visibility into each step.

**Agent roles:**

| Agent | Tools | Responsibility | delegate_task toolsets | Pitfalls |
|-------|-------|----------------|----------------------|----------|
| 🐭 **Morty** | file | Writes all 7 source files | `["file"]` | Must include exact format specs in context |
| 🧪 **Rick** | terminal | Generates card images via Grok (watercolor, 1/min) | `["terminal"]` | Use absolute path. Max 3/batch. Docker-only. |
| 🎨 **Summer** | terminal, file | Runs roacle_build.py, embeds images | `["terminal","file"]` | Image PDFs ~2.6MB |
| 🧐 **Beth** | terminal, file | QA via PyMuPDF | `["terminal","file"]` | Saves QA_REPORT.md |
| 🧑‍💼 **Jerry** (you) | all | Orchestrator | — | — |

**Execution order (Jerry orchestrates via delegate_task):**

```
Jerry → roacle_new.py → config
  ↓
Morty → writes 7 source files (delegate_task with file tools)
  ↓
Rick → generates images (optional, skip for content-only tests)
  ↓
Summer → roacle_build.py → 6 PDFs (delegate_task with terminal+file)
  ↓
Beth → PyMuPDF QA checks + QA_REPORT.md (delegate_task with terminal+file)
  ↓
Jerry → inventory update (execute_code batch)
```

**Key delegation patterns:**
- Morty gets explicit file-format instructions: `**Card N — Title**`, `**Prompts**`, exact filenames
- Summer's task context includes the config path, Jerry dir, and expected file globs
- Beth gets the PDF paths and checks: page count (via fitz), `**`/`__` leaks, merged words (`[a-z][A-Z]`), gold-frame overflows, card format inspection
- Rick is **skippable** for mini tests or content-only builds — inform the user

**Time estimate (mini test, 6 cards):** ~3-4 minutes total (Morty ~30s, Summer ~30s, Beth ~2-3min)
**Time estimate (full deck, 28 cards with images):** ~15-30 minutes depending on image generation

### Mini Test Protocol

Before committing to a full 33-page build, run a mini test with 6 cards to verify the pipeline:

1. **Config**: `python3 roacle_new.py --deck "The Deck Name" --themes "3,3"`
   → 2 themes, 3 cards each = 6 cards total
2. **Content**: Morty writes 6 cards + abbreviated support files:
   - 2 rituals (not 6)
   - 3 journal days (not 30)
   - 1-page welcome guide
   - short closing blessing
   - short Etsy listing
3. **Build**: Summer runs roacle_build.py — expect shorter page counts (Product v1: ~11p, Journal: ~6p, Rituals: ~2p)
4. **QA**: Beth checks all 6 PDFs for format issues, overflows, artifacts
5. **Decision**: If QA passes, scale up to full 28-card deck. If QA fails, fix format issues cheaply.

### 1-Command Master Build (PREFERRED — fastest, lowest token cost)

For any new deck where source MDs already exist in Jerry/:

1. `python3 roacle_new.py --deck "The Deck Name" --themes "4,5,5,5,5,4"`
   → Generates `roacle_config.json` with theme structure and source file paths
   → Config schema: see `references/roacle-config-schema.md`

2. `python3 roacle_build.py`
   → Reads config + source MDs, generates ALL 6 PDFs in sequence, copies to fertig für claude/

Total: **2 terminal calls**, ~50K tokens. No subagent delegation needed.

### Manual Workflow (fallback)

1. Load source files from Morty/ or create new content
2. Adapt generators from templates (replace deck name, theme names, card data)
3. Generate all 6 PDFs in Jerry/ workspace
4. Verify: no **, no merged words, no overflows, no text outside gold frame
5. Copy to fertig für claude/ with PDFs/ + MDs/ subfolders per product
6. Copy updated generators to skill templates/
7. Update inventory (see Phase 4 below)

### Phase 4: Inventory Update (REQUIRED after every new deck)

After building a deck and copying to fertig für claude/, update the inventory tracking files.

**CSV Inventory (primary, always update BOTH copies):**
- Path 1: `C:\\Users\\kevin\\Desktop\\roacle alles - Kopie\\Roacle_Product_Inventory.csv`
- Path 2: `C:\\Users\\kevin\\Desktop\\roacle alles - Kopie - Kopie\\Roacle_Product_Inventory.csv`
- Format: Semicolon-delimited (`;`), no quotes, no line numbers
- Columns: `Product Name;Full Folder Name;Main Theme;Status;Version;Cards;Price USD;Priority;Notes`
- Status values: `Existing` (v3 product from before), `New` (v1 built + in fertig für claude), `Planned` (not started)
- v1 products use 28 cards, v3 products use 33 cards
- All prices: $8.99 USD
- ALWAYS update BOTH copies — they must be identical. Use `shutil.copy2(src, dst)` after updating one.

**Uniqueness check (MANDATORY after any CSV update):**
The user explicitly requires that no product name appears twice. Run this after every edit:
```python
from collections import Counter
with open(csv_path) as f:
    names = [line.split(";")[0] for line in f if line.strip() and not line.startswith("Product Name")]
dupes = {n: c for n, c in Counter(names).items() if c > 1}
# If dupes exist, MUST fix before continuing
```

**XLSX Inventory (optional, for visual overview):**
- Path: `C:\Users\kevin\Desktop\Rick Sanchez\Roacle_Product_Inventory.xlsx`
- 3 sheets: Komplette Übersicht (all products color-coded), Statistik (counts), Nach Thema (grouped)
- Color code: Green=FERTIG, Yellow=QUELLEN VORHANDEN, Blue=V3 BESTEHEND, Red=GEPLANT
- Regenerate after adding a new deck to fertig für claude/ using the script from references/inventory-xlsx-generator.md

**Inventory update checklist:**
- [ ] Change deck status from `Planned` to `New` (or from `Existing`/`Planned` to `New` once built)
- [ ] Add the correct Full Folder Name (e.g. `The Deck Name — Product v1`)
- [ ] Set Cards to `28` for v1 decks
- [ ] Sync the second CSV copy (same content)
- [ ] Regenerate XLSX if keeping it up to date

## Post-Build: Pinterest Marketing

After completing a deck and updating inventory, you can create Pinterest pins to promote the product.

**Workflow:**
1. Pinterest API requires a **Privacy Policy URL** — see `references/github-pages-privacy-policy.md` for how to host one on GitHub Pages
2. Full Pinterest app setup + pin creation details: `references/pinterest-integration.md`
3. Typical pin content: title, description, hashtags, link to Etsy listing, and a card image from the deck

The Pinterest integration is separate from the core PDF generation pipeline — run it after QA passes and the deck is in `fertig für claude/`.

## Post-Build Verification (MANDATORY)

After every `roacle_build.py` run, verify all PDFs before reporting done:

```bash
python3 scripts/verify-pdfs.py
```

### Beth-QA Pattern (Deep Verification)

When delegating QA to **Beth** (or doing it yourself via delegate_task), she runs a superset of the verify-pdfs.py checks using PyMuPDF (fitz):

1. **Page count** — each PDF matches expected pages (allowing for mini-test sizes)
2. **Markdown artifacts** — grep for `**`, `__`, `[[` in extracted text
3. **Merged words** — regex `[a-z][A-Z]` pattern for missing spaces
4. **Gold frame position** — verify no text block extends outside 20mm margin (with 2mm tolerance). Known weak spots: Product v1 pages 2 (cover back) and last page (closing blessing on compact format)
5. **Card format integrity** — Cards.pdf: verify cards render as `"Card N" / "Title"` (two lines) rather than one line with em-dash. Known quirk of the PDF generator
6. **Content sanity** — deck name appears in all PDFs, no empty pages
7. **Saves QA_REPORT.md** — writes findings to a report file in Jerry/ for the orchestrator to review

Beth's findings are typically:
- ⚠️ **Gold frame overflow** on compact format (Product v1 89×127mm) — text blocks that exceed 79mm usable width. Reduce font size or adjust margins in `generate_product_v1.py`.
- ⚠️ **Card format** — Cards.pdf renders "Card N" on one line, "Title" on the next. This is a known generator quirk, not a source-MD issue.

This script (stored at `scripts/verify-pdfs.py` in this skill) checks:
1. **Page count**: Every PDF has expected pages (33, 3, 6, 33, 2, 29)
2. **Silent failure detection**: If Product v1.pdf has **5 pages instead of 33** → card parser silently failed.
   - This happens when `card_source_md` has wrong format (see CRITICAL PITFALL above)
   - The builder prints "5 PDFs, 309 KB" and looks successful — only page count reveals the issue
   - **Fix**: Rebuild with `python3 -c "from roacle_build import build_product_v1, load_config; p=build_product_v1(load_config())"` after fixing the source MD format
3. **Position**: No text block extends outside gold frame (19-20mm margin tolerance)
4. **Markdown artifacts**: No `**`, `__`, or `[[` leaked into PDF text

**Relationship-specific themes** (for Relationship Healing Oracle style):
UNDERSTANDING YOUR PATTERNS, HEALING THE WOUNDS, BOUNDARIES & SELF-WORTH, COMMUNICATION & CONNECTION, LOVING & BEING LOVED, HEALTHY LOVE
→ Not in roacle_new.py — set manually in config after generation.

## Quality Checklist
- [ ] Exactly 33 pages (28+5)
- [ ] English only
- [ ] All 6 files present — especially Cards.pdf not silently skipped
- [ ] Card source MD uses `**Card N — Title**` format, NOT `### Card N: Title`
- [ ] No ** markers in any PDF text
- [ ] No merged words (regex [a-z][A-Z][a-z])
- [ ] No text outside page margins or gold frame
- [ ] All PDFs open via PyMuPDF
- [ ] Contents page card counts match actual cards
- [ ] Post-build verification passed: `python3 scripts/verify-pdfs.py` (or equivalent)
- [ ] fertig für claude/ organized (PDFs/ + MDs/)
- [ ] CSV updated (both copies) — check no duplicates (see Phase 4)
- [ ] XLSX optionally regenerated
