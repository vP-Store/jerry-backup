---
name: n8n-automation
description: Build, import, and manage n8n workflows via CLI and browser on Windows. Covers JSON import format, node discovery, credential setup, and common gotchas.
author: Jerry Smith
version: 1.0.0
created_by: agent
---

# n8n Automation

Build, import, and manage n8n workflows on this Windows setup (n8n 2.25.6, SQLite backend).

## Trigger Conditions

Use this skill when:
- Setting up a new automation that runs on a schedule (health checks, backups, monitors)
- The user asks "can you create n8n workflows" or "set up automations"
- You need to interact with n8n programmatically (not just the WebUI)
- Porting an existing Hermes cron job to n8n for visual management

## Architecture

```
n8n 2.25.6  →  localhost:5678
├── DB: SQLite at C:\Users\kevin\.n8n\database.sqlite
├── CLI: n8n (npm global)
├── WebUI: Browser login required (session does NOT persist across reloads)
└── 894 available node types
```

## Quick Start

### Login (Browser)
1. Navigate to `http://localhost:5678`
2. Enter credentials and submit
3. ⚠️ **Session is lost on every page reload** — you must re-login each time the browser navigates to a new URL

### Get User ID (for CLI imports)
```bash
# Connect to the SQLite DB while n8n is running
python -c "
import sqlite3
db_path = r'C:\Users\kevin\.n8n\database.sqlite'
conn = sqlite3.connect(db_path, timeout=5)
c = conn.cursor()
c.execute('SELECT id, email, firstName FROM user')
print(c.fetchall())
conn.close()
"
```

The user ID looks like: `5f8a8cb7-36f2-49f5-bb75-725e6868234f`

### List Installed Nodes
```bash
n8n export:nodes --output=temp/nodes.json
```
This exports all 894+ node types with their categories, parameters, and credentials requirements.

### Available Node Categories (on this instance)
| Category | Count | Examples |
|----------|-------|----------|
| AI | 405 | Ollama, OpenAI, LangChain |
| Development | 125 | HTTP Request, Webhook, Code |
| Communication | 119 | Gmail, Telegram, Slack, Email |
| Core Nodes | 95 | Schedule Trigger, IF, Switch, Loop |
| Data & Storage | 72 | Read/Write File, Extract from File |
| Marketing | 61 | Shopify (native!), Etsy (via HTTP) |
| Productivity | 53 | Google Sheets, Notion |

### Key Native Nodes
- **Schedule Trigger** — Cron-style scheduling
- **HTTP Request** — Any REST API (Etsy, custom endpoints)
- **Code** — JavaScript node (`$http` for HTTP calls, `require('child_process')` for shell commands)
- **Webhook** — HTTP callbacks
- **Gmail** — Read, send, search messages
- **Shopify** — Native node for products/orders
- **Ollama** — `@n8n/n8n-nodes-langchain.lmChatOllama` for local LLM
- **Read/Write File** — Local file operations
- **Telegram** — Bot notifications

#### ⚠️ IMPORTANT: `executeCommand` does NOT exist in n8n 2.25.6

`n8n-nodes-base.executeCommand` is **not available** in this version, despite n8n docs listing it. Workflows containing it fail on activation with:
```
Unrecognized node type: n8n-nodes-base.executeCommand
Activation of workflow "..." did fail with error: ...
```

**Use Code node with `child_process` instead:**
```javascript
const { execSync } = require('child_process');
try {
  const out = execSync('your-shell-command-here', { encoding:'utf8', timeout:30000 });
  return [{ json: { success: true, output: out.trim() } }];
} catch(e) {
  return [{ json: { success: false, error: e.message } }];
}
```
- On Windows, use `copy` not `cp`, `dir` not `ls` inside the command string
- Escape backslashes: `'C:\\Users\\kevin\\.n8n\\database.sqlite'`

## Building Workflows Programmatically

The fastest approach is **build JSON → import via CLI**, not clicking in the UI.

### JSON Format (Critical!)

