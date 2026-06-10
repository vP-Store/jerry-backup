---
name: canva-mcp-designer
description: "Create designs, mockups, and graphics using Canva's MCP server (https://mcp.canva.com/mcp). Zero Flux-token alternative for Oracle cards, social media graphics, and mockups. 31 tools available via Hermes' native MCP client."
version: 1.0.0
author: Hermes Agent
metadata:
  hermes:
    tags: [canva, mcp, design, oracle-cards, mockups, creative]
    related_skills: [affirmation-cards-builder, html-pdf-builder]
---

# Canva MCP Designer

## Overview

Use Canva's MCP server (at `https://mcp.canva.com/mcp`) to create designs directly from Hermes. No Flux tokens consumed — all rendering happens on Canva's servers. 31 tools available for creating, editing, exporting, and managing designs.

## Setup

### 1. Prerequisites

- Node.js v22.16+ (for `npx mcp-remote`)
- `pip install mcp` (Hermes MCP client — check with `python -c "import mcp; print('OK')"`)

### 2. Add to Hermes Config

Add to `~/.hermes/config.yaml` under `mcp_servers`:

```yaml
mcp_servers:
  canva:
    command: "npx"
    args: ["-y", "mcp-remote@latest", "https://mcp.canva.com/mcp"]
    timeout: 180
    connect_timeout: 120
```

### 3. Restart & Authorize

1. Restart Hermes (`/quit` then `hermes`)
2. On first start, a browser tab opens — click **Allow** for OAuth
3. Verify: `hermes mcp test canva` or `hermes mcp list`

### 4. Verification

```bash
hermes mcp list        # should show canva as ✓ enabled
hermes mcp test canva  # should connect successfully
```

## Oracle Card Workflow (Proven)

Use this sequence for creating Oracle cards:

### Step 1: Generate

```
mcp_canva_generate_design
  query="Ethereal oracle card titled \"Theme Title\" with text \"Card text here\".
         Deep indigo background, gold celestial motifs, elegant serif typography."
  design_type="custom"
```

**⚠️ Known issue:** `generate_design` creates small designs (~559×397px). Always resize.

### Step 2: Resize

```
mcp_canva_resize_design
  design_id="<design_id>"
  width=1080
  height=1920
```

### Step 3: Export

```
mcp_canva_export_design
  design_id="<design_id>"
  format="png"
```

### Step 4: Download & Save

The export URL contains AWS credentials that get redacted by Hermes' secret detection (`AKIAQY...UJ26`). Use one of:
- **Python requests** to download the URL
- **curl** (may need Python fallback)
- **Canva Edit URL** (`https://www.canva.com/design/<id>/edit`) for manual tweaking

Save to the project folder (e.g., `D:\jerrys-brain\canva\<deck-name>-oracle.png` for Jerry's Brain).

### Full Example

```python
# Pseudocode — delegate or use multi-step terminal/execute_code
1. generate_design(query="...", design_type="custom")
2. get design_id from response
3. resize_design(design_id, 1080, 1920)
4. export_design(design_id, "png")
5. download export URL → save to D:/jerrys-brain/canva/<name>.png
```

## Available Tools (31 total)

| Category | Tools |
|----------|-------|
| **Create** | `generate_design`, `create_design_from_candidate`, `create_design_from_brand_template`, `copy_design` |
| **Edit** | `start_editing_transaction`, `perform_editing_operations`, `commit_editing_transaction`, `cancel_editing_transaction` |
| **Export** | `export_design`, `get_export_formats`, `get_design_thumbnail` |
| **Resize/Auto** | `resize_design`, `import_design_from_url` |
| **Read** | `get_design`, `get_design_candidates`, `get_design_content`, `get_design_pages`, `search_designs` |
| **Assets** | `get_assets`, `upload_asset_from_url` |
| **Folders** | `create_folder`, `list_folder_items`, `search_folders`, `move_item_to_folder` |
| **Comments** | `comment_on_design`, `list_comments`, `reply_to_comment`, `list_replies` |
| **Other** | `resolve_shortlink`, `get_presenter_notes`, `list_brand_kits` |

## Design Tips for Oracle Cards

- **Dimensions:** 1080×1920px (standard portrait Oracle card)
- **Color palette:** Deep indigo (#20123a) + gold (#bfa75b) tested well for mystical themes
- **Typography:** Request serif fonts (Playfair Display, EB Garamond) for elegance
- **Use `resize_design`** after `generate_design` — the latter creates at small default size
- The edit URL (`https://www.canva.com/design/<id>/edit`) allows Scott to tweak manually

## Pitfalls

### 1. `generate_design` creates small designs

Default output is ~559×397px. Always call `resize_design` afterwards to get the correct Oracle card size (1080×1920).

### 2. Export URLs get redacted by Hermes secrets

The AWS S3 pre-signed URLs contain `X-Amz-Credential=AKIA...` patterns. Hermes' `security.redact_secrets: true` replaces the credential with `...`, breaking curl downloads. Solutions:
- Use `curl` with the truncated URL may fail → use Python `requests.get(url)` instead
- Use the clean **Canva Edit URL** for manual access
- Temporarily disable secret redaction if doing bulk downloads (`hermes config set security.redact_secrets false` then restart — **not recommended** as permanent change)

### 5. npx mcp-remote via subprocess fails for tool calls

Direct `subprocess.run(["npx", "-y", "mcp-remote@latest", "https://mcp.canva.com/mcp"], input=json_payload)` does NOT work. The mcp-remote proxy uses HTTP-first transport — it connects to the remote server, but the STDIO input (JSON-RPC tool call) is never forwarded. The proxy starts, connects, then immediately shuts down.

**Fix:** Always use Hermes' integrated MCP client. Either:
- `hermes mcp test canva` for connectivity checks
- The `mcp` Python package's `stdio_client` + `ClientSession` for programmatic use
- Let Hermes handle the MCP transport internally

Manually calling `mcp-remote` via subprocess is unreliable for tool execution.

### 6. Canva.com is blocked in Hermes' browser environment

The browser tool can't navigate to `canva.com` (net::ERR_CONNECTION_CLOSED). Scott needs to open edit URLs manually in his own browser.

### 4. Edit URL format

After `generate_design`, the edit URL is available in the response as something like `https://www.canva.com/d/<short_id>`. The MCP server also returns a `resolve_shortlink` tool to get the full edit URL.

### 5. OAuth flow required on first connection

First-time setup requires a browser-based OAuth approval. Scott must click "Allow" in the popup.

### 6. File destination convention

Always save Canva exports to `D:\jerrys-brain\canva\` (Jerry's Zuhause), not project-specific folders. Name files with the deck/design name + variant suffix.

## References

See `references/oracle-card-test-2026-06-07.md` for the initial test session transcript and exact tool calls used.

### Quick Command Reference

```bash
# Check connection
hermes mcp list
hermes mcp test canva

# List available tools
hermes chat -q "List all mcp_canva tool names" --yolo

# Verify saved export file
ls -la D:/jerrys-brain/canva/
file D:/jerrys-brain/canva/<filename>.png
```
