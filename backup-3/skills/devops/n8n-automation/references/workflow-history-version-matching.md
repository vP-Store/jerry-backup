# Workflow History Version Matching

## The Problem

When a workflow node is updated via direct DB edits (not CLI re-import), n8n fails to activate it with:

```
Workflow N has activeVersionId but no activeVersion nodes. Skipping published index.
```

The workflow appears as a draft (inactive) despite `active=1` in `workflow_entity`.

## Root Cause

n8n stores versioned snapshots of nodes/connections in `workflow_history`. The `activeVersionId` in `workflow_entity` must point to a **real entry** in `workflow_history` that has actual node data.

When you do:
```python
c.execute('UPDATE workflow_entity SET nodes=?, activeVersionId=? WHERE id=?', 
          (new_nodes, random_uuid, wid))
```
- `nodes` in `workflow_entity` is updated (the draft)
- A random UUID is set as `activeVersionId`
- But NO matching entry exists in `workflow_history` with that UUID
- n8n starts, reads `activeVersionId`, looks it up in `workflow_history`, finds nothing → skips

## The Fix

### Option A: Delete and Re-import (RECOMMENDED)

Cleanest approach. Deletes from all related tables, imports clean JSON via CLI:

```sql
DELETE FROM shared_workflow WHERE workflowId='N';
DELETE FROM webhook_entity WHERE workflowId='N';
DELETE FROM workflow_published_version WHERE workflowId='N';
DELETE FROM execution_entity WHERE workflowId='N';
DELETE FROM workflow_entity WHERE id='N';
```

Then CLI import (which handles versioning correctly):
```bash
n8n import:workflow --input="clean_workflow.json" --userId="USER_UUID"
```

### Option B: Update workflow_history in-place (when delete is risky)

If you need to keep the workflow (execution history, name references, etc.), update `workflow_history` to match the existing `activeVersionId`:

```python
import sqlite3, json
from datetime import datetime

db = r'C:\Users\kevin\.n8n\database.sqlite'
conn = sqlite3.connect(db, timeout=10)
c = conn.cursor()
now = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]

# 1. Get the EXISTING history versionId (keep it!)
c.execute('SELECT versionId FROM workflow_history WHERE workflowId=? ORDER BY createdAt DESC LIMIT 1', (str(wid),))
existing_vid = c.fetchone()[0]

# 2. Update BOTH tables with the SAME versionId
c.execute('UPDATE workflow_entity SET nodes=? WHERE id=?', (json.dumps(new_nodes), wid))
c.execute('''UPDATE workflow_history SET nodes=?, connections=?, updatedAt=?, autosaved=1
             WHERE workflowId=? AND versionId=?''',
          (json.dumps(new_nodes), json.dumps(connections), now, str(wid), existing_vid))

# 3. Point everything to the existing versionId
c.execute('UPDATE workflow_entity SET versionId=?, activeVersionId=?, updatedAt=? WHERE id=?',
          (existing_vid, existing_vid, now, wid))
c.execute('DELETE FROM workflow_published_version WHERE workflowId=?', (str(wid),))
c.execute('INSERT INTO workflow_published_version VALUES (?,?,?,?)', (str(wid), existing_vid, now, now))
c.execute('UPDATE workflow_entity SET active=1, triggerCount=1 WHERE id=?', (wid,))
conn.commit()
conn.close()
```

## Verification

Always check after restart:
```python
c.execute('SELECT id, name, active, activeVersionId FROM workflow_entity ORDER BY id')
for r in c.fetchall():
    c.execute('SELECT versionId FROM workflow_history WHERE workflowId=? AND versionId=?',
              (str(r[0]), r[3]))
    match = '✅' if c.fetchone() else '❌'
    print(f'{match} ID={r[0]}: active={r[2]}, versionMatch={r[3][:20] if r[3] else "None"}...')
```

If any show ❌, the versionId in workflow_entity does not match workflow_history — the workflow won't activate.
