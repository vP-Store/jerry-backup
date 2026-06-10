---
name: ebook-generator
description: "Generiert Premium-eBooks als PDF — Cover + Inhalt + HTML+CSS + QA. Workflow für weltweiten Etsy-Verkauf. Alle eBooks auf ENGLISCH."
version: 1.1.0
author: Jerry Smith
metadata:
  hermes:
    tags: [ebook, pdf, generator, etsy, premium]
---

# eBook Generator — Workflow & Skills

## Überblick

Generiert ein komplettes Premium-eBook als A4-PDF:
1. **Content schreiben** (Jerry/LLM) — 25+ Seiten, Englisch
2. **Cover-Bild** generieren (Pillow Gradient oder image_generate)
3. **content.md** im optimierten Seiten-Format
4. **build_premium.py** → HTML → Playwright → PDF
5. **QA** via qa_ebook.py

## Dateien

| Datei | Zweck |
|-------|-------|
| `D:\jerrys-brain\ebooks\generate_ebook.py` | **Generator** — `--init`, `--build`, `--list` |
| `D:\jerrys-brain\ebooks\_templates\build_template.py` | Build-Template (Param: `{DECK_NAME}`, `{DECK_NAME_SLUG}`) |
| `D:\jerrys-brain\ebooks\_templates\qa_template.py` | QA-Template |
| `templates/pillow_cover.py` | Pillow Gradient Cover Generator (kostenlos, kein API-Call) |

Alle eBooks unter: `D:\jerrys-brain\ebooks\<deck-name>\`

## Workflow

### Schritt 1: Thema + Struktur klären

Frage Scott:
- Thema (z.B. "Shadow Work for Beginners")
- Zielgruppe, Ton (warm/akademisch/mystisch)
- Kapitel-Struktur oder aus Master-xlsx übernehmen

### Schritt 2: Inhalt schreiben

Content in `content.md` mit `<!-- PAGE N -->` Markern.
Jede Seite ~300-400 Wörter auf A4.
Format: Englisch, warm, direkt ("you"), kurze Absätze.

**WICHTIGE FORMAT-REGELN:**
- Header: `#` (H1), `##` (H2), `###` (H3)
- Bold: `**text**`
- Italic: `*text*`  
- Listen: `- ` with Bullets
- Items: `**1.**` etc.
- Divider: `---`
- Kein Text vor dem ersten `<!-- PAGE 1 -->` Marker!
- PAGE Marker: `<!-- PAGE N -->` (GROSS, mit Leerzeichen)

### Schritt 3: Verzeichnis anlegen

```bash
mkdir -p "D:/jerrys-brain/ebooks/<deck-name>/"
```

**Achtung Windows-Sonderzeichen:** `?`, `&` etc. im Titel → Slug manuell bereinigen!
- `?` → entfernen
- `&` → `and`
- Umlaute (ü, ä, ö) funktionieren pfadseitig

### Schritt 4: Cover-Bild generieren

**EMPFOHLEN (kostenlos): Pillow Gradient-Cover**

Skript in `templates/pillow_cover.py`:

```bash
python pillow_cover.py --output cover.jpg \
    --color1 "#2d1b4e" --color2 "#1a6b6b" \
    --title "Your Title" --subtitle "Your Subtitle"
```

Das Skript erzeugt ein 1240×1754px A4-JPEG. Farben pro Thema wählen:
- Gold/Amber/Purple → Manifestation, Self-Love
- Navy/Silver/Moonlight → Sleep, Letting Go  
- Grün/Blau/Sanft → Trauma Healing, Mindfulness
- Deep Purple/Teal → Narcissistic Abuse, Codependency
- Orange/Gold/Sunset → Morning/Evening Rituals, Self-Discovery

**⚠️ image_generate (FAL/Flux) KOSTET EXTRA! Siehe Warnung unten.**

### Schritt 5: Premium-PDF bauen

build_template.py wird beim `--init` zu `build_ebook.py` kopiert.

```bash
python "D:/jerrys-brain/ebooks/generate_ebook.py" --build <slug>
```

### Schritt 6: QA

```bash
python "D:/jerrys-brain/ebooks/<deck>/qa_ebook.py"
```

### Schritt 7: Feinschliff

