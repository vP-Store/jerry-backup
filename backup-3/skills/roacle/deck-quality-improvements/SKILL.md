---
name: deck-quality-improvements
title: Deck Quality Improvements
description: Tools and scripts for improving Roacle Oracle Deck quality — proofreader (format + grammar), image upscaling, CI automation, and GitHub Actions.
category: roacle
---

# Deck Quality Improvements

Tools and workflows that improve Roacle Oracle Deck quality. Built and tested 2026-06-03 against inner-critic deck.

## Linked Files

- **`scripts/proofreader.py`** — Full proofreader v2 (format + optional grammar check via LanguageTool Public API). Accepts Prompts/REFLECT, both Ritual formats, multiple Closing formats.
- **`scripts/auto-fix-decks.py`** — Bulk format fixer: double asterisks, En→Em dashes, MD leaks
- **`templates/github-actions.yml`** — GitHub Actions workflow (proofread → build → grammar check)
- **`templates/upscale-wall-art.bat`** — One-click batch upscaler via upscayl-bin.exe CLI. 4× ultrasharp, tile-size 256, input/→output/.
- **`references/upscayl-cli.md`** — Vollständige CLI-Referenz: Flags, Modelle, Pfade, Fehlerbehebung für upscayl-bin.exe.
- **Beth Vision-QA**: moved to dedicated `beth-qa-agent` skill (roacle/beth-qa-agent)

## 0. auto-fix-decks.py — Bulk Format Auto-Fix (VOR proofreader)

**Path:** `scripts/auto-fix-decks.py`

Fixes known formatting issues across ALL decks before proofreader or build.

**Usage:**
```bash
python3 scripts/auto-fix-decks.py                          # Alle Decks
python3 scripts/auto-fix-decks.py --deck "forgiveness"     # Ein Deck
python3 scripts/auto-fix-decks.py --dry-run                # Nur anzeigen
```

**Fixes applied (2026-06-03):**
- `*"..."**` → `*"..."*` (58 fixes across Forgiveness Journey + Inner Child)
- En-Dash → Em-Dash in Card N - Title (5 fixes across Father Wound)

**Run BEFORE** `proofreader.py` and BEFORE `pdf2pngs.py` / Beth QA.

## 1. proofreader.py — Format + Grammar Check (v2)

**Path:** `scripts/proofreader.py` (both in Rick Sanchez repo and this skill)

Validates ALL source files before a build. Catches errors that would otherwise reach Beth's QA.

### Usage

```bash
# Basic format check (REQUIRED before every build)
python3 scripts/proofreader.py -d "deck-name"

# With grammar/spelling check (LanguageTool Public API — no Java needed)
python3 scripts/proofreader.py -d "deck-name" --grammar

# Custom path
python3 scripts/proofreader.py -d "deck-name" --path "C:/Users/kevin/Desktop/Rick Sanchez"
```

### What It Checks

| Check | What | Severity |
|-------|------|----------|
| Card format | `**Card N — Title` OR `### Card N — Title` (NOT `### Card N: Title`) | ❌ Error |
| Card IDs 1-28 | All present, no duplicates | ❌ Error |
| Missing Prompts/REFLECT | Each card needs `**Prompts**`, `**Prompts:**`, or `**REFLECT**` section | ❌ Error |
| Prompt count | < 3 prompts per card | ⚠️ Warning |
| Affirmation `*"..."*` or `**Affirmation:**` | Each card needs an italic affirmation line OR `**Affirmation:**` bold format | ⚠️ Warning |
| Affirmation format | Catches `*"..."**` (double closing asterisk) | ⚠️ Warning |
| Section headers | >= 2 theme sections in Product v1 | ⚠️ Warning |
| Images | Checks card images exist (card_01.png etc.) | ⚠️ Warning |
| Welcome structure | WELCOME LETTER, BEGINNING YOUR PRACTICE, A NOTE ON PACING | ⚠️ Warning |
| Journal days | Checks all 30 Day entries | ⚠️ Warning |
| Ritual count | Checks exactly 6 rituals (accepts `### Ritual` + `## RITUAL`) | ⚠️ Warning |
| Closing header | CLOSING BLESSING + A THANK YOU (accepts `#`, `##`, `**`) | ⚠️ Warning |
| Grammar/spelling | LanguageTool Public API (`--grammar` flag) | ⚠️ Advisory |

### Pitfalls Discovered

