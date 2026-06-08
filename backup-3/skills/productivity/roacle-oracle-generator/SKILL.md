---
name: roacle-oracle-generator
description: "Use when the user wants to create a new Roacle Gentle Healing Oracle deck. Generates complete products with 28 cards (33 pages) in a consistent soft, nurturing, trauma-informed tone. PREFERRED: update roacle_config.json + roacle_build.py = 2 calls. When user says 'mach alles fertig dann melde dich' or 'make everything ready', persist until every file is in the target folder before final report."
version: 1.16.0
author: Hermes Agent + User
license: MIT
metadata:
  hermes:
    tags: [roacle, oracle-decks, product-generation, etsy, trauma-informed, automation]
    related_skills: [hermes-agent-skill-authoring, writing-plans, html-pdf-builder, beth-qa-agent]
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

### HTML/CSS Engine — DEFAULT FOR NEW DECKS (since 2026-06-03)

The HTML/CSS pipeline (Playwright + Chromium) is now the **default** for all new decks. The old fpdf2 roacle_build.py is used for existing decks only.

For visually richer PDFs with real CSS rendering (Google Fonts, gradients, Flexbox layout, rounded corners, gold decorative frames), use the HTML/CSS pipeline instead of fpdf2. This approach uses **Playwright + Chromium** to render HTML+CSS to PDF — similar to Claude's frontend design capability.

### Key Files
- `vorlagen/html_build.py` — Main build script (CLI: `-d "Deck Name" --source path/ --output path/`)
- `vorlagen/roacle_html_theme.css` — CSS design system (Playfair Display, gold frames, color palette)
- See **html-pdf-builder** skill for full details and quick-start guide

### Quick Start
```bash
# From Rick Sanchez/vorlagen/
python3 vorlagen/html_build.py -d "The Inner Critic Healing Oracle"
# Auto-detects source in fertig für claude/ or use --source/--output
```

### When to Use
- User asks for "beautiful", "Claude-like", or "prettier" PDFs
- User wants to test visual quality with real CSS rendering
- Google Fonts or CSS gradients are desired
- Parallel to fpdf2 pipeline — both can coexist. `html_build.py` produces ~1.5-2MB total vs ~500KB for fpdf2.

### Test Folder Convention (User Preference)
When running experimental or test builds, the user requires:
```
Rick Sanchez/tests/<test-name-date>/
├── PDFs/       ← Generated PDFs
├── MDs/        ← Source content MDs
└── (build files for reference)
```
Create a new subfolder for each test. Never overwrite or reuse a test folder. See `html-pdf-builder` skill for the test workflow.

## Workspace Structure (Updated 2026-06-03)

The `Rick Sanchez/` directory is organized as follows:

```
Rick Sanchez/
├── projekte/          ← ALL active deck projects
│   ├── <deck-name>/   ← One folder per deck
│   │   ├── source/    ← MD files + Etsy listing
│   │   ├── pdfs/      ← Generated 6 PDFs
│   │   ├── images/    ← Card images (optional)
│   │   └── qa/        ← QA reports & scripts
│   ├── cycle-breaker/
│   ├── father-wound/
│   ├── inner-child/
│   ├── relationship-healing/
│   └── self-compassion/
├── vorlagen/          ← Build tools (roacle_build.py, jerry_tools.py, roacle_new.py)
├── qa/                ← QA tools & checklists
├── inventory/         ← Config + CSVs + XLSX
├── etsy/              ← Etsy listing templates
├── agenten/           ← Agent role definitions
│   ├── morty/
│   ├── summer/
│   ├── beth/
│   └── rick/
├── fertig/ (fertig für claude)  ← Completed product bundles
├── second_brain/      ← Knowledge base (unchanged)
└── _legacy/           ← Old generators + test images (do not delete)
```

**Rules for future decks:**
- Every new deck gets its own folder in `projekte/<kurzname>/`
- Source MDs go in `source/`, PDFs in `pdfs/`, images in `images/`, QA in `qa/`
- No loose files at any level
- Build scripts stay in `vorlagen/` (with working copies in `Jerry/`)
- Finished decks are also copied to `fertig/<full-deck-name>/` with `PDFs/` + `MDs/` subfolders

## fertig für claude Folder Convention

