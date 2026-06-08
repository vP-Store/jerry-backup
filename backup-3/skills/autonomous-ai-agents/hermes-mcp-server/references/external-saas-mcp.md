# Connecting Hermes to External SaaS MCP Servers

Generic pattern for wiring Hermes Agent to any SaaS MCP server (Canva, Notion, GitHub, Slack, etc.). The `mcp-remote` bridge translates between Hermes' stdio-native MCP client and the SaaS server's HTTP transport.

## Pattern

```
Hermes Agent → [stdio] → mcp-remote bridge → [HTTP/StreamableHTTP] → SaaS MCP Server
```

## Prerequisites (Any SaaS)

- Node.js v22+ (`node --version` to check)
- `pip install mcp` (Hermes' MCP SDK)
- A valid account on the target SaaS platform
- First-time OAuth approval via browser

## Config Template

```yaml
# ~/.hermes/config.yaml
mcp_servers:
  my-saas:
    command: "npx"
    args: ["-y", "mcp-remote@latest", "https://mcp.saas-provider.com/mcp"]
    timeout: 180          # per-tool-call timeout; default 120s is usually fine
    connect_timeout: 120  # initial connection; raise for slow OAuth flows
```

## Canva MCP Server (Specific)

### Endpoint

`https://mcp.canva.com/mcp`

### Config Entry

```yaml
mcp_servers:
  canva:
    command: "npx"
    args: ["-y", "mcp-remote@latest", "https://mcp.canva.com/mcp"]
    timeout: 180
    connect_timeout: 120
```

### Available Tools (31 total)

**Design creation & editing:**
- `mcp_canva_create_design` — new blank design (specify dimensions)
- `mcp_canva_generate_design` — AI-generated design from prompt
- `mcp_canva_create_design_from_brand_template` — from brand template
- `mcp_canva_create_design_from_candidate` — from design candidate
- `mcp_canva_copy_design` — duplicate existing design
- `mcp_canva_export_design` — export as PNG, PDF, PPTX, etc.
- `mcp_canva_begin_editing_transaction` — batch editing
- `mcp_canva_commit_editing_transaction` — apply batch edits
- `mcp_canva_cancel_editing_transaction` — discard batch edits

**Assets:**
- `mcp_canva_get_assets` — list assets
- `mcp_canva_upload_asset` — upload file
- `mcp_canva_import_asset_from_url` — import from URL

**Organization:**
- `mcp_canva_list_folder_items` — list folder contents
- `mcp_canva_create_folder` — create folder
- `mcp_canva_search_designs` — search existing designs

**Collaboration:**
- `mcp_canva_comment_on_design` — add comment
- `mcp_canva_reply_to_comment` — reply to comment
- `mcp_canva_list_replies` — list comment replies

### First-Time Setup

1. Add `mcp_servers.canva` to config.yaml
2. Restart Hermes (`/quit` then `hermes`)
3. A browser tab opens — click **Allow** to grant Canva access
4. Verify: `hermes chat -q "List available MCP tools" --yolo`
5. Test: `hermes chat -q "Create a 1080x1920 Canva design named Test and give me the edit URL" --yolo`

### Known Issues (Canva-Specific)

| Issue | Symptom | Workaround |
|-------|---------|------------|
| Export URL redacted | URL contains `AKIAQY...UJ26` instead of full AWS credential | Use edit URL instead: `https://www.canva.com/design/{ID}/edit` |
| `hermes mcp test` timeout | "Connection failed: MCP call timed out" | Ignore test — verify via `hermes mcp list` + a real chat query |
| OAuth re-approval needed | Tools stop working mid-session | Restart Hermes to re-trigger OAuth flow |

### Design Export URL Quirk

Export URLs from Canva contain AWS pre-signed credentials. Hermes' built-in secret redactor (`security.redact_secrets: true`) detects the `AKIA` pattern and truncates the credential with `...`. The design IS exported correctly by Canva — but the returned URL can't be used in a browser.

**Solutions:**
- Ask for the **edit URL** instead: `https://www.canva.com/design/{design_id}/edit`
- The export URL still works inside the same Hermes session (before it's printed to output)
- To get the actual file, download via `curl` or browser inside the same Hermes process

## Verification Flow (Any SaaS MCP)

```bash
# Step 1: Check registration
hermes mcp list

# Step 2: Fresh session to load tools
hermes chat -q "List all mcp_* tools you can use" --yolo

# Step 3: Simple operation
hermes chat -q "Perform a basic operation using the <saas> MCP server" --yolo
```

## Debugging

If `hermes mcp list` shows the server as enabled but tools don't appear:

1. **Check Node.js version:** `node --version` (must be ≥22)
2. **Check mcp SDK:** `python -c "import mcp; print('OK')"`
3. **Check startup logs:** `grep -i "mcp\|canva" ~/.hermes/logs/gateway.log | tail -20`
4. **Restart with verbose:** Run `hermes` in a visible terminal window to see any MCP-related error messages on stderr
5. **Try raw connection:** `npx -y mcp-remote@latest https://mcp.canva.com/mcp` — if this prints "Proxy established successfully", the SaaS endpoint is reachable
