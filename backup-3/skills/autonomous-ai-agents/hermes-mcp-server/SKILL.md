---
name: hermes-mcp-server
description: Run Hermes as an MCP server for external clients (Claude Desktop, Cursor, IDE plugins). Configure stdio or HTTP/SSE transport, troubleshoot connection errors, and understand MCP vs Gateway separation.
version: 1.1.0
author: Jerry Smith
platforms: [windows]
metadata:
  hermes:
    tags: [hermes, mcp, claude-desktop, integration, sse, stdio, gateway]
    related_skills: [hermes-agent]
---

# Hermes MCP Server — External Client Integration

Connect external MCP clients (Claude Desktop, Cursor, IDE plugins, custom tools) to Hermes Agent's tool ecosystem. Hermes runs as an **MCP server** — it exposes its tools via the Model Context Protocol so other agents can use them.

## Two Roles of MCP in Hermes

| Role | Direction | Config | CLI / Tools |
|------|-----------|--------|-------------|
| **MCP Client** | Hermes connects TO external MCP servers (SaaS, local tools) | `mcp_servers:` in config.yaml | `hermes mcp add/install`, native MCP client at startup |
| **MCP Server** | External clients connect TO Hermes | `claude_desktop_config.json` on **their** machine | `hermes mcp serve` |

This skill covers **both roles**. The bulk focuses on Hermes as an MCP server (second role), but see the **Hermes as MCP Client** section below and the `references/external-saas-mcp.md` for connecting to SaaS MCP servers like Canva, Notion, or GitHub via the native MCP client.

## Critical: MCP Server ≠ Gateway

| Feature | `hermes mcp serve` | `hermes gateway run` |
|---------|-------------------|---------------------|
| Protocol | MCP (Model Context Protocol) | Platform-specific (Telegram Bot API, WhatsApp Bridge, etc.) |
| Transport | stdio only (no built-in HTTP/SSE) | WebSocket + HTTP |
| Use case | Claude Desktop, Cursor, IDE plugins | WhatsApp, Telegram, Discord chat |
| Can run together? | Yes — gateway embeds MCP server | Yes — starts MCP server automatically |

WhatsApp, Telegram etc. are **Gateway** platforms, not MCP features. To use WhatsApp, run `hermes gateway run` (which also starts the embedded MCP server on stdio).

## Transport: Only stdio (No Built-in HTTP/SSE)

`hermes mcp serve` uses `await server.run_stdio_async()` — it speaks MCP over stdin/stdout only. There is **no built-in HTTP or SSE endpoint**.

If a client connects via HTTP (e.g. Claude Desktop configured with `"url": "http://..."`), the server receives an empty/HTTP-preamble string on stdin, fails to parse it as JSON-RPC, and returns a 500 Internal Server Error.

Log signature:
```
ERROR mcp.server.lowlevel.server: Received exception from stream: 1 validation error for JSONRPCMessage
  Invalid JSON: EOF while parsing a value at line 2 column 0
```

## Option A: stdio (Recommended for Local Use)

Configure the external client to launch Hermes as a subprocess over stdio.

### Claude Desktop (Windows)

Edit `%APPDATA%\Claude\claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "hermes": {
      "command": "hermes",
      "args": ["mcp", "serve"]
    }
  }
}
```

