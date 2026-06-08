# Claude Desktop + Hermes MCP on Windows

## Finding the correct `hermes.exe` path

Hermes installs its venv under `%LOCALAPPDATA%\hermes\hermes-agent\venv\`. The executable location depends on how it was installed:

| Install method | Path |
|----------------|------|
| pipx | `%USERPROFILE%\.local\bin\hermes.exe` (or `pipx list` to find) |
| git clone + venv | `%LOCALAPPDATA%\hermes\hermes-agent\venv\Scripts\hermes.exe` |
| Standalone installer | `%LOCALAPPDATA%\hermes\hermes-agent\venv\Scripts\hermes.exe` |

### Test if hermes is on PATH

Open cmd.exe or PowerShell:
```cmd
where hermes
```

If this returns a path, you can use `"command": "hermes"` without full path in the config.

### Test if the MCP server starts

```cmd
hermes mcp serve --help
```
Should show usage. If you get "command not found", use the full path.

## Full claude_desktop_config.json

Location: `%APPDATA%\Claude\claude_desktop_config.json`
(Usually `C:\Users\<username>\AppData\Roaming\Claude\claude_desktop_config.json`)

### stdio config (recommended)

```json
{
  "mcpServers": {
    "hermes": {
      "command": "C:\\Users\\kevin\\AppData\\Local\\hermes\\hermes-agent\\venv\\Scripts\\hermes.exe",
      "args": ["mcp", "serve"]
    }
  }
}
```

### With supergateway (HTTP/SSE)

```json
{
  "mcpServers": {
    "hermes": {
      "url": "http://localhost:8931/sse"
    }
  }
}
```

Requires `npx supergateway --stdio "C:\Users\kevin\AppData\Local\hermes\hermes-agent\venv\Scripts\hermes.exe mcp serve" --port 8931 --sse` running in background.

## What to expect

After adding the config and restarting Claude Desktop:
- The hammer icon 🔨 should show Hermes tools
- Claude will list available tools on connection
- Tools include: `conversations_list`, `conversations_read`, `messages_send`, `permissions_*`, etc.

## If tools don't appear

1. Check Claude's logs: `%APPDATA%\Claude\logs\`
2. Look for `[mcp-server-hermes]` lines
3. Common errors:
   - "ENOENT" → wrong path to hermes.exe
   - "ECONNREFUSED" → HTTP config but no server running
   - "Invalid JSON" → client sending HTTP to stdio server (see main SKILL.md)

## MCP tools exposed by Hermes

When connected, Claude Desktop can use these Hermes tools:
- **conversations_list** — list active chats across all gateway platforms (WhatsApp, Telegram, etc.)
- **conversations_read** — read message history for a specific chat
- **messages_send** — send messages through any connected gateway platform
- **permissions_list_open** — list pending approval requests
- **permissions_respond** — approve or deny pending requests
