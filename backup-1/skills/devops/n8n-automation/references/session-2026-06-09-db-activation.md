# Session 2026-06-09: Workflow Activation + Credential Linking via DB

## Context
5 workflows were imported as JSON but had `active=0`. Needed to activate them and connect Etsy credentials. The browser UI was unreliable for n8n's SPA (WebSocket drops, empty pages).

## What Worked

### 1. Activating Workflows (DB Level)

Minimal approach that got scheduled-trigger workflows running:

```python
import sqlite3
db = r'C:\Users\kevin\.n8n\database.sqlite'
conn = sqlite3.connect(db, timeout=10)
c = conn.cursor()

# Activate
c.execute('UPDATE workflow_entity SET active=1, triggerCount=1 WHERE id=?', (wid,))

# Delete duplicate
c.execute('DELETE FROM workflow_entity WHERE id=?', (dup_id,))
c.execute('DELETE FROM shared_workflow WHERE workflowId=?', (dup_id,))

conn.commit()
conn.close()
```

### 2. Full Publish (for Webhook Workflows)

Scheduled triggers ran with just `active=1`, but the Ollama webhook needed a published version:

```python
from datetime import datetime
now = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
vid = '4f0b8592-adbd-4233-aebb-47af3ae2a92e'  # versionId from workflow_entity

# Insert published version record
c.execute('''INSERT OR REPLACE INTO workflow_published_version
    (workflowId, publishedVersionId, createdAt, updatedAt)
    VALUES (?, ?, ?, ?)''', (str(wid), vid, now, now))

# Link active version
c.execute('''UPDATE workflow_entity
    SET activeVersionId=?, triggerCount=1, updatedAt=?
    WHERE id=?''', (vid, now, wid))

# Toggle off/on to refresh cache
c.execute('UPDATE workflow_entity SET active=0, active=1 WHERE id=?', (wid,))
```

### 3. Credential Linking

Etsy API key stored as Header Auth credential (`httpHeaderAuth` type).

Credential ID: `svTclpeoPsVwqLEm` (short alphanumeric, not UUID)
Type: `httpHeaderAuth`

To connect to a node:
```python
import sqlite3, json
db = r'C:\Users\kevin\.n8n\database.sqlite'
conn = sqlite3.connect(db, timeout=10)
c = conn.cursor()

c.execute('SELECT nodes FROM workflow_entity WHERE id=40')
nodes = json.loads(c.fetchone()[0])

for n in nodes:
    if n['id'] == 'd2':  # Etsy API HTTP Request node
        n['credentials'] = {
            'httpHeaderAuth': {
                'id': 'svTclpeoPsVwqLEm',
                'name': 'Header Auth account'
            }
        }
        n['parameters']['authentication'] = 'genericCredential'

c.execute('UPDATE workflow_entity SET nodes=? WHERE id=40', (json.dumps(nodes),))
conn.commit()
conn.close()
```

### 4. Webhook Registration (DB)

```python
c.execute('''INSERT INTO webhook_entity
    (workflowId, webhookPath, method, node, webhookId, pathLength)
    VALUES (?, ?, ?, ?, ?, ?)''',
    ('30', 'ollama-query', 'POST', 'Webhook', 'ollama-query', 1))
```

### 5. Restarting n8n

```bash
# Kill by port (preferred — PIDs change between starts)
powershell -Command "Get-NetTCPConnection -LocalPort 5678 -State Listen | ForEach-Object { Stop-Process -Id \$_.OwningProcess -Force -ErrorAction SilentlyContinue }"

# Start fresh (background)
n8n start --port=5678 &
```

After restart, verify:
```bash
curl -s -o /dev/null -w "HTTP %{http_code}" http://localhost:5678/
python -c "
import sqlite3
db = r'C:\Users\kevin\.n8n\database.sqlite'
conn = sqlite3.connect(db, timeout=10)
c = conn.cursor()
c.execute('SELECT id, name, active, activeVersionId FROM workflow_entity ORDER BY id')
for r in c.fetchall():
    status = '🟢' if r[2]==1 and r[3] else '🟡'
    print(f'{status} ID={r[0]} | {r[1]}')
c.execute('SELECT workflowId, webhookPath FROM webhook_entity')
for r in c.fetchall():
    print(f'  🌐 Webhook: Workflow {r[0]} | /{r[1]}')
conn.close()
"
```