Each finished product at `C:\Users\kevin\Desktop\Rick Sanchez\fertig für claude\` gets:
- `PDFs/` subfolder — all 6 PDFs
- `MDs/` subfolder — all source MDs + Etsy listing TXT

The roacle_build.py script handles this automatically via copy_to_fertig().

**IMPORTANT**: `projekte/<deck>/` is the ACTIVE working directory. `fertig/` is a read-only archive. Never edit files in `fertig/` — edit in `projekte/<deck>/source/` and rebuild.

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

### Available Build Engines

The system has TWO build engines. Choose based on need:

### 1. roacle_build.py (fpdf2) — DEFAULT
- **File**: `vorlagen/roacle_build.py`
- **Output**: 6 PDFs via fpdf2 (Python PDF library)
- **Size**: ~500 KB total (very compact)
- **Pros**: Fast, reliable, extremely precise positioning, works offline
- **Cons**: Limited visual design, no CSS, manual positioning for all elements

### 2. html_build.py (Playwright + Chromium) — NEW 2026-06-03
- **File**: `vorlagen/html_build.py` + `vorlagen/roacle_html_theme.css`
- **Output**: 6 PDFs via Chromium (real browser rendering)
- **Size**: ~2 MB total (richer visuals)
- **Pros**: CSS design system (Playfair Display, gold gradients, flexbox), Google Fonts, SVG decorations, theme colors
- **Cons**: Requires working internet for fonts, ~2× larger files, Chromium rendering quirks
- **Skill**: `html-pdf-builder` (all quirks and fixes documented there)
- **Usage**: `python3 vorlagen/html_build.py -d "Deck Name"`

**IMPORTANT**: The HTML engine uses INLINE STYLES for compact (89×127mm) format. CSS classes cause 2-page spreads in Chromium PDF. See `html-pdf-builder` skill for all known quirks and fixes.

### Choosing an Engine
- **DEFAULT (2026-06-05)**: Use `anger-resentment-system/generate_deck_v2.py` — seite-für-seite Rendering, null Hardcodings, volle CSS-Design-Treue. See `anger-resentment-generator` skill.
- **New decks / alternative**: Use `html_build.py` (HTML/CSS engine) — richer visuals, active development
- **Existing decks / legacy**: Use `roacle_build.py` (fpdf2 — stable, smaller files, no CSS)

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
**For new decks** (post-restructuring): use `vorlagen/` or `projekte/<deck>/` paths:
```python
sys.path.insert(0, r"C:\Users\kevin\Desktop\Rick Sanchez\vorlagen")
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
- **Path: use ABSOLUTE path** — e.g. `C:\\Users\\kevin\\Desktop\\Rick Sanchez\\projekte\\<deck>\\images\\card_XX.png`. Subagents that use relative paths or omit the full path save to the wrong folder (`C:\\Users\\kevin\\images\\` instead of the Jerry folder). Verify after every batch.
- **Legacy**: Old images (pre-2026-06-03 restructuring) are in `C:\\Users\\kevin\\Desktop\\Rick Sanchez\\Jerry\\images\\`. New images go into `projekte/<deck>/images/`.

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

## HTML/CSS Engine (Alternative — since 2026-06-03)

An alternative PDF engine using **Playwright + Chromium** renders HTML+CSS instead of fpdf2. Produces richer visual output: CSS typography (Google Fonts), gold gradients, SVG decorations, per-theme color schemes. See `html-pdf-builder` skill for full docs.

**Files:**
- `vorlagen/html_build.py` — HTML/CSS build script
- `vorlagen/roacle_html_theme.css` — Design system CSS

**Commands:**
```bash
python3 vorlagen/html_build.py -d "Deck Name"    # build
python3 vorlagen/html_build.py -l                  # list decks
```

**Key differences from fpdf2:**
- Chromium browser rendering (real CSS, not programmed PDF objects)
- Google Fonts (Playfair Display, Cormorant Garamond, Dancing Script)
- Per-theme gradient backgrounds + SVG circle decorations
- Gold frame with explicit diamond corner elements (CSS ::before/::after DO NOT render in Chromium PDF)
- Compact format (89x127mm) REQUIRES body text to be skipped (too long otherwise)
- Always pass margin=0 to page.pdf() to prevent page doubling
- Larger file sizes (~1.5-2 MB total vs ~500 KB for fpdf2)