- **Affirmation format bug:** DeepSeek generates `*"..."**` (double closing asterisk) instead of `*"..."*`. Auto-Fix: `scripts/auto-fix-decks.py` fixed 58 instances across 2 decks (Forgiveness + Inner Child).
- **proofreader v2 changes (2026-06-03):** Accepts both `**Prompts**` and `**REFLECT**`, `### Ritual` and `## RITUAL`, `#` and `##` and `**` for Closing. Double asterisks are now Warnings, not Errors. En-Dash and Em-Dash both accepted.
- **proofreader v2.1 changes (2026-06-04):** Accepts `### Card N — Title` (hash-wrapped, not just `**Card N**`), `**Prompts:**` with trailing colon, and `**Affirmation:**` bold format as valid affirmation. These match the v1 source MD formats used by older decks.
- **Product v1 too large for API:** 413 Payload Too Large. Fixed by chunking at 15K chars per request.
- **language-tool-python NOT used:** Requires Java runtime. Instead, `--grammar` flag uses LanguageTool Public API directly via urllib — zero dependencies, works on any Python 3.
- **False positives:** "Roacle" (brand name) is flagged as misspelling. "shoulds" is a valid stylistic choice. "in this moment" is intentional poetic license. Ignore these.

### Integration with roacle-oracle-generator

The proofreader is now a **mandatory pre-build step** in the roacle-oracle-generator skill's quality checklist. Run it before any `html_build.py` or `roacle_build.py` call.

## 2. Image Upscaling (upscayl-bin.exe CLI)

**Problem:** Grok Imagine CLI delivers 1024×1024px (deck cards) or Van Gogh delivers 784×1168px (wall art). For Print-on-Demand (300 DPI = 2480×3508px for A4, or 3136×4672 for wall art poster), these are too small.

**Best approach: upscayl-bin.exe CLI** (hidden inside Upscayl install — no separate install needed)

Upscayl ships a CLI binary at:
```
"C:\Program Files\Upscayl\resources\bin\upscayl-bin.exe"
```
with full batch directory support. No Python, no separate downloads.

### Quick Start (Single File)

```bash
"/c/Program Files/Upscayl/resources/bin/upscayl-bin.exe" ^
    -i input.png ^
    -o output.png ^
    -s 4 ^
    -n ultrasharp-4x ^
    -m "C:\Program Files\Upscayl\resources\models" ^
    -f png ^
    -g auto ^
    -t 256
```

### Batch Mode (Whole Directory)

```bash
upscayl-bin.exe -i input/ -o output/ -s 4 -n ultrasharp-4x -m models/ -f png -t 256
```
Processes ALL PNG/JPG/WEBP images in `input/` in one command.

### One-Click Automation

For a self-contained one-click solution, use `templates/upscale-wall-art.bat` from this skill. It:
- Processes all images from `input/` → `output/`
- Shows progress per image
- Reports error codes per file
- Uses `-t 256` for stable VRAM (tested on RTX 3050 4GB)

**User's production folder:** `C:\Users\kevin\upscale-wall-art\` (upscale.bat, input/, output/)

### Models Available