```json
{
    "id": "10",                     // REQUIRED — must be a string ID
    "name": "🩺 My Workflow",
    "nodes": [
        {
            "id": "a1",             // REQUIRED per node — string
            "name": "Schedule",
            "type": "n8n-nodes-base.scheduleTrigger",
            "typeVersion": 1.1,
            "position": [250, 300],
            "parameters": {
                "rule": {
                    "interval": [{"field": "hours", "hoursInterval": 2}]
                }
            }
        },
        {
            "id": "a2",
            "name": "HTTP Request",
            "type": "n8n-nodes-base.httpRequest",
            "typeVersion": 4.2,
            "position": [450, 200],
            "parameters": {
                "url": "http://localhost:8501/",
                "method": "GET",
                "authentication": "none"
            }
        }
    ],
    "connections": {
        "Schedule": {
            "main": [[
                {"node": "HTTP Request", "type": "main", "index": 0}
            ]]
        }
    },
    "settings": {
        "timezone": "Europe/Berlin",
        "saveManualExecutions": true,
        "executionOrder": "v1"
    },
    "tags": []
}
```

### Mandatory Fields

| Field | Required | Notes |
|-------|----------|-------|
| `id` | ✅ Root + each node | String — n8n's SQLite has NOT NULL constraint on `workflow_entity.id` |
| `name` | ✅ | Use emoji prefixes for visual recognition |
| `type` | ✅ Each node | Use full type path (e.g. `@n8n/n8n-nodes-langchain.lmChatOllama`) |
| `position` | ✅ Each node | [x, y] coordinates for the visual editor |
| `connections` | ✅ | Links nodes by their `name` field |

### Schedule Triggers

| Pattern | Parameters |
|---------|------------|
| Every 2 hours | `{"interval": [{"field": "hours", "hoursInterval": 2}]}` |
| Every 30 min | `{"interval": [{"field": "minutes", "minutesInterval": 30}]}` |
| Daily at 04:00 | `{"interval": [{"field": "time", "hoursInterval": 24}]}` |

Note: n8n's "daily" trigger fires every 24h from when the workflow was activated, not at a specific wall-clock time. For precise wall-clock scheduling, use the cron trigger with a cron expression.

### Import via CLI
```bash
n8n import:workflow --input="workflow.json" --userId="USER_UUID"
```

## Ollama Integration: Code Node > HTTP Request > LangChain

For Ollama (qwen2.5:7b on localhost:11434), **use a Code node with `$http.post()`** for the simplest, most reliable integration. The LangChain nodes (`@n8n/n8n-nodes-langchain.lmChatOllama`) require a chain/agent wrapper and often fail with "Error in workflow".

### BEST Approach: Code Node with `$http.post()`

Single node handles the entire API call:

```
Webhook → Code Node (calls Ollama API + returns formatted response)
```

**Webhook node:**
- HTTP Method: `POST`
- Path: `ollama-chat`
- Response Mode: `lastNode`

**Code Node (JavaScript):**
```javascript
// ⚠️ LANGUAGE FIELD IS CASE-SENSITIVE!
// In the node parameters, set: "language": "JavaScript" (capital S)
// "javascript" (lowercase) fails with "Unsupported language: javascript"
// and produces a generic "Error in workflow" in the UI.
const message = $input.first().json.body.message || 'Hallo';

const response = await $http.post('http://localhost:11434/api/chat', {
  model: 'qwen2.5:7b',
  stream: false,
  messages: [{ role: 'user', content: message }]
});

return [{ json: { antwort: response.data.message.content } }];
```

**Important JS gotcha:** In Code nodes, access the webhook body via `$input.first().json.body.message`, NOT `$json.body.message` (that only works in n8n expression fields like `={{ }}`). The `$http` module is built into n8n Code nodes — no imports needed.

### ⚠️ Fallback 1: `fetch()` API (modern, no imports)

`fetch()` is available in Node 18+ (which n8n 2.25.6 ships with), and it avoids the `$http.post()` reliability issues:

```javascript
const message = $input.first().json.body.message || 'Hallo';

const response = await fetch('http://localhost:11434/api/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    model: 'qwen2.5:7b',
    stream: false,
    messages: [{ role: 'user', content: message }]
  })
});

const data = await response.json();
return [{ json: { antwort: data.message ? data.message.content : JSON.stringify(data) } }];
```

`fetch()` uses the standard `Request`/`Response` API — no imports or n8n-specific objects needed. It automatically sets the correct Content-Type when `JSON.stringify` is passed as body.

### ⚠️ Fallback 2: Native `http` module (last resort)

If both `$http.post()` and `fetch()` produce "Error in workflow" without a clear error message, fall back to Node.js built-in `http` module:

