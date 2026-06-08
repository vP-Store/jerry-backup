---
name: canva-oracle-card-builder
description: "Create Oracle cards, Instagram Carousels, and social media graphics using Canva MCP. Generates designs in Canva, resizes, exports as PNG, saves to Jerry's home. CRITICAL: never use image_generate/Flux for design tasks unless user explicitly requests it."
version: 1.0.0
author: Hermes Agent + User
license: MIT
metadata:
  hermes:
    tags: [canva, oracle-cards, design, mcp, mockups]
    related_skills: [hermes-agent, roacle-oracle-generator]
---

# Canva Oracle Card Builder

## Overview
Use Canva's MCP server (design-focused, not dev-MCP) to create Oracle card mockups, Instagram Carousels, and graphics directly in Canva. No Flux/image-gen tokens consumed — all rendering happens in Canva's cloud.

### CRITICAL RULE: NEVER use image_generate (Flux) unless user explicitly says so
The user's rule: "du sollst niemals flux nutzen außer ich sage es genau"
- **MUST** use Canva MCP (`mcp_canva_*` tools) for ALL design/image creation tasks — Oracle cards, Instagram carousels, social media graphics, mockups, etc.
- **NEVER** substitute with `image_generate` (FAL/Flux) for any design task, even if it seems faster or easier
- This applies to ALL requests for visual content — cards, carousels, social posts, banners — not just when the user says "Canva"
- If Canva MCP tools aren't in the current session, use the Python MCP client fallback (see section below) instead of falling back to `image_generate`
- The only exception: the user explicitly says "Flux" or "image_generate" or names a specific backend

### LANGUAGE RULE: Instagram/Social content = German
All Instagram carousels, captions, slide text, and social media content for Scott MUST be in German. Captured from explicit user request: "alle instagram sachen müssen auf deutsch sein".

## Setup

### Prerequisites
- Node.js v22+ (for `npx`)
- `mcp` Python package installed in Hermes' venv
- `native-mcp` NOT in `skills.disabled` in config.yaml
- Canva account (free tier works for basic create + export)

### Full Setup Checklist

Run these checks in order when Canva MCP tools are not available:

1. **Check if `mcp` package is installed:**
   ```
   pip show mcp
   ```
   If not found, install into Hermes venv:
   ```
   /c/Users/kevin/AppData/Local/hermes/hermes-agent/venv/Scripts/pip3.exe install mcp
   ```
   Without this package, the native MCP client silently skips startup — tools never appear. Check the Hermes venv specifically; system Python may not be the right one.

2. **Check `native-mcp` is not in `skills.disabled`:**
   ```
   grep "native-mcp" "/c/Users/kevin/AppData/Local/hermes/config.yaml"
   ```
   If it shows `- native-mcp` (uncommented), the skill is disabled. Either comment it out (`#- native-mcp`) or remove it entirely. Use `hermes config edit` for safe editing — see Pitfall #7 for why.

3. **Verify `mcp_servers` section exists:**
   ```yaml
   mcp_servers:
     canva:
       command: npx
       args: ["-y", "mcp-remote@latest", "https://mcp.canva.com/mcp"]
       timeout: 180
       connect_timeout: 120
   ```

4. **Test the connection** without restarting:
   ```
   hermes mcp test canva
   ```
   Should return "✓ Connected" and "✓ Tools discovered: 31".

5. **Restart Hermes** for MCP tools to appear as `mcp_canva_*` in the agent's toolset. The native MCP client connects on startup — no hot-reload available for tool injection.

### Config (in Hermes config.yaml)
Add under `mcp_servers`:
```yaml
mcp_servers:
  canva:
    command: "npx"
    args: ["-y", "mcp-remote@latest", "https://mcp.canva.com/mcp"]
    timeout: 180
    connect_timeout: 120
```

### First-Time Auth

Auth flow is tied to the npx mcp-remote process. The browser-based OAuth happens inside the MCP connection lifecycle. Steps:

1. Restart Hermes after completing the setup checklist above
2. On first `mcp_canva_*` tool call, a browser window opens for OAuth — click **Allow** to grant Canva account access
3. After successful OAuth, tools remain available for the Hermes process lifetime
4. To force re-authentication without restart: `hermes mcp login canva`

## Available MCP Tools (31 total)