With full path (if `hermes` isn't on PATH):

```json
{
  "mcpServers": {
    "hermes": {
      "command": "C:\\Users\\YOUR_USER\\AppData\\Local\\hermes\\hermes-agent\\venv\\Scripts\\hermes.exe",
      "args": ["mcp", "serve"]
    }
  }
}
```

Claude Desktop spawns Hermes as a child process. No network port, no HTTP — pure stdio MCP.

### Cursor / VS Code / JetBrains

Similar pattern — configure the IDE's MCP server settings to use `hermes mcp serve` as a stdio command.

## Option B: HTTP/SSE via supergateway (For Remote Access)

If you need HTTP/SSE (remote Claude Desktop, network-isolated clients), wrap the stdio server:

```bash
npx supergateway --stdio "hermes mcp serve" --port 8931 --sse
```

Then in `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "hermes": {
      "url": "http://localhost:8931/sse"
    }
  }
}
```

`supergateway` translates between stdio (Hermes) and SSE (Claude Desktop). Install it with `npx` — no global install needed.

## Troubleshooting

### "Internal Server Error" / "Invalid JSON"

**Cause:** Client sent HTTP request to a stdio-only server.

**Fix:** 
- If using Claude Desktop → switch to stdio config (Option A)
- If you need HTTP/SSE → use supergateway (Option B)

### "Connection refused" with supergateway

**Cause:** supergateway not running, or wrong port.

**Fix:** Verify with `curl http://localhost:8931/sse` or `curl http://localhost:8931/message`.

### MCP tools not showing up in Claude Desktop

**Cause:** Hermes not on PATH, or wrong path in `command`.

**Fix:** Use full absolute path to `hermes.exe` (see Option A above). Check Claude Desktop logs at `%APPDATA%\Claude\logs\`.

### Gateway kills MCP server on restart

When you run `hermes gateway run`, the gateway starts its own embedded MCP server instance. If you also run `hermes mcp serve` manually, the two instances may conflict. Either:
- Let the gateway manage MCP (it's already running)
- Or run standalone: `hermes mcp serve` without the gateway

## Reference

See `references/claude-desktop-windows.md` for detailed Windows-specific `claude_desktop_config.json` setup with PATH troubleshooting.

See `references/external-saas-mcp.md` for connecting Hermes to external SaaS MCP servers (Canva, Notion, GitHub, etc.) with complete setup steps, OAuth handling, and known pitfalls.

---

## Hermes as MCP Client — Connecting to External SaaS Servers

Hermes can connect TO external MCP servers (the client direction) using the native MCP client built into the framework. This is useful for giving Hermes access to SaaS tools like Canva (design), GitHub (repos), Slack (messaging), or custom services.

### How It Works

External SaaS MCP servers typically expose an HTTP endpoint (e.g. `https://mcp.canva.com/mcp`). Since Hermes' native MCP client speaks stdio (not direct HTTP), these connections go through the **`mcp-remote` bridge**: a lightweight Node.js proxy that translates between Hermes' stdio and the SaaS server's HTTP/StreamableHTTP transport.

### Prerequisites

- Node.js v22+ (for `npx` to run `mcp-remote`)
- `pip install mcp` (Hermes' MCP SDK)
- A Canva, GitHub, or other SaaS account (free tier usually works)
- OAuth approval on first connection (browser flow)

### Configuration

Add an entry under `mcp_servers:` in `~/.hermes/config.yaml` using the **stdio transport** pattern (NOT `url:` — the `mcp-remote` bridge handles HTTP):

```yaml
mcp_servers:
  canva:
    command: "npx"
    args: ["-y", "mcp-remote@latest", "https://mcp.canva.com/mcp"]
    timeout: 180
    connect_timeout: 120
```

On next Hermes startup, the MCP client:
1. Spawns `npx -y mcp-remote@latest <url>` as a stdio subprocess
2. Connects to the remote MCP server via StreamableHTTP
3. Discovers all available tools and registers them as `mcp_{server}_{tool}` (e.g. `mcp_canva_create_design`)
4. Injects them into every conversation's toolset

### First-Time OAuth

Most SaaS MCP servers require OAuth approval. On first connection:
1. The `mcp-remote` bridge triggers a browser flow automatically
2. A browser tab opens asking you to grant access (click **Allow**)
3. The token is stored locally and reused on subsequent starts

### Known Pitfalls

1. **`hermes mcp test` may time out** — the test command uses its own shorter default timeout (~40s) regardless of the server's configured `timeout` in config.yaml. If the server is slow to respond (e.g. first-time OAuth), start a fresh `hermes` session instead and verify by listing available MCP tools.

2. **Secret redaction on export URLs** — Hermes' built-in secret redactor (`security.redact_secrets: true`) detects AWS access keys in exported file URLs (e.g. `X-Amz-Credential=AKIAQY...UJ26`) and truncates them with `...`. The export itself works, but the returned URL is unusable outside Hermes. Workaround: use the clean Canva edit URL (`https://www.canva.com/design/{ID}/edit`) to access the design.

3. **Node.js required for SaaS MCP bridge** — the `mcp-remote` package runs via `npx`, which requires Node.js v22+. If Hermes is installed in a Python-only environment, SaaS MCP servers can't connect this way. Alternative: use `pip`-based MCP clients or configure direct HTTP transport if the server supports it.

4. **Tools don't appear mid-session** — MCP tools are discovered at process startup. Adding/changing `mcp_servers` requires restarting Hermes. Use `hermes mcp list` to verify the server is enabled after restart.

### Verification

After restarting Hermes with a configured SaaS MCP server:

```bash
hermes mcp list          # Should show ✓ enabled with tool count
hermes chat -q "List available MCP tools" --yolo  # Verify tools appear
```

Then test a simple operation:

```bash
hermes chat -q "Create a test design in Canva named 'Verification' and give me the edit URL" --yolo
```