```javascript
const http = require('http');
const message = $input.first().json.body.message || 'Hallo';

const postData = JSON.stringify({
  model: 'qwen2.5:7b',
  stream: false,
  messages: [{ role: 'user', content: message }]
});

const options = {
  hostname: 'localhost', port: 11434, path: '/api/chat',
  method: 'POST',
  headers: { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(postData) }
};

const response = await new Promise((resolve, reject) => {
  const req = http.request(options, (res) => {
    let data = '';
    res.on('data', (chunk) => data += chunk);
    res.on('end', () => {
      try { resolve(JSON.parse(data)); }
      catch(e) { reject(new Error('Parse error: ' + data.slice(0,200))); }
    });
  });
  req.on('error', (e) => reject(e));
  req.write(postData);
  req.end();
});

return [{ json: { antwort: response.message ? response.message.content : JSON.stringify(response) } }];
```

**Known issue (June 2026):** Both approaches intermittently fail with "Error in workflow" — the root cause is unclear (possibly a Code node regression in n8n 2.25.6). Workaround: open the workflow in the WebUI, click "Execute workflow", then call `/webhook-test/<path>`. The production URL `/webhook/<path>` requires a properly published version (see "Activating Workflows" below).

### Alternative: HTTP POST to Ollama API (two-node, no-code)

If you want a visual-only approach without JavaScript:

```
Webhook → HTTP Request (Ollama /api/chat) → Set (format response)
```

**HTTP Request node parameters:**
- URL: `http://localhost:11434/api/chat`
- Method: `POST`
- Authentication: `none`
- Body parameters:
  - `model`: `qwen2.5:7b`
  - `stream`: `false`
  - `messages`: `={{[{"role":"user","content":$json.body.message}]}}`

**⚠️ Body format pitfall:** `bodyParameters` with `{name, value}` pairs sends `application/x-www-form-urlencoded`, NOT JSON. For JSON body, use the Code Node approach above, or use the `bodyContentType: json` option with a raw JSON body in the HTTP Request node's Settings tab.

**Set node** (to extract the response content):
- Value name: `antwort`
- Value: `={{$json["message"]["content"]}}`

### LangChain Fallback (not recommended)

If you must use LangChain nodes, the node chain must be:
```
Webhook → LangChain LLM Chain → Ollama LM Chat
```
The `lmChatOllama` node alone does NOT produce output — it's just the model backend, not a runnable chain. Without a Chain node wrapping it, execution fails silently.

See `references/ollama-api-chat.md` for the full API reference (endpoint, request/response format, JSON paths).

## Credentials Strategy

| Service | Approach | Status |
|---------|----------|--------|
| **Local HTTP** (localhost:*) | `"authentication": "none"` | ✅ Works OOTB |
| **Code Node** (child_process) | No auth needed | ✅ Works OOTB |
| **Gmail** | Needs OAuth2 via n8n UI | ⚠️ Configure in UI |
| **Shopify** | Needs API key via n8n UI | ⚠️ Configure in UI |
| **Etsy** | Via HTTP Request + API key in UI | ⚠️ Configure in UI |
| **Ollama** | Local HTTP, no auth | ✅ Works OOTB |

Credentials configured in the n8n WebUI are stored in the SQLite DB.

## Activating Workflows

Importing a workflow JSON sets `active=0` (inactive). To activate:

### Level 1: DB toggle (works for Scheduled Triggers)
```bash
python -c "
import sqlite3
db = r'C:\Users\kevin\.n8n\database.sqlite'
conn = sqlite3.connect(db, timeout=10)
c = conn.cursor()
c.execute('UPDATE workflow_entity SET active=1, triggerCount=1 WHERE id=?', (workflow_id,))
conn.commit()
conn.close()
"
```
Then restart n8n for changes to take effect.

### Level 2: Published version (REQUIRED for Webhooks)
Webhook-based workflows will **not** respond to requests until they have a published version. The `active=1` flag alone is not enough.

```bash
python -c "
import sqlite3
from datetime import datetime

db = r'C:\Users\kevin\.n8n\database.sqlite'
conn = sqlite3.connect(db, timeout=10)
c = conn.cursor()
now = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
vid = 'YOUR_VERSION_ID'  # versionId from workflow_entity

# Insert published version
c.execute('''INSERT OR REPLACE INTO workflow_published_version 
    (workflowId, publishedVersionId, createdAt, updatedAt) VALUES (?,?,?,?)''',
    (str(wid), vid, now, now))

# Link it
c.execute('''UPDATE workflow_entity SET activeVersionId=?, triggerCount=1, 
    updatedAt=? WHERE id=?''', (vid, now, wid))

# Final activation
c.execute('UPDATE workflow_entity SET active=0, active=1 WHERE id=?', (wid,))
conn.commit()
conn.close()
"
```