## Key Tables

| Table | Key Columns | Purpose |
|-------|-------------|---------|
| `workflow_entity` | id, name, active, nodes, connections, settings, versionId, activeVersionId, triggerCount | Main workflow storage |
| `workflow_published_version` | workflowId, publishedVersionId, createdAt, updatedAt | Published version for webhook activation |
| `webhook_entity` | workflowId, webhookPath, method, node, webhookId, pathLength | Webhook endpoint registration |
| `credentials_entity` | id, name, type, data | Stored credentials |
| `user` | id, email, firstName | User accounts |
| `project` | id, name | Project/workspace grouping |
| `shared_workflow` | workflowId, projectId, role | Permission linking — REQUIRED for UI access |

## Browser Limitations

n8n's React SPA uses WebSocket connections that frequently drop in the Hermes headless browser:
- `[WebSocketClient] Connection lost, code=1006`
- DOM renders as "(empty page)" despite HTTP 200
- Session cookies persist but are lost on `browser_navigate`

**Default approach:** Build JSON → CLI import → DB activation. Reserve browser UI for credential creation (which can't be done via CLI).

## Ollama Workflow Debugging — Session Findings

### Breakthrough: `JavaScript` vs `javascript` (Case Sensitivity)

The Code node's `language` field **is case-sensitive**. The error only appears in n8n's startup log:
```
Unsupported language: javascript
Error: Unsupported language: javascript
```
The WebUI just shows "Error in workflow" with no detail. The fix is trivial once you know it:
```diff
- "language": "javascript"
+ "language": "JavaScript"
```
This was the root cause of all Ollama workflow test failures.

### `shared_workflow` Required for UI Access

After manual DB operations (DELETE + re-import), the user sees:
```
User attempted to access a workflow without permissions
404 Could not load the workflow - you can only access workflows owned by you
```
Fix: ensure `shared_workflow` has an entry:
```sql
INSERT INTO shared_workflow (workflowId, projectId, role)
VALUES ('60', (SELECT id FROM project LIMIT 1), 'workflow:owner');
```

### "has activeVersionId but no activeVersion nodes"

When manually setting `activeVersionId` via SQL without proper version data, n8n's startup log shows:
```
Workflow 60 has activeVersionId but no activeVersion nodes. Skipping published index.
```
The workflow appears inactive and webhooks don't respond. **Never manually edit both `nodes` and `activeVersionId`** — the versioning system stores additional node snapshot metadata that SQL updates don't create. Solution: DELETE the workflow from all tables, then re-import via CLI:
```bash
n8n import:workflow --input="workflow.json" --userId="USER_UUID"
```

### Code Node with `$http.post()` — Inconclusive

`$http.post()` in Code nodes consistently produced "Error in workflow" during testing. The native `require('http')` fallback also failed (likely due to the `javascript` vs `JavaScript` bug masking the real issue). This approach needs re-validation after case fix.

### Webhook test vs production URLs
- Test: `/webhook-test/<path>` — single-use, only works after clicking "Execute workflow" in UI
- Production: `/webhook/<path>` — needs published version + webhook_entity registration
- The "Waiting for webhook call" message means test mode is active — call the test URL once

### Workflow deletion needs cascade
Deleting a workflow from `workflow_entity` alone leaves orphans. Always clean:
```sql
DELETE FROM shared_workflow WHERE workflowId='N';
DELETE FROM webhook_entity WHERE workflowId='N';
DELETE FROM workflow_published_version WHERE workflowId='N';
DELETE FROM execution_entity WHERE workflowId='N';
DELETE FROM workflow_entity WHERE id='N';
```

### Restart n8n via PowerShell port lookup
Instead of guessing PIDs:
```powershell
Get-NetTCPConnection -LocalPort 5678 -State Listen | 
  ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
```