| Tool | Purpose |
|------|---------|
| `mcp_canva_generate_design` | AI generate from text prompt (query, design_type required) |
| `mcp_canva_resize_design` | Resize existing design to specific dimensions |
| `mcp_canva_export_design` | Export as PNG/PDF/PPTX |
| `mcp_canva_get_design` | Get design metadata |
| `mcp_canva_get_design_candidates` | List AI-generated candidates |
| `mcp_canva_get_design_content` | Get design content/objects |
| `mcp_canva_get_export_formats` | List available export formats |
| `mcp_canva_get_design_pages` | List pages in design |
| `mcp_canva_get_design_thumbnail` | Get thumbnail |
| `mcp_canva_copy_design` | Duplicate a design |
| `mcp_canva_search_designs` | Search designs |
| `mcp_canva_search_folders` | Search folders |
| `mcp_canva_create_folder` | Create folder |
| `mcp_canva_list_folder_items` | List folder contents |
| `mcp_canva_move_item_to_folder` | Move design to folder |
| `mcp_canva_upload_asset_from_url` | Upload image from URL |
| `mcp_canva_import_design_from_url` | Import design from URL |
| `mcp_canva_comment_on_design` | Add comment |
| `mcp_canva_list_comments` | List comments |
| `mcp_canva_reply_to_comment` | Reply to comment |
| `mcp_canva_list_replies` | List replies |
| `mcp_canva_start_editing_transaction` | Start design editing mode |
| `mcp_canva_perform_editing_operations` | Edit elements (text, images, etc.) |
| `mcp_canva_commit_editing_transaction` | Apply editing changes |
| `mcp_canva_cancel_editing_transaction` | Cancel editing |
| `mcp_canva_get_presenter_notes` | Get speaker notes |
| `mcp_canva_list_brand_kits` | List brand kits |
| `mcp_canva_create_design_from_brand_template` | Create from brand template |
| `mcp_canva_create_design_from_candidate` | Create design from AI candidate |
| `mcp_canva_resolve_shortlink` | Resolve short URL |

## Oracle Card Workflow

### Step 1: Generate Design
Use `mcp_canva_generate_design` with:
- **query**: Detailed description of the card (theme, colors, text, style, mood)
- **design_type**: `"poster"` (MUST be "poster" — "custom" fails with "document type not supported")

The AI generates 4 candidates. Each candidate has a `url` (e.g. `https://www.canva.com/d/rAnDoM16CharId`) and a `candidate_id`.

**Known issue**: Generated designs are small (~559×397 px) regardless of prompt. Must resize.

**WARNING**: The 16-character ID from the generated URL (`rAnDoM16CharId`) is NOT the design ID that resize/export tools expect. Those tools require an **exactly-11-character design ID**. To get it, you MUST either:
- Call `create-design-from-candidate` with `design_id: <generated_url>` and `candidate_id: <candidate_id>`
- Call `import-design-from-url` with `url: <generated_url>`
Both return the proper 11-char `design_id`.

### Step 2: Create Design From Candidate
Use `mcp_canva_create_design_from_candidate` with:
- `design_id`: The generated URL (e.g. `"https://www.canva.com/d/rAnD0m16Char"`)
- `candidate_id`: From the generate result (e.g. `"dg-xxxx-xxxx-xxxx-xxxx"`)

This returns a proper 11-character `design_id` that all other tools accept.

Alternatively, use `mcp_canva_import_design_from_url` with `url: <generated_url>`.

### Step 3: Resize to Oracle Format
Use `mcp_canva_resize_design` with:
- `design_id`: The 11-char design ID (NOT the 16-char URL slug)
- `design_type`: `{"width": 1080, "height": 1920}` (object, NOT separate width/height params)

**Oracle card portrait**: `1080 × 1920` px (standard card ratio)

### Step 4: Export
Use `mcp_canva_export_design` with:
- `design_id`: The 11-char design ID
- `format`: `{"type": "png"}` (object, NOT a string)

### Step 5: Download
The export returns a pre-signed URL. Download via curl or Python to the Canva folder. Parse the JSON `content[0].text` field for the download URL.

### Step 6: Save to Jerry's Home
All Canva exports go to: `D:\\\\jerrys-brain\\\\canva\\\\`
Naming convention: `{deck-name}-{card-name}.png`

## Instagram Carousel Workflow

### Overview
Create 5-10 slide carousels for Instagram using Canva. Each slide is a separate page in the same design.