Bei Bedarf:
- Canva MCP für manuelles Cover-Tuning
- Seiten neu verteilen bei Überlauf
- QA-Warnings (bold-Marker, 1-2 Seiten Overflow) oft kosmetisch → akzeptieren

## Batch Production (10+ eBooks via Subagent Delegation)

Für Massenproduktion: delegiere jedes eBook als eigenen Subagent-Task, nacheinander (1 für 1, nicht parallel — spart Tokens).

### Subagent-Prompt

**Context (immer setzen):**
```
KEIN image_generate. Cover mit Pillow Gradient.
ENGLISCH Content. content.md erste Zeile = <!-- PAGE 1 -->.
generate_ebook.py in D:/jerrys-brain/ebooks/
```

**Goal (pro eBook):**
```
Erstelle eBook: "{English Title} — {tagline}"
Slug: {slug}
Ordner: D:/jerrys-brain/ebooks/{slug}/

1. content.md: 25 Seiten, Englisch, warm/direkt
   Kapitel: {Title, Welcome, 4-6 Theorie-Kapitel, 30 Prompts (6 Seiten), Journal, Resources, Closing}
   Format: <!-- PAGE N -->, ◆ gold bullets, --- dividers
   ~300-400 Wörter/Seite

2. Cover: Pillow Gradient (Farbpalette nennen)

3. Build: python generate_ebook.py --build {slug}
4. QA: python qa_ebook.py im Ordner
5. Report: Seiten, Wörter, PDF-Pfad
```

### Typische Kapitel-Struktur

| Abschnitt | Seiten | Beschreibung |
|-----------|--------|-------------|
| Title + Welcome | 1-2 | Titelblatt + Einführung |
| Theorie (2-4 Kapitel) | 3-10 | Was, Warum, Wie |
| 30 Prompts / Übungen | 6 | 5 Prompts pro Seite |
| Praxis (Journal, Rituale) | 2-3 | Anwendbare Übungen |
| Resources + Closing | 2-3 | Bücher, Apps, Segenswunsch |

### Token-Kosten

~1-2M Input Tokens bei DeepSeek via Nous (ca. $0.27/M = ~$0.54/ebook).
Für 10 eBooks ~$5.40 — günstiger als ein einzelner image_generate Call.

### Nachbearbeitung (SESSION-ENDE — PFLICHT!)

Nach JEDER eBook-Session:

1. **Master-xlsx updaten** — Eintragen unter `D:\jerrys-brain\vpdeDigital_Product_Master.xlsx`:
   - Sheet `eBooks (Ideen)` → Status von `🔴 Idee` auf `✅ Fertig`
   - Englischen Slug + PDF-Pfad in die Notizen-Spalte

2. **Skills/Memory updaten** — Neue Pitfalls, Workflow-Erkenntnisse, User-Korrekturen

3. **User-Bericht** — Zusammenfassung: Was wurde erstellt, wo liegt es, nächste Schritte

NIE eine Session beenden ohne diese 3 Schritte!

## CRITICAL: content.md Format

The content.md is the SOURCE OF TRUTH for page layout. Every mistake here creates bad PDFs.

### Format Rules (HARD REQUIREMENTS)

```
<!-- PAGE 1 -->
# Page Title
Content here...

<!-- PAGE 2 -->
More content...
```

- **Markers**: `<!-- PAGE N -->` — ALL CAPS, space before N, NO colon or text after number
- **No text before first marker**: The regex split (`r'<!-- PAGE \d+[^>]*-->'`) puts everything before marker 1 as i=0, which is SKIPPED. ZERO content before `<!-- PAGE 1 -->`.
- **300-400 words per page**: A4 at 11pt font + 1.65 line-height = ~350 words. Measure your blocks.
- **Chapters span multiple pages**: Fine. Each chunk needs its own marker.
- **No markdown within PAGE markers**: The `<!--` is literal HTML comment syntax. Must be exactly `<!-- PAGE N -->`.

### Page Fill Targets

| Content type | Words/page | Notes |
|-------------|-----------|-------|
| Text chapter | 280-400 | Split long chapters |
| Prompts list | 150-250 | 10 prompts per page |
| Journal page | 50-80 | Intentional; has writing lines |
| Closing / Resources | 200-300 | Fill with resources + CTAs |

## Premium HTML/CSS Design System

Built into `_templates/build_template.py`:

| Element | CSS | Notes |
|---------|-----|-------|
| Headings | Playfair Display, 22pt H1 | Gold #c4a24a for H2 |
| Body | Cormorant Garamond, 11pt | Line-height 1.65 |
| Cover fonts | Playfair 42pt title, Dancing Script tagline | Over gradient overlay |
| Accent color | #c4a24a (gold) | Bullets, dividers, footer page numbers |
| Background | #f5f0e6 (warm cream) | Inner pages |
| Cover overlay | Linear gradient rgba(26,26,46,0.2→0.95) | Ensures white text readability |
| Dividers | Gold gradient `to right, transparent, #c4a24a, transparent` | Between sections |
| Bullets | ◆ gold diamond | Not `-` or `*` |
| Page footer | Fixed bottom with gold page number | Footer: "Title — vpdeDigital | N" |

### Cover Image Embedding

**CRITICAL**: The cover.jpg must be embedded as Base64 data URI in the HTML. File:// paths are unreliable with Playwright Chromium PDF rendering.

```python
with open("cover.jpg", "rb") as f:
    b64 = base64.b64encode(f.read()).decode()
cover_uri = f"data:image/jpeg;base64,{b64}"
```

This inflates HTML size by ~1MB (for a typical cover JPG) but guarantees rendering.

## Build Pipeline

```
content.md  →  build_ebook.py  →  ebook_premium.html  →  Playwright Chromium  →  PDF
```

1. `read_content(content.md)` — splits on `<!-- PAGE N -->` markers, skips i=0
2. `md_to_html(block)` — converts each page's content to styled HTML
3. `build_html(pages)` — assembles full document with cover page + all content pages
4. Playwright renders `file:///` path to A4 PDF
5. QA script checks pages, words, chapters, cover image

## Generator Usage

### Init a new ebook
```bash
cd D:/jerrys-brain/ebooks/
python generate_ebook.py --init "Deck Name"
```

Creates directory + copies `_templates/build_template.py` and `_templates/qa_template.py` with `{DECK_NAME}` and `{DECK_NAME_SLUG}` replaced.

### Build (after content.md + cover.jpg exist)
```bash
python generate_ebook.py --build deck-name-slug
```

Runs Playwright build + QA, reports results.

### List existing ebooks
```bash
python generate_ebook.py --list
```

## Common Pitfalls

### 1. Content before first PAGE marker creates blank page
**Fix**: ZERO text before `<!-- PAGE 1 -->`. The regex skips i=0.

### 2. Page markers with colons fail to split
**Fix**: Use `<!-- PAGE N -->` — NOT `<!-- Page N: Title -->`, `<!-- Page N -->`, or any variant.

### 3. Cover.jpg not embedding in PDF
**Fix**: Use Base64 data URI, not file:// path. The HTML renderer opens from a temp context where relative paths may not work.

### 4. Pages with < 100 words feel empty
**Fix**: Combine small sections. Journal page is the ONLY exception (intentional writing space).

### 5. Chromium page-break failure with flex layouts
**Fix**: All `.page` divs use `overflow: hidden` + `page-break-after: always`. No `display: flex` on body.

### 6. Footer shows wrong page number
**Fix**: Page numbers come from `page_num` in `build_html()`, not from `<!-- PAGE N -->` values.

### 7. Canva MCP transport errors
**Fix**: Canva's `mcp-remote` relies on HTTP-first transport. Direct subprocess calls close after init. Use Hermes' own MCP client instead (`hermes mcp test canva`).

### 8. Nous Provider model names
**Fix**: When using Nous provider, model names use OpenRouter prefix format:
- `deepseek/deepseek-v4-flash` (not `deepseek-v4-flash`)
- `openai/gpt-4o`, `anthropic/claude-sonnet-4`, etc.

### 9. Vision Provider setup
**Problem**: `auxiliary.vision.provider: auto` returns 401.
**Fix**: Set explicitly: `hermes config set auxiliary.vision.provider nous` and model to `openai/gpt-4o`.

### 10. Image Generation costs extra (FAL/Flux)
**Problem**: `image_generate` costs extra FAL credits, NOT included in Nous subscription.
**Fix**: Always use Pillow gradient covers (templates/pillow_cover.py) instead. NEVER batch-generate images.