All at `C:\Program Files\Upscayl\resources\models\`:

| Model | Use Case |
|-------|----------|
| `ultrasharp-4x` | Wall Art, Poster — maximale Schärfe |
| `high-fidelity-4x` | Originaltreu, Foto-ähnlich |
| `remacri-4x` | Gut für Fotos |
| `digital-art-4x` | Illustrationen, digitale Kunst |
| `ultramix-balanced-4x` | Ausgewogen, Allround |
| `upscayl-lite-4x` | Schnell, weniger detailreich |
| `upscayl-standard-4x` | Standard |

**Empfehlung Wall Art:** `ultrasharp-4x` — maximale Schärfe für Druck.

### CLI Flags Reference

| Flag | Purpose | Default | Recommendation |
|------|---------|---------|----------------|
| `-i` | Input path (file or **directory**) | — | required |
| `-o` | Output path (file or directory) | — | required |
| `-s` | Scale factor | 4 | 4 for wall art |
| `-n` | Model name | realesrgan-x4plus | ultrasharp-4x |
| `-m` | Model folder path | ./models | full path to models/ |
| `-f` | Output format | png | png (lossless) |
| `-t` | Tile size | 0 (auto) | 256 (stabiles VRAM) |
| `-g` | GPU device | auto | auto |
| `-c` | Compression | 0 | 0 (lossless) |
| `-j` | Threads load:proc:save | 1:2:2 | default |
| `-x` | TTA mode (better quality, slower) | off | omit for speed |
| `-v` | Verbose | off | use for debugging |

### Resolution Targets

| Input | Scale | Output | Use Case |
|-------|-------|--------|----------|
| 1024×1024 | 4× | 4096×4096 | Oracle card (300 DPI A4) |
| 784×1168 | 4× | 3136×4672 | Wall art poster (40×60cm) |
| 784×1168 | 6× | 4704×7008 | Wall art XL (60×90cm) |

### Wall Art Automated Pipeline (Drive → Upscale → Jerry's Brain)

**Trigger:** Scott sagt "Wall Art von Drive holen" oder ähnlich.

**Komplette Pipeline (keine Rückfragen, kein Token-Verbrauch, alles lokal):**

1. Google Drive search `"WallArt*.jpg"` → finde alle Wall-Art-Bilder (max 10)
2. Download alle nach: `C:\Users\kevin\upscale-wall-art\input\`
3. Batch-Upscale: `upscayl-bin.exe -i input/ -o output/ -s 4 -n ultrasharp-4x -m "C:\Program Files\Upscayl\resources\models" -f jpg -g auto -t 256 -c 95`
4. Kopieren nach: `D:\jerrys-brain\wallart\`
5. Testbilder aufräumen

**Details:**
- **Suche:** `python google_api.py drive search "wallart" --max 10`
- **Download pro Datei:** `python google_api.py drive download FILE_ID --output "C:\Users\kevin\upscale-wall-art\input\NAME.jpg"`
- **Zielordner:** `D:\jerrys-brain\wallart\` (flach ablegen, keine Unterordner)
- **Verifikation:** PIL checken + Dateigröße prüfen
- **Output-Format:** JPG 95% (kleiner als PNG, reicht für Wall Art Druck)
- **Kein Token-Verbrauch** — alles lokal auf RTX 3050, kein API-Call

### Pitfalls

- **VRAM limit:** RTX 3050 (4GB) needs `-t 256`. Default `-t 0` (auto) can cause `vkAllocateMemory failed -2`. Use `-t 256` for stable operation.
- **`pip install realesrgan` DOES NOT WORK** — builds `basicsr` from source, fails on Python 3.14 (KeyError: `__version__`). Don't attempt it. Use `upscayl-bin.exe` which comes pre-compiled with Vulkan GPU support.
- **`vkAllocateMemory failed` warnings** are harmless if the file still processes successfully. Only worry if the file doesn't appear in output/.
- **Upscayl must be installed** for the binary to exist. If not installed, download from https://github.com/upscayl/upscayl/releases (free, open source).
- **Output format:** Always use `-f png` for lossless quality. JPG compression artifacts compound across multiple generations.

## 3. GitHub Actions CI

**Location:** `.github/workflows/build-deck.yml` in the Rick Sanchez repo root. Also available as `templates/github-actions.yml` in this skill.

**Pipeline stages (3 parallel):**
1. 🔍 **Proofreader** — format check (blocks build on errors)
2. 🏗️ **Build PDFs** — runs `html_build.py`, uploads artifacts
3. 📝 **Grammar** — runs `proofreader.py --grammar` in parallel with build

**Activation:** Triggers automatically when the repo is pushed to GitHub. Also supports `workflow_dispatch` with deck-name input.

**Template ready at:** `scripts/proofreader.py` + `.github/workflows/build-deck.yml` already in the Rick Sanchez repo (committed to git).

## 4. LanguageTool Grammar Check

Uses **LanguageTool Public API** (https://api.languagetool.org/v2/check) — NOT the Java-based local server.

**Why not python packages:**
- `pylanguagetool` — uses deprecated `pkg_resources`, broken on Python 3.14
- `language-tool-python` — wraps Java LanguageTool server, requires Java runtime

**Working approach:** Direct HTTP POST with `urllib` (built-in, no deps):
```python
data = urllib.parse.urlencode({'text': text[:15000], 'language': 'en-US'}).encode()
req = urllib.request.Request('https://api.languagetool.org/v2/check', data=data,
    headers={'Content-Type': 'application/x-www-form-urlencoded'})
with urllib.request.urlopen(req, timeout=15) as resp:
    result = json.loads(resp.read())
```

**Limits:** 15K chars per request (20 requests/min free tier). We chunk at 15K for Product v1 (fits all files except the full Product v1).

## Tool Comparison

| Tool | Effort | Impact | Print | Integration |
|------|--------|--------|-------|-------------|
| proofreader.py | Low (built) | Medium | ❌ | Pre-build (mandatory) |
| Upscayl | Medium | **High** | ✅ | After Grok |
| GitHub Actions | One-time | High | ❌ | Auto on push |
| LanguageTool | Low (built) | Medium | ❌ | `--grammar` flag |

## Git Repo

The Rick Sanchez project is now a git repository (initialized 2026-06-03):
- **Location:** `/c/Users/kevin/Desktop/Rick Sanchez/`
- **Remote:** `vP-Store/jerry-backup` at `/c/Users/kevin/AppData/Local/Temp/jerry-backup/`
- **Commit:** ea9041e — "initial commit: Roacle Oracle Deck project - proofreader, grammar check, GitHub Actions" (358 files)
- **Not yet pushed to GitHub.** Run `git remote add origin <url> && git push -u origin master` when ready.

## 5. Beth's Vision-Based QA Check → beth-qa-agent

Beth's visual QA workflow was migrated to a dedicated skill: **beth-qa-agent** (roacle/beth-qa-agent).

That skill contains:
- `scripts/pdf2pngs.py` — PDF-to-PNG converter with `--from` parameter for custom paths
- `scripts/auto-fix-decks.py` — Auto-fix double asterisks and formatting before QA
- Full delegation template with `vision` + `file` + `terminal` toolsets
- 12 visual + 10 content QA checklist items
- QA report template in German

**Load with:** `skill_view(name='beth-qa-agent')`  
**Workflow:** `auto-fix-decks.py` → `pdf2pngs.py` → `delegate_task(…toolsets=[vision,file,terminal])`