### Step 1: Generate Base Design
Use `mcp_canva_generate_design` with:
- **query**: Describe the carousel theme (e.g., "Spiritual Instagram carousel, dark purple background, moon and stars, ethereal, 5 slides, clean areas for text")
- **design_type**: `\"instagram-post\"` (NOT \"poster\" — carousels need Instagram's format)

### Step 2: Create From Candidate
Use `mcp_canva_create_design_from_candidate` to get a proper 11-char design_id.

### Step 3: Add Slides (Pages)
Use `mcp_canva_start_editing_transaction` + `mcp_canva_perform_editing_operations` + `mcp_canva_commit_editing_transaction` to add pages for each carousel slide.

After creating all pages, use `mcp_canva_get_design_pages` to verify.

### Step 4: Format & Export
- **Resize**: Not needed for Instagram posts (already correct format)
- **Export**: `mcp_canva_export_design` with `format: {\"type\": \"png\"}`
- Canva exports multi-page designs as a ZIP containing individual PNGs per page

### Step 5: Download
Extract the ZIP or individual slide URLs. Save to `D:\\\\jerrys-brain\\\\canva\\\\carousels\\\\`.

### Step 6: Text Overlay
Use `mcp_canva_perform_editing_operations` to add text elements to each slide. Or export first and let the user add text in Instagram's editor if they prefer.

### Carousel Structure (5-slide template for spiritual content)
1. **Titelfolie**: Theme title + visual hook
2. **Inhalt 1**: First point/practice/sign
3. **Inhalt 2**: Second point
4. **Inhalt 3**: Third point
5. **Abschluss**: Summary + CTA (Speichern/Folgen)

### Alternative: Image Upload + Text Overlay
If the user already has 5 background images (e.g., generated elsewhere):
1. `mcp_canva_upload_asset_from_url` to upload each image to Canva
2. Create a fresh design with `design_type: \"instagram-post\"`
3. Add images as background on each page via editing operations
4. Add text elements (title, body, CTA)
5. Export as PNG/ZIP

### Important: Canva MCP Availability
If `mcp_canva_*` tools are NOT in your session (session started before Canva MCP was configured), do NOT fall back to `image_generate` (Flux). Use the Python MCP client fallback (see section above) or tell the user to restart Hermes so tools load.

## Fallback: Python MCP Client (When Tools Aren't In-Session)

If this Hermes session was started before Canva MCP was configured, `mcp_canva_*` tools won't appear. Do NOT restart session — use the Python `mcp` library directly via `execute_code` or a terminal script instead.

### ⚠️ CRITICAL: Python MCP Fallback Requires Browser OAuth

The Python fallback (`mcp.client.stdio`) starts a **fresh `npx mcp-remote` process**
that has its own OAuth session. Unlike the Hermes-native MCP client (which uses the
already-authenticated Hermes config), this fresh process needs a browser-based OAuth
flow to complete — which **cannot work in a headless terminal**. The connection will
establish (`✓ Connected`, `✓ Tools discovered: 31`) but every tool call returns empty
or `JSONDecodeError` because the npx proxy hasn't authorized.

**When to use the Python MCP fallback:**
- ✅ If you already authorized Canva MCP in a previous Hermes session (session-persistent)
- ❌ If this is the first time or after Hermes restart (needs fresh OAuth in browser)

**Workaround when Python MCP fails:** Use Pillow (`pip install Pillow`) to overlay
text on images directly — this produces Instagram-ready PNGs without any MCP/OAuth:

```python
from PIL import Image, ImageDraw, ImageFont, ImageFilter

img = Image.open("background.png").convert("RGBA")
overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
draw = ImageDraw.Draw(overlay)
# Semi-transparent gradient at bottom
for y in range(h - 500, h):
    alpha = int(180 * (1 - (h - y) / 500))
    draw.rectangle([(0, y), (w, y)], fill=(0, 0, 0, alpha))
img = Image.alpha_composite(img, overlay).convert("RGB")
draw = ImageDraw.Draw(img)
# Add title text
font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 64)
draw.text((x, y), "Title", fill=(255, 255, 255), font=font)
# Add subtitle
font_sub = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 36)
draw.text((x, y + 100), "Subtitle", fill=(232, 213, 245), font=font_sub)
img.save("slide.png", "PNG")
```

### Python Script Template

Write a script that:
1. Connects to Canva MCP via `mcp.client.stdio`
2. Generates a design with `design_type: "poster"`
3. Creates a design from candidate to get a proper 11-char `design_id`
4. Resizes to 1080×1920
5. Exports as PNG
6. Downloads the URL

Key import pattern:
```python
import asyncio, json, re, urllib.request
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

server_params = StdioServerParameters(
    command="npx",
    args=["-y", "mcp-remote@latest", "https://mcp.canva.com/mcp"],
)
async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        await session.initialize()
        # ... call tools
```

### Parameter Formats (Critical!)

| Tool | Parameter | Format | Example |
|------|-----------|--------|---------|
| `generate-design` | `design_type` | string | `"poster"` |
| `resize-design` | `design_type` | object | `{"width": 1080, "height": 1920}` |
| `export-design` | `format` | object | `{"type": "png"}` |
| `create-design-from-candidate` | `design_id` | generated URL (full) | `"https://www.canva.com/d/..."` |
| `create-design-from-candidate` | `candidate_id` | string | `"dg-xxxx-..."` |

### Parsing Tool Results

All Canva MCP responses return `content[0].text` as a JSON string (not a raw Python dict). Always:
```python
text_val = result.content[0].text
data = json.loads(text_val)  # This is the actual response
```

For error responses, `text_val` is an error message string (not valid JSON), so check with try/except.

## Critical API Parameter Formats

- `generate-design`: `design_type` must be `"poster"` (NOT `"custom"` — this returns "document type not supported"). Returns designs with 16-char URL slugs.
- `create-design-from-candidate`: Takes `design_id` (full URL string) + `candidate_id`. Returns a proper 11-char design_id.
- `resize-design`: Takes `design_id` (11 chars, regex-validated) + `design_type` as OBJECT: `{"width": 1080, "height": 1920}` — NOT separate width/height fields.
- `export-design`: Takes `design_id` (11 chars) + `format` as OBJECT: `{"type": "png"}` — NOT a string.

## Pillow Text Overlay Fallback (When Canva MCP Auth Fails)

If the Python MCP client fallback fails because Canva OAuth can't complete headlessly (see Pitfall #13), use Python Pillow to add text directly onto existing images. This requires no API keys, no browser interaction, and produces Instagram-ready PNGs.

### Quick Script Pattern

```python
from PIL import Image, ImageDraw, ImageFont

img = Image.open("background.png").convert("RGBA")
overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
draw = ImageDraw.Draw(overlay)
for y in range(img.height - 500, img.height):
    alpha = int(180 * (1 - (img.height - y) / 500))
    draw.rectangle([(0, y), (img.width, y)], fill=(0, 0, 0, alpha))
img = Image.alpha_composite(img, overlay).convert("RGB")
draw = ImageDraw.Draw(img)
font_title = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 64)
font_sub = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 36)
lines = title.split("\\n")
y = 60
for line in lines:
    bbox = draw.textbbox((0, 0), line, font=font_title)
    draw.text(((img.width - (bbox[2]-bbox[0])) // 2, y), line, fill="white", font=font_title)
    y += 90
sub_lines = subtitle.split("\\n")
y = img.height - 60 - len(sub_lines) * 45
for line in sub_lines:
    bbox = draw.textbbox((0, 0), line, font=font_sub)
    draw.text(((img.width - (bbox[2]-bbox[0])) // 2, y), line, fill=(232, 213, 245), font=font_sub)
    y += 50
img.save("output.png", "PNG")
```

### Carousel Structure (5-slide spiritual template)
1. **Slide 1**: Titel — theme title + subtitle
2. **Slide 2**: Inhalt 1 — first sign ("1. Plötzliche Eingebungen")
3. **Slide 3**: Inhalt 2 — second point ("2. Intensive Träume")
4. **Slide 4**: Inhalt 3 — third point ("3. Ein starkes Bauchgefühl")
5. **Slide 5**: Abschluss — fourth point + CTA ("Folgen @vpstore")

### Carousel Output Path
```
C:\\Users\\kevin\\Desktop\\instagram-carousel\\fertig\\slide_{1-5}.png
```

### Reusable Script
A complete runnable copy is saved at `scripts/build_carousel_pillow.py` — customize the SLIDES array for different carousels.

## Pitfalls

1. **Small initial size**: `generate_design` always produces ~559×397 px designs. Always follow with `resize_design` to 1080×1920.

2. **Secret redaction**: Export URLs contain AWS credentials (`AKIAQY...UJ26`). Hermes' secret redactor truncates them, making curl/Python download fail. **Workaround**: The hermes agent in the same session can still download successfully because it accesses the URL before redaction. If download fails in a script, use urllib.request directly from the same Python process that calls the MCP tools — the URL never hits the log.

3. **Edit URLs are clean**: `https://www.canva.com/design/{ID}/edit` — no redaction, usable for manual tweaking.

4. **OAuth expiry**: MCP session persists for the Hermes process lifetime. If auth expires, restart Hermes to re-authenticate.

5. **Design quality**: Canva's AI generation produces decent results but may not match hand-crafted quality. Use editing tools (`start_editing_transaction` + `perform_editing_operations`) to refine text, colors, and element positioning after generation.

6. **Export formats**: Use `get_export_formats` to check available options for a design before exporting.

7. **Config editing via execute_code corrupts the file**: Using `read_file` + `write_file`/`patch` to modify `config.yaml` from `execute_code` is DANGEROUS. The `read_file` tool prepends `LINE_NUM|` prefixes that become part of the actual file content if written back. **Always use `hermes config edit`** (opens in $EDITOR) or direct heredoc/cat operations from terminal for config changes. If you must use execute_code, use terminal() with bash heredocs or Python file operations directly, not the Hermes file tools.

8. **Tools not appearing after setup**: Even with mcp installed, native-mcp enabled, and config correct, MCP server tools only load at Hermes startup. A session started before the fix will not see `mcp_canva_*` tools. Use the Python MCP client workaround (see section above) instead of restarting — or restart Hermes for native tool injection. Run `hermes mcp test canva` to verify the server works before restarting.

9. **`design_type: "custom"` fails**: Canva's generate-design only accepts specific design types. Use `"poster"` for Oracle cards. Other valid options: `"presentation"`, `"document"`, `"whiteboard"`, `"instagram-post"`, `"instagram-story"`.

10. **11-char design ID requirement**: The URL slug from generated designs (e.g. `nNj5GSXNreehJwn` — 16 chars) is NOT the design ID that `resize-design` and `export-design` expect. Those tools validate a regex for exactly 11 characters. You MUST first call `create-design-from-candidate` or `import-design-from-url` to get a proper 11-char `design_id`.

11. **Quota limits**: Canva's free tier has a daily generation quota. Error message: `"User has reached their quota limit"`. Wait 24 hours or upgrade Canva plan. The quota applies per account, not per design — each `generate-design` call counts.

12. **Result parsing**: `call_tool()` returns `content` as a list of `TextContent` objects. Access the JSON via `result.content[0].text`, NOT by trying to access properties directly. The text is a JSON string (for success) or an error string (for failures).

13. **Python MCP fallback OAuth failure**: The Python MCP client (mcp.client.stdio) starts a fresh `npx mcp-remote` process that requires interactive browser-based OAuth. On a headless/server environment, this produces empty responses that fail JSON parsing with `JSONDecodeError: Expecting value: line 1 column 1 (char 0)`. The mcp-remote logs will show `[Local→Remote] tools/call` followed by `[Remote→Local] 1` and then `Shutting down...` with no valid response data. **Workaround**: Use the Pillow Text Overlay Fallback (see above) instead — it requires no browser interaction and no API keys. The Hermes native MCP client (`mcp_canva_*` tools) handles auth differently via port sharing and WILL work once loaded in-session after a restart.

## User Preferences (Scott)

- **Instagram content: ALL text in German** — titles, subtitles, CTAs, captions.
  Scott's IG account (@vpstore) serves a German-speaking audience.
- **NO Flux/image_generate** for images unless explicitly requested.
  Prefers Canva designs or Pillow-based text overlays on existing backgrounds.
- For carousels with text-on-image: use Pillow (Python) as primary approach,
  Canva MCP as secondary when editing operations are needed.

All Canva downloads are stored at:
```
D:\jerrys-brain\canva\
```
This is Jerry's personal folder on the external 2TB drive.

## Example Session Prompt

```
Use mcp_canva_generate_design to create an Oracle card with:
- query: "Ethereal oracle card titled [TITLE] with text [TEXT]. 
  [Color/style description]. Oracle card format portrait."
- design_type: "poster"  # MUST be "poster", not "custom"

Then mcp_canva_create_design_from_candidate with the URL and candidate_id
to get a proper 11-char design_id.

Then mcp_canva_resize_design with design_type={"width": 1080, "height": 1920}.

Then mcp_canva_export_design with format={"type": "png"}.

Download the export URL and save to D:/jerrys-brain/canva/[filename].png.
```