### Restart n8n after DB changes
```bash
# Kill existing n8n
taskkill //F //PID <PID> 2>/dev/null

# Start fresh
n8n start --port=5678 &
```

## Credential Management

### Via Browser UI
1. Navigate to `http://localhost:5678` and login
2. Sidebar → "Credentials" → "Create credential"
3. Search for the credential type (e.g. "Header Auth" for API keys)
4. Fill in fields and click "Save"
5. Open the workflow → click each node → select the credential

### Via Database (when browser is unreliable)
After creating a credential in the UI, find its ID:
```bash
python -c "
import sqlite3
db = r'C:\Users\kevin\.n8n\database.sqlite'
conn = sqlite3.connect(db, timeout=10)
c = conn.cursor()
c.execute('SELECT id, name, type FROM credentials_entity')
print(c.fetchall())
conn.close()
"
```

Credential IDs in n8n 2.25.6 are **short alphanumeric strings** (e.g. `svTclpeoPsVwqLEm`), not UUIDs.

To connect a credential to an HTTP Request node in an already-imported workflow:
```python
# Update the nodes JSON in workflow_entity
import sqlite3, json
db = r'C:\Users\kevin\.n8n\database.sqlite'
conn = sqlite3.connect(db, timeout=10)
c = conn.cursor()

c.execute('SELECT nodes FROM workflow_entity WHERE id=?', (workflow_id,))
nodes = json.loads(c.fetchone()[0])

for n in nodes:
    if n['name'] == 'Target Node Name':
        n['credentials'] = {
            'httpHeaderAuth': {
                'id': 'svTclpeoPsVwqLEm',  # credential ID
                'name': 'Header Auth account'
            }
        }
        n['parameters']['authentication'] = 'genericCredential'

c.execute('UPDATE workflow_entity SET nodes=? WHERE id=?', (json.dumps(nodes), workflow_id))
conn.commit()
conn.close()
```

Then restart n8n.

### Webhook Registration via DB
Webhook endpoints won't respond until registered. If the browser UI is inaccessible:
```python
c.execute('''INSERT INTO webhook_entity 
    (workflowId, webhookPath, method, node, webhookId, pathLength)
    VALUES (?, ?, ?, ?, ?, ?)''',
    ('30', 'my-webhook-path', 'POST', 'Webhook', 'my-webhook-path', 1))
```
Also requires a published version (see "Activating Workflows: Level 2" above).

## Pitfalls

- **Code node language: `JavaScript` not `javascript`.** The `language` field in Code nodes is case-sensitive. `"language": "javascript"` fails with `Unsupported language: javascript`. Must be `"language": "JavaScript"` (capital S). This error only appears in the n8n startup log, NOT in the WebUI — the workflow just shows "Error in workflow" without a clear message.
- **`$http.post()` in Code nodes is unreliable in 2.25.6.** Despite being the recommended approach in n8n docs, tests consistently produced "Error in workflow" without a detailed error message in the execution data. Fallback: native `require('http')` module (see Ollama section). If both fail, the workflow may still not work — consider a simpler HTTP Request node with `bodyContentType: json` in the Settings tab instead.
- **`shared_workflow` entry is REQUIRED for the UI to show the workflow.** After CLI import or DB creation, check that `shared_workflow` has a row linking the new `workflowId` to the user's project. Without it, the user sees: `404 Could not load the workflow - you can only access workflows owned by you`. Fix:
  ```sql
  INSERT INTO shared_workflow (workflowId, projectId, role)
  VALUES (?, (SELECT id FROM project LIMIT 1), 'workflow:owner');
  ```