### clean_md() — Prevent Markdown Leaks in PDFs
The html_build.py engine has a clean_md() function that strips Markdown syntax (###, ##, ---, **) from text before it reaches the PDF. Applied in ALL parsers: parse_closing(), parse_welcome_sections(), parse_journal_welcome(). Signal: If Beth's QA shows ### or --- as visible text, clean_md() is missing from that parser.

### Closing Parser — Heading + Break Fix
The closing parser must recognize ALL heading variants: ## CLOSING BLESSING, ## A Closing Blessing, # CLOSING, **A Closing Blessing**, ## CLOSING (last one added 2026-06-03 for ## CLOSING BLESSING & THANK YOU). The --- break must use len(body) > 1 — not unconditional (breaks on --- right after heading) and not > 10 (Closing has only 2-4 paragraphs).

## Mini-Test Preference

When Scott says "testlauf" or "mini test": run a reduced version first with ~6 cards (2 themes × 3 cards) and abbreviated support files (2 rituals, 3 journal days) before committing to a full 28-card production build. This validates the content, image pipeline, and build before full token investment.

See `references/mini-test-workflow.md` for the exact agent delegation pattern and timeout planning.

## NEW DECK WORKFLOW (2026-06-05) — generate_deck_v2.py (PREFERRED)

**Neuer Generator: `anger-resentment-system/generate_deck_v2.py`**
- Null Hardcodings — alle Texte aus JSON
- Seite-für-seite Rendering (kein page-break, kein Overflow)
- Volle Original-Design-Treue (anger-design-system.css)
- Build-Dauer: ~6 Minuten (113 Einzelseiten)

**Workflow:**
1. **Deck-Idee** aus `second_brain/roacle/deck-ideen-bibliothek.md` (0 Tokens)
2. **Content schreiben**: `data/deck-content.json` + `data/supplemental-content.json`
3. **Bauen**: `python3 anger-resentment-system/generate_deck_v2.py`
4. **QA**: `python3 scripts/local_qa.py --path "anger-resentment-system/output"`
5. **Kopieren**: `cp anger-resentment-system/output/*.pdf "fertig für claude/<Deck>/PDFs/"`
6. **Inventory**: `python3 scripts/batch-tools.py inventory-update`

**Siehe Skills:** `anger-resentment-generator`, `token-spar-workflow`, `batch-tools`

### LEGACY: Anger Generator Integration (v1 — bis 2026-06-04)

Wenn Scott "neues Deck" sagt — **NUR für Wartung bestehender Decks mit v1:**

1. **Jerry** → Lädt `anger-resentment-system/data/existing-decks.json` als Referenz
2. **Morty** (delegate_task) → Schreibt ALLE Inhalte:
   - 28 Karten (5 Themes) im Anger-Format
   - Welcome Guide + 4 Rituale + 30-Day Journal + Closing Blessing
   - Content-JSONs für den Generator
3. **Summer** (delegate_task) → Baut 6 PDFs:
   - `cd anger-resentment-system && python3 generate_deck.py`
4. **Beth** (delegate_task) → QA mit Vision-Check
5. **Jerry** → Inventory updaten + Scott informieren

**Generator-Standort:** `C:\Users\kevin\Desktop\Rick Sanchez\anger-resentment-system\`
**Befehl für Summer:** `python3 generate_deck.py`
**Design:** Claude-HTML-basiert, Farben konfigurierbar in `data/deck-content.json > theme_settings`
**Skills:** `anger-resentment-generator` für Details

### Morty Research Workflow (20 neue Deck-Ideen)
Wenn Scott sagt "Morty soll 20 neue Deck-Ideen recherchieren":

**Modus A — Auto-Pilot (seit 2026-06-04, PREFERRED):**
Wenn Scott sagt "auf die Liste setzen, priorisieren und das beste nehmen":
1. Morty lädt `existing-decks.json` (alle bestehenden Namen/Themen)
2. Recherchiert 20 trauma-informed Oracle-Deck-Ideen die NICHT existieren
3. **Jerry priorisiert** alle 20 nach Marktlücke + emotionaler Resonanz + Einzigartigkeit
4. **Jerry trägt SOFORT alle 20 als "Planned" in die Inventory XLSX ein** (+ CSVs + existing-decks.json)
5. **Jerry baut sofort #1** (das höchst priorisierte Deck) mit dem Standard-Workflow:
   - Morty → Content-JSONs schreiben
   - Summer → generate_deck.py
   - Beth → QA
   - Jerry → Inventory-Update Planned → New

**Modus B — Mit Freigabe (original):**
1. Morty lädt `existing-decks.json`
2. Recherchiert 20 Ideen
3. Listet sie mit Name + Theme + Beschreibung + Begründung
4. Jerry prüft auf Duplikate und reicht an Scott
5. Nach Freigabe durch Scott: in Inventory-XLSX als "Planned" eintragen

**Priorisierungskriterien** (für Auto-Pilot):
- Größte Marktlücke (völlig unbesetztes Themenfeld)
- Emotionale Resonanz (wie viele Menschen betroffen)
- Kulturelle Relevanz (aktueller Conversation-Wert)
- Spezifität (nicht zu nah an bestehenden Decks)
- ICD-11/DSM-basierte Themen (diagnostische Cluster) haben Vorrang

## Agent Workflow (Updated 2026-06-04)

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
- Summer's task context includes the workdir path, build command, and expected PDF names
- Beth gets the PDF paths and checks: page count (via fitz), `**`/`__` leaks, merged words (`[a-z][A-Z]`), gold-frame overflows, card format inspection
- Rick is **skippable by default** — only generate images when explicitly asked. See `references/quick-deck-without-images.md` for the no-images workflow.

**Time estimate (mini test, 6 cards):** ~3-4 minutes total (Morty ~30s, Summer ~30s, Beth ~2-3min)
**Time estimate (full deck, 28 cards with images):** ~15-30 minutes depending on image generation

### Batch-Parallel Creation Pattern (validated 2026-06-03)

For creating MULTIPLE new decks from scratch, use parallel delegate_task with 3 concurrent Morty agents:

```
Jerry → delegate_task(Morty × 3) → ALLE Inhalte für 3 Decks parallel schreiben
     → source MDs kopieren nach fertig für claude/<Deck>/MDs/
     → html_build.py für alle 3 parallel bauen (background terminal)
     → pdf2pngs.py für alle 3 parallel (background terminal)
     → delegate_task(Beth × 3) → Vision-QA für alle 3 parallel
     → QA-Berichte auswerten, Fixes delegieren
     → Inventory updaten
```

**Rhythm:** 3 Decks pro Batch. Ein Batch dauert ~20 Minuten (Inhalte 3 min, Build 2 min, PNGs 2 min, QA 3 min, Fixes 5 min).
**Tool per Deck:** 6 MDs (28 Karten + 5 Support) + 6 PDFs + 105-108 PNGs + QA-Bericht.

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

For any new deck where source MDs already exist:

1. `python3 roacle_new.py --deck "The Deck Name" --themes "4,5,5,5,5,4"`
   → Generates `roacle_config.json` with theme structure and source file paths
   → Config schema: see `references/roacle-config-schema.md`

2. `python3 roacle_build.py`
   → Reads config + source MDs, generates ALL 6 PDFs in sequence, copies to fertig für claude/

3. **After build**: Move source MDs + PDFs into the new projekte/ structure:
   ```
   projekte/<deck-name>/
   ├── source/    ← MD files + Etsy
   ├── pdfs/      ← 6 generated PDFs
   ├── images/    ← card images (optional)
   └── qa/        ← QA reports
   ```

Total: **2 terminal calls + file organization**, ~50K tokens. No subagent delegation needed.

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

**XLSX Inventory (PRIMARY — update this first):**
- Path: `C:\\Users\\kevin\\Desktop\\Rick Sanchez\\inventory\\Roacle_Product_Inventory.xlsx`
- Rows 5+: `# | Product Name | Theme | Status | Version | Cards | Priority | Notes`
- Status values: `New` (built + in fertig für claude), `Existing` (v3 product from before), `Planned` (not started)
- v1 products use 28 cards
- All prices: $8.99 USD

**CSV Inventory (REGENERATED from XLSX after every edit):**
- Path 1: `C:\\Users\\kevin\\Desktop\\Roacle_Product_Inventory_COLORS.csv` (for visual overview)
- Path 2: `C:\\Users\\kevin\\Desktop\\Roacle_Product_Inventory.csv` (plain text)
- Regenerate by reading XLSX rows 5+ and writing CSVs with headers: `#,Product Name,Theme,Status,Version,Cards,Priority,Notes`
- ALWAYS update BOTH copies — they must reflect the same data as the XLSX. Use openpyxl to read, csv.writer to export.

**Inventory sync with Produkte v3:** Check `references/inventory-sync-procedure.md` for the full workflow to cross-reference `fertig für claude/Produkte v3/` folders against the XLSX and fix Planned→Existing status mismatches.

**Inventory update checklist:**
- [ ] Change deck status from `Planned` to `New` (or from `Existing`/`Planned` to `New` once built)
- [ ] Add the correct Full Folder Name (e.g. `The Deck Name — Product v1`)
- [ ] Set Cards to `28` for v1 decks
- [ ] Sync the second CSV copy (same content)
- [ ] Regenerate XLSX if keeping it up to date

## v1 → v3 Deck-Konvertierung (seit 2026-06-04)

Alte v1 Decks können direkt mit der HTML/CSS Engine in v3 konvertiert werden.
Die vorhandenen v1 MDs werden von `html_build.py` ohne Änderung akzeptiert.

Workflow:
1. `python3 vorlagen/html_build.py --deck "The Perfectionism Healing Oracle"` → 6 PDFs
2. PDFs und MDs nach `Produkte v3/<Deck> — Product v3/` kopieren
3. `python3 scripts/batch-tools.py inventory-update`

Siehe `references/v1-to-v3-conversion.md` für Details, 13 erfolgreiche Konvertierungen.

## Post-Build: Etsy Integration

After completing a deck and updating inventory, you can create Etsy listings via the Etsy Open API v3.

**Setup prerequisites:**
- Etsy API app at https://developers.etsy.com/ with Redirect URI (e.g. `https://localhost:3000`)
- Callback URL must be set in the app settings (under "Edit Your App" → "Callback URLs"), NOT just the "Website URL" field
- Credentials: API Key (keystring), Shared Secret
- OAuth: Etsy uses PKCE flow — see `references/etsy-api-setup.md`
- Privacy Policy: Use `https://vp-store.github.io/roacle-privacy/` if required
- Scopes: listings_r, listings_w, shops_r, transactions_r

**Etsy App credentials (for user vP-Store):**
- API Key: `j83vnud247ozqgtr7bngfurj`
- Shared Secret: `59wp21bybb`
- Redirect URI: `https://localhost:3000` (must match exactly)

**OAuth flow (curl, NOT Python requests — Etsy rejects JSON body):**
1. Agent generates PKCE code_verifier + code_challenge (and SAVES the verifier)
2. Agent builds authorization URL with code_challenge
3. User opens URL in browser, grants access
4. User gets redirected to `localhost:3000/?code=XXX` — copies the code
5. Agent exchanges code via curl POST with form-urlencoded content type
6. **Critical**: pipe curl output directly to a file (`> etsy_token.json`) — terminal truncation loses the token permanently
7. The code is one-time use — `invalid_grant` / "code has been used previously" means a fresh auth flow is needed

### Listing Operations vs. Limitations

| Operation | API Support | Method |
|-----------|-------------|--------|
| Create draft listing | ✅ Supported | POST /shops/{shop_id}/listings |
| Upload product images | ✅ Supported | POST /shops/{shop_id}/listings/{lid}/images (multipart form-data) |
| Upload digital files (ZIPs) | ❌ **NOT supported** | Must be done via Etsy.com UI or browser automation |
| Upload video | ❌ **NOT supported** | Must be done via Etsy.com UI |
| Activate/deactivate | ✅ Supported | PATCH /listings/{lid} with state parameter |
| Read listing details | ✅ Supported | GET /v3/application/listings/{lid} (NOT /shops/{shop_id}/listings/{lid}) |
- **Digital download requires BOTH `listing_type: "download"` AND `type: "download"`** — one alone silently fails
- **Taxonomy ID for Divination Tools: 1138**
- **Shipping profile ID: 307487199295** (vP-Store's "Digital Downloads" profile)
- **Max 13 tags** — extras are silently dropped
- New listings are created as **Draft** state
- All required fields: title, description, price, quantity, who_made, when_made, listing_type, type, taxonomy_id, shipping_profile_id, tags
- Full details in `references/etsy-api-setup.md`

## Post-Build: Pinterest Marketing

After completing a deck and updating inventory, you can create Pinterest pins.

**Workflow:**
1. Pinterest needs a Privacy Policy URL — use `https://vp-store.github.io/roacle-privacy/`
2. Create app at https://developers.pinterest.com/apps/
3. Generate Access Token with scopes: boards:read, boards:write, pins:read, pins:write
4. Full setup: `references/pinterest-integration.md`
5. Typical pin: title, description, hashtags, Etsy link, card image

Both integrations run after QA passes and deck is in fertig/.

## Backup & Maintenance

### Jerry Knowledge Backup

Periodically back up Jerry's persistent knowledge to GitHub for disaster recovery:

- **What**: MEMORY.md, USER.md, SOUL.md, second_brain/, roacle-skills
- **Repo**: `vP-Store/jerry-backup` — https://github.com/vP-Store/jerry-backup
- **What it contains**: memory/ (MEMORY.md, USER.md), second_brain/ (all knowledge), soul/ (SOUL.md), skills/ (Roacle-specific skills)
- **Procedure**: See `references/jerry-backup-github.md` for full instructions (data collection script + GitHub push commands + restore steps)
- **Privacy Policy** (for Pinterest app): https://vp-store.github.io/roacle-privacy/
- **Frequency**: After significant learning milestones (new workflow, new tool integration, major deck changes)
- **Excluded**: Session transcripts (state.db), generated PDFs, deck source files, card images — these live in `fertig für claude/`

## PDF-to-Markdown: Deck-Design aus PDFs ohne Quellen extrahieren

Wenn ein Deck **keine Markdown-Quelldateien** hat (extern erstellt in Canva/InDesign), kann das Design
mit PyMuPDF aus den PDFs rückentwickelt werden:

1. Dokument-Struktur analysieren (Seitenzahlen, Formate)
2. Text-Content extrahieren (alle Karten, Rituale, Journal-Tage, Closing)
3. Design-Tokens extrahieren (Fonts, Farben, Grössen via `page.get_text('dict')['blocks']`)
4. In Markdown konvertieren (ins html_build.py-kompatible Format)
5. Automatisiert bauen und verifizieren

Siehe `references/pdf-deck-design-extraction.md` für den vollständigen Workflow,
Python-Codebeispiele und bekannte Fallstricke.

## Pre-Build Verification: Proofreader (MANDATORY) + Auto-Fix

**Before** running any build, run the proofreader to catch format errors early (saves Beth's review rounds):

```bash
python3 scripts/proofreader.py -d "<deck-name>"
# Auto-fix common issues (double asterisks, en-dashes):
python3 scripts/auto-fix-decks.py --deck "<deck-name>"
```

**Proofreader v2 (2026-06-03) accepts:**
- Card format: `**Card N — Title**` (standard) + `**Card N – Title**` (en-dash variant)
- Prompt headers: `**REFLECT**` + `**Prompts**` (both valid)
- Ritual format: `### Ritual N — Title` + `## RITUAL N OF M` (both valid)
- Closing format: H1 `# CLOSING` + H2 `## CLOSING` (both valid)
- Affirmations: `*"..."*` (single asterisk) + `*"..."**` (double asterisk — flagged as fixable warning)

**Auto-Fix (`scripts/auto-fix-decks.py`):**
- Fixes `*"..."**` → `*"..."*` (doppelte Asterisks in Affirmationen)
- Fixes En-Dash → Em-Dash in Card-Titeln (`Card N – Title` → `Card N — Title`)
- Fixes `---` Markdown-Leaks in Fließtext
- `--dry-run` flag shows what would change without applying

**What it catches:**
- Wrong card format (`### Card N:` instead of `**Card N — Title**`)
- Missing/duplicate card IDs (1–28)
- Missing REFLECT sections or insufficient prompts (< 4)
- Missing affirmations (`*"..."*`)
- Broken affirmation format (`*"..."**` — double closing asterisk — confirmed bug in DeepSeek output)
- Missing images
- Welcome/Journal/Closing/Ritual structure issues
- **Grammar/spelling** (via LanguageTool Public API — no Java needed): `--grammar` flag

**Known false positives:** "Roacle" (brand name) is flagged as misspelling. Ignore.

## Post-Build Verification (MANDATORY)

**Default (0 Tokens, seit 2026-06-05):**
```bash
python3 scripts/local_qa.py --path "anger-resentment-system/output"
# Oder mit Deck-Name:
python3 scripts/local_qa.py "The Money Wound Healing Oracle"
```
Prüft: Seitenzahlen, **-Leaks, Text-Overflow (Seitenrand), Closing-Struktur, Journal-Kohärenz, leere Seiten. Ersetzt Beth's Vision-QA komplett. Siehe `batch-tools` skill.

**Legacy proofreader (für v1 Decks):**
```bash
python3 scripts/proofreader.py -d "<deck-name>" --grammar
```

**For HTML engine builds**, use the dedicated verification script:
```bash
python3 vorlagen/../skills/roacle/html-pdf-builder/scripts/verify_html_pdfs.py "path/to/pdfs/"
```
Or from the skill directory:
```bash
# Run after any html_build.py output
cd /c/Users/kevin/AppData/Local/hermes/skills/roacle/html-pdf-builder
python3 scripts/verify_html_pdfs.py "C:/path/to/pdfs"
```

### QA: Lokale QA (Default, 0 Tokens, seit 2026-06-05)

`scripts/local_qa.py` ersetzt Beth's Vision-QA. Kein Vision-LLM nötig.
Prüft via PyMuPDF: Seitenzahlen, **-Leaks, Text-Overflow, Closing-Struktur, Journal-Kohärenz, leere Seiten.

### Beth-QA Pattern (Legacy — Vision-Based, nur bei explizitem Wunsch)

Beth now uses **Vision-QA** — sie sieht jede PDF-Seite als Bild. Vor dem QA-Check werden PDFs mit `scripts/pdf2pngs.py` in PNGs konvertiert. Beth prüft dann mit dem `vision` toolset:

1. **Text im Goldrahmen** — kein Text berührt/überlappt den Rahmen
2. **Rauten-Ecken** — alle 4 Diamond-Ecken auf jeder Seite sichtbar  
3. **Schrift-Kontrast** — Text lesbar gegen Hintergrundfarbe
4. **Markdown-Leaks** — keine `###`, `---`, `**` als Rohtext sichtbar
5. **Theme-Farben** — korrekte Gradienten/Farben pro Karte
6. **Leere Seiten** — keine unerwarteten leeren Seiten

**Neue Tools (seit 2026-06-03):**
- `scripts/pdf2pngs.py` — PDF→PNG (105-108 PNGs pro Deck)
- `scripts/auto-fix-decks.py` — fixiert `*"..."**` → `*"..."*` + En→Em-Dash
- `proofreader.py v2` — akzeptiert **Prompts** + **REFLECT**, `### Ritual` + `## RITUAL`
- `clean_md()` in `html_build.py` — filtert `###`/`---`/`**`-Leaks aus PDF-Rohtext

**QA-Bericht:** Beth schreibt `qa/<deck>-qa-bericht.md` mit Findings.
**Snapshots:** `qa/snapshots/<deck>/` (für manuelle Sichtprüfung)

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
- [ ] Proofreader passed: `python3 scripts/proofreader.py -d "<deck-name>"` (0 errors)
- [ ] (Optional) Grammar check: `python3 scripts/proofreader.py -d "<deck-name>" --grammar`
- [ ] Exactly 33 pages (28+5)
- [ ] English only
- [ ] All 6 files present — especially Cards.pdf not silently skipped
- [ ] Card source MD uses `**Card N — Title**` format, NOT `### Card N: Title`
- [ ] No ** markers in any PDF text
- [ ] No merged words (regex [a-z][A-Z][a-z])
- [ ] No text outside page margins or gold frame
- [ ] All PDFs open via PyMuPDF
- [ ] Contents page card counts match actual cards
- [ ] Post-build verification passed: `python3 scripts/proofreader.py -d "<deck-name>" --grammar` (or equivalent)
- [ ] fertig für claude/ organized (PDFs/ + MDs/)
- [ ] CSV updated (both copies) — check no duplicates (see Phase 4)
- [ ] XLSX optionally regenerated
