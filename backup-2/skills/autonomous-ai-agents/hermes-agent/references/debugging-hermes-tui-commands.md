# Debugging Hermes TUI Slash Commands

## Overview

Hermes slash commands span three layers — Python command registry, tui_gateway JSON-RPC bridge, and the Ink/TypeScript frontend. When a command misbehaves (missing from autocomplete, works in CLI but not TUI, config persists but UI doesn't update), the bug is almost always one layer being out of sync with another.

## Architecture Overview

```
Python backend (hermes_cli/commands.py)     <- canonical COMMAND_REGISTRY
       │
       ▼
TUI gateway (tui_gateway/server.py)         <- slash.exec / command.dispatch
       │
       ▼
TUI frontend (ui-tui/src/app/slash/)        <- local handlers + fallthrough
```

## When to Use This Reference

- A slash command exists in one part of the codebase but doesn't work fully
- A command needs to be added to both backend and frontend
- Command autocomplete isn't working for specific commands
- Command behavior is inconsistent between CLI and TUI
- A command persists config but doesn't apply live in the TUI

## Layer 1: Python Backend (`hermes_cli/commands.py`)

### The COMMAND_REGISTRY dict

All commands are registered in a single `COMMAND_REGISTRY` dict at the bottom of `commands.py`. Each entry defines:

```python
"my-command": {
    "handler": handle_my_command,
    "description": "Does X, Y, Z",
    "aliases": ["mc"],
    "hidden": False,
}
```

### Registration Patterns

| Field | Required | Purpose |
|-------|----------|---------|
| `handler` | ✅ | Async function to call |
| `description` | ✅ | Shown in autocomplete / help |
| `aliases` | ❌ | Alternative names (list of strings) |
| `hidden` | ❌ | If `True`, excluded from `/help` and autocomplete |

### What Can Go Wrong

1. **Missing handler function** — the handler key references a function that doesn't exist or isn't imported
2. **Handler signature mismatch** — the handler expects different args than the dispatcher provides
3. **Missing entry entirely** — command works in CLI but isn't in COMMAND_REGISTRY
4. **`hidden: True` when it shouldn't be** — command works but doesn't show in autocomplete

## Layer 2: TUI Gateway (`tui_gateway/server.py`)

The gateway bridges CLI commands to the TUI frontend. It maps command names to dispatcher calls.

### How Slash Commands Route

1. TUI frontend sends `{type: "slash.exec", command: "my-command", args: [...]}`
2. Gateway receives it → calls `command_dispatcher.dispatch("my-command", args)`
3. Dispatcher looks up the command in `COMMAND_REGISTRY`
4. Gateway serializes the result back as JSON-RPC response

### What Can Go Wrong

1. **Gateway not running** — TUI frontend can't connect at all
2. **Serialization fails** — result contains a non-serializable type (datetime, custom object, etc.)
3. **Timeout** — command takes too long, gateway drops the response
4. **JSON-RPC shape mismatch** — frontend expects `{result: ...}` but gets `{error: ...}`

### Debugging Gateway Issues

```bash
# Check if gateway is running
ps aux | grep tui_gateway

# Restart gateway
hermes gateway restart

# Test command directly via gateway
echo '{"type": "slash.exec", "command": "my-command", "args": []}' | python -m hermes_cli.tui_gateway.server --stdin
```

## Layer 3: TUI Frontend (`ui-tui/src/app/slash/`)

The Ink/TypeScript frontend renders autocomplete and executes commands.

### Command Resolution Flow

```
User types "/" → CommandPrompt shows autocomplete
                →
                Local handlers (ui-tui/src/app/slash/handlers/)
                CommandPrompt dispatches to TUI gateway via JSON-RPC
                →
                TUI gateway routes to Python backend
                →
                Result returned → CommandPrompt renders result
```

### Local Handlers (TypeScript)

Some commands have **local TypeScript handlers** that run entirely in the TUI (e.g., `/config` rendering, `/help`). These handle UI-local commands that don't need Python.

Location: `ui-tui/src/app/slash/handlers/`

If a command needs UI-only behavior (like focusing an input, showing a modal), it needs a local handler. If it needs Python behavior (reading files, running tools), it falls through to the gateway.

### Autocomplete

Autocomplete is rendered from the **merged list** of:
1. Local handler names
2. Gateway-provided command list (fetched from COMMAND_REGISTRY on startup)

### What Can Go Wrong

1. **Frontend doesn't fetch command list** — check network/websocket connection to gateway
2. **Frontend caches stale list** — restart the TUI or add the command at runtime
3. **Missing frontend handler for local commands** — TypeScript error in the handler file
4. **Rendering bug** — the command works but output is malformed in the Ink component
5. **State management** — command output is sent to the wrong part of the TUI state tree

### Debugging Frontend

```bash
# Start TUI with verbose logging
hermes ui --debug 2>/tmp/hermes-tui-debug.log

# Check browser DevTools-like output
# Look for "slash.command" or "slash.exec" in logs
```

## Common Bug Patterns

### Symptom: Command doesn't show in autocomplete

| Likely Cause | Check |
|-------------|-------|
| `hidden: True` in registry | Look at COMMAND_REGISTRY entry |
| Gateway not running | `hermes gateway status` |
| Frontend connection lost | Restart TUI |
| Command not in COMMAND_REGISTRY | Add it |

### Symptom: Command shows but does nothing / times out

| Likely Cause | Check |
|-------------|-------|
| Gateway not running | `hermes gateway status` |
| Handler crashes silently | Check `hermes logs` |
| Serialization failure | Add JSON-safe return types |
| Handler missing from gateway dispatch map | Add routing entry |

### Symptom: Command works in CLI but not TUI

| Likely Cause | Check |
|-------------|-------|
| Command not in COMMAND_REGISTRY | CLI bypasses TUI; all TUI commands must be in registry |
| Gateway dispatch mismatch | Gateway's dispatch table must match COMMAND_REGISTRY keys |
| TUI sends wrong arg shape | Check frontend's `slash.exec` payload vs handler signature |

### Symptom: Config persists but TUI doesn't update

| Likely Cause | Check |
|-------------|-------|
| TUI state not refreshed after config write | Frontend needs to re-fetch config |
| Gateway response doesn't trigger re-render | Ink state subscription missed |
| Live-apply not wired up | Config writes may need explicit TUI re-render trigger |

## Adding a New Command (Full Stack Checklist)

- [ ] Add handler function with correct signature
- [ ] Register in COMMAND_REGISTRY with description
- [ ] If local-only (no Python): add TypeScript handler in `ui-tui/src/app/slash/handlers/`
- [ ] If Python-backed: ensure gateway can route it (most commands do automatically via registry)
- [ ] Test: `hermes cmd my-command --arg value` (CLI)
- [ ] Test: `/my-command arg value` (TUI)
- [ ] Verify autocomplete shows the command
- [ ] Verify description text is correct
- [ ] Set `hidden: False` (or `True` for internal/debug commands)