### 11. Windows-filename pitfalls (Sonderzeichen)
**Problem:** `?` im Titel → `OSError: invalid filename`. `&` im Pfad ist shell-unfreundlich.
**Fix:** Slug manuell bereinigen: `?` entfernen, `&` → `and`. Ordner ggf. manuell anlegen.

### 12. Subagent timeout bei max_iterations
**Problem:** Subagent wird nach 600s oder 50 tool calls unterbrochen. Oft ist PDF schon fertig.
**Fix:** Nach Timeout prüfen: `ls -la "D:/jerrys-brain/ebooks/<slug>/"` — existiert PDF? Dann `python qa_ebook.py` manuell nachholen. 1-2 Seiten Overflow akzeptieren.

### 13. build_ebook.py Patch-Fehler
```
**Problem:**

**Problem:** Prompts formatiert als `**1. The Friend Letter**` (bold) → QA-Suche nach `^1\.\s` im PDF-Extrakt findet sie nicht, weil PyMuPDF `**1. The Friend Letter**` ohne fett-Markdown extrahiert.

**Fix:** Prompts IMMER als `1. Title` (ohne **bold**) formatieren — nicht `**1. Title**`. Der QA-Check sucht `^N\. ` pattern im Klartext. Wenn bold-Formatierung gewünscht, per HTML (`<strong>`) im build_template, nicht in content.md.

**Auch in Subagent-Prompts erwähnen:**
```
Prompts als `1. Text` OHNE **bold** (QA sucht `1. ` pattern)
```
```
**Problem:**

`image_generate` (FAL/Flux) **ist NICHT kostenlos im Hermes-Abo enthalten**. Jeder Call kostet extra (FAL-Credits).

**Kostenlos verfügbar:**
- ✅ Pillow Gradient Cover (templates/pillow_cover.py) — 0€
- ✅ LLM (DeepSeek via Nous) — im Abo ($20/Monat)
- ✅ Vision (Bildanalyse) — scheint im Abo
- ✅ Edge TTS — kostenlos
- ❌ Image Gen (FAL/Flux) — kostet extra

**CRITICAL RULE**: NEVER batch-generate images. Immer Pillow Gradient Cover verwenden.

## Hermes Config for This Workflow

| Setting | Value | Notes |
|---------|-------|-------|
| `model.provider` | `nous` | Nous Portal (OAuth via `hermes auth add nous`) |
| `model.default` | `deepseek/deepseek-v4-flash` | OpenRouter naming format |
| `delegation.provider` | `nous` | Subagents also use Nous |
| `delegation.model` | `deepseek/deepseek-v4-flash` | Fixes subagent 32K context issue |
| `auxiliary.vision.provider` | `nous` | NOT `auto` (auto returns 401) |
| `auxiliary.vision.model` | `openai/gpt-4o` | Vision-optimized model |

## Datei-Struktur pro eBook

```
D:/jerrys-brain/ebooks/<deck-name>/
├── content.md              ← QUELLE (mit PAGE Markern)
├── cover.jpg               ← Pillow Gradient Cover
├── build_ebook.py          ← Kopiert von _templates/build_template.py
├── qa_ebook.py             ← Kopiert von _templates/qa_template.py
├── ebook_premium.html      ← Generiertes HTML (zur Kontrolle)
└── <Deck-Name-Slug>_PREMIUM.pdf ← ENDPRODUKT
```

## Support Files

This skill ships with:

| File | Type | Description |
|------|------|-------------|
| `templates/pillow_cover.py` | Template | Reusable gradient cover generator (Pillow, kein API-Call) |
| `references/batch-production-walkthrough.md` | Reference | Detaillierte Walkthrough der 10-eBook-Batch-Produktion |
| `references/shadow-work-build-walkthrough.md` | Reference | Ursprüngliche Build-Walkthrough |

## Next Steps (TODO)

- [ ] Generator-Skript vollständig parametrisierbar (--pages, --lang, --theme-color)
- [ ] Multiple Cover-Stile (minimal, mystical, modern, anger-red)
- [ ] Canva-Integration fixen über Hermes' MCP statt subprocess
- [ ] Batch-Modus für Bulk-eBook-Produktion aus Master-xlsx
- [ ] Metadaten (Autor, ISBN, Keywords) ins PDF
- [ ] EPUB-Export zusätzlich zu PDF