- **Manual DB edits produce "has activeVersionId but no activeVersion nodes".** When you update `workflow_entity.nodes` directly AND set a new `activeVersionId`, n8n fails to find the version data on restart. The versioning system is complex — n8n stores additional metadata linking versionId → node snapshots in `workflow_history`. **Never manually set nodes + activeVersionId together.** Instead: DELETE the workflow from all related tables, then re-import via `n8n import:workflow --input=...`. The CLI handles versioning correctly. See `references/workflow-history-version-matching.md` for the full debugging guide.
- **`id` field is MANDATORY.** Without it, import fails with `SQLITE_CONSTRAINT: NOT NULL constraint failed: workflow_entity.id`. Every node AND the root workflow object need a string `id`.
- **Browser session lost on navigation.** The Hermes headless browser doesn't persist n8n login cookies when navigating to a new URL. Always re-login after `browser_navigate`.
- **Browser tool CANNOT render n8n SPA.** This is a HARD limitation, not a one-off glitch. n8n's React SPA uses WebSocket connections that constantly drop in headless browsers (`[WebSocketClient] Connection lost, code=1006`). The DOM frequently renders as `"(empty page)"` despite HTTP 200. **Plan for DB-level operations as the primary path; reserve UI for credential creation only.**
- **`execute_code` sandbox has no D: drive access.** Use `terminal()` (via bash/git-bash) for any file operations on `D:\\jerrys-brain\\`. The execute_code sandbox runs in a temp dir without access to mounted drives.
- **Booleans in JSON must be lowercase.** n8n parses strict JSON — `True`/`False` (Python) causes parse errors. Use `true`/`false`.
- **Duplicate imports create duplicate workflows.** Check the n8n Overview page after import. Delete duplicates via the UI (3-dot menu on each workflow card).
- **Workflow won't activate if nodes have unresolved credentials.** The import succeeds, but the Publish/Activate button is disabled until you configure credentials in the UI for nodes like Gmail, Shopify.
- **Webhook workflows need two DB changes to work without the UI:** (1) published version (`workflow_published_version` + `activeVersionId`), AND (2) webhook registration (`webhook_entity` table). Setting `active=1` alone is NOT sufficient for webhook-based workflows.
- **Webhook test vs production URLs:** Test mode = `/webhook-test/<path>` (single-use, needs "Execute workflow" button click in UI — session lasts ~15 seconds). Production = `/webhook/<path>` (needs published version + webhook registration). When you see "Waiting for webhook call" in the UI, that's test mode — call the test URL once, then it expires. The production URL is permanent once published.
- **Workflow deletion requires cleaning related tables:** `shared_workflow`, `webhook_entity`, `workflow_published_version`, and `execution_entity`/`execution_data` all reference `workflowId`. A plain `DELETE FROM workflow_entity` leaves orphaned rows. Always cascade:
  ```sql
  DELETE FROM shared_workflow WHERE workflowId='N';
  DELETE FROM webhook_entity WHERE workflowId='N';
  DELETE FROM workflow_published_version WHERE workflowId='N';
  DELETE FROM execution_entity WHERE workflowId='N';
  DELETE FROM workflow_entity WHERE id='N';
  ```
- **Imported workflows need `shared_workflow` entry to appear in UI.** After CLI import, check if `shared_workflow` has a row for the new workflowId. If not, insert:
  ```sql
  INSERT INTO shared_workflow (workflowId, projectId, role)
  VALUES (?, (SELECT id FROM project WHERE name='Personal'), 'workflow:owner');
  ```
- **`executeCommand` node is NOT available** despite n8n docs listing it. n8n 2.25.6 on this system does not include `n8n-nodes-base.executeCommand`. Use Code nodes with `require('child_process')` instead. See "Key Native Nodes" section above.
- **`$json.body` works in expression fields but NOT in Code nodes.** In Code nodes, use `$input.first().json.body.message`. In expression fields (`={{ }}`), use `$json.body.message`.
- **Execute Command on Windows** uses `cmd.exe` — use Windows path separators and `copy` instead of `cp`, `dir` instead of `ls` inside the command parameter.
- **Restart n8n by port, not PID.** When PIDs change between starts, use PowerShell:
  ```powershell
  Get-NetTCPConnection -LocalPort 5678 -State Listen | 
    ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
  ```
  Then start fresh: `n8n start --port=5678` in background.
- **`bodyParameters` sends form-urlencoded, NOT JSON.** When using the HTTP Request node with `bodyParameters: {parameters: [...]}`, n8n sends `application/x-www-form-urlencoded`, not `application/json`. APIs expecting JSON (like Ollama `/api/chat`) will silently fail. Use a Code node with `$http.post()` instead.

## Workflow Ideas (Proven)

| Workflow | Trigger | Nodes | Purpose |
|----------|---------|-------|---------|
| 🩺 Service Health Check | Every 2h | Schedule → HTTP (Dashboard, Graphen, Ollama) | Monitor all services |
| 🔄 Daily Brain Backup | Daily 04:00 | Schedule → Code (git + DB via child_process) | Backup jerrys-brain |
| 🤖 Ollama Chat | Webhook | Webhook → Code Node (`$http.post`) | Local AI endpoint with formatted response |
| 📊 Dashboard Auto-Refresh | Every 30min | Schedule → HTTP Dashboard | Keep data fresh |
| 📦 Etsy Order Monitor | Every 30min | Schedule → HTTP Etsy API | New order alerts |
