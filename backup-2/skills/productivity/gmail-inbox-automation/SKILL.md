---
name: gmail-inbox-automation
description: "Build and run automated Gmail inbox management scripts — rule-based sorting, labeling, cron scheduling. Uses direct Gmail API (not google_api.py subprocess)."
version: 1.1.0
author: Jerry
license: MIT
platforms: [windows, linux, macos]
prerequisites:
  - google-workspace skill (for OAuth setup)
  - google_token.json in HERMES_HOME
metadata:
  hermes:
    tags: [gmail, inbox, automation, cleanup, labels, cron]
    related_skills: [google-workspace, cronjob]
---

# Gmail Inbox Automation

Build Python scripts that process, sort, and label Gmail messages automatically. Uses the Gmail API **directly** (not via `google_api.py` subprocess) because label management requires proper ID handling.

## Prerequisites

Google Workspace OAuth must be set up first (use `google-workspace` skill). You need:
- `google_token.json` in HERMES_HOME
- Python packages: `google-api-python-client`, `google-auth-oauthlib`, `google-auth-httplib2`

## Core Pattern

### 1. Authenticate and get service

```python
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from pathlib import Path

HERMES_HOME = Path(os.environ.get("HERMES_HOME", Path.home() / ".hermes"))
TOKEN_PATH = HERMES_HOME / "google_token.json"

creds = Credentials.from_authorized_user_file(str(TOKEN_PATH))
service = build("gmail", "v1", credentials=creds)
```

### 2. Label management

List labels → get name→ID mapping:
```python
existing = service.users().labels().list(userId="me").execute()
label_map = {l["name"]: l["id"] for l in existing.get("labels", [])}
```

Create a label:
```python
body = {
    "name": "My Label",
    "labelListVisibility": "labelShow",
    "messageListVisibility": "show",
}
created = service.users().labels().create(userId="me", body=body).execute()
label_map[created["name"]] = created["id"]
```

**CRITICAL**: User-created labels have auto-generated IDs (like "Label_9", not "My Label"). Always use the ID (from label_map) when calling modify, not the name.

### 3. Message modification (move to label, remove from inbox)

```python
body = {
    "addLabelIds": [target_label_id],   # MUST be label ID, not name
    "removeLabelIds": ["INBOX"],         # "INBOX" works as-is (system label)
}
service.users().messages().modify(
    userId="me", id=message_id, body=body
).execute()
```

### 4. Search inbox with pagination

Get ALL inbox messages (not just 100):
```python
all_msgs = []
page_token = None
while True:
    params = {"userId": "me", "q": "in:inbox", "maxResults": 500}
    if page_token:
        params["pageToken"] = page_token
    result = service.users().messages().list(**params).execute()
    all_msgs.extend(result.get("messages", []))
    page_token = result.get("nextPageToken")
    if not page_token:
        break
```

### 5. Get message metadata (headers)

```python
msg = service.users().messages().get(
    userId="me", id=msg_id,
    format="metadata",
    metadataHeaders=["From", "Subject"],
).execute()
headers = {h["name"]: h["value"] for h in msg.get("payload", {}).get("headers", [])}
```

## Rule-Based Classification

Define rules as tuples of (sender_patterns, subject_patterns, label_name):

```python
RULES = [
    (["@etsy.com"], ["etsy"], "Etsy"),
    (["@paypal.com", "@paypal.de"], ["paypal", "rechnung", "invoice"], "Finanzen"),
    (["@shopify.com"], ["shopify"], "Shopify"),
]

def match_rule(msg):
    sender = (msg.get("from") or "").lower()
    subject = (msg.get("subject") or "").lower()
    for sender_pats, subject_pats, label in RULES:
        for pat in sender_pats:
            if pat.lower() in sender:
                return label
        for pat in subject_pats:
            if pat.lower() in subject:
                return label
    return None
```

Use a catch-all label (e.g. "Sonstiges") for messages that match no rule, so the inbox stays empty.

## Gateway Watchdog Pattern

Cron jobs that deliver to **gateway platforms** (WhatsApp, Telegram, Discord) depend on the gateway being alive. If the gateway process crashes between runs, the delivery silently fails — the job runs, but the user never sees it.

**Recommended pattern:** After the cleanup script, check gateway status and restart if needed.

### Wrapper script approach

Create a Python wrapper (e.g. `gmail_cleanup_with_gateway.py`) that:

1. Runs the cleanup script via subprocess
2. Runs `hermes gateway status` via subprocess
3. If not running, runs `hermes gateway restart`
4. Prints everything as combined stdout

```python
# Pseudocode — key check:
import subprocess, time

# Step 1: Run cleanup
result = subprocess.run([sys.executable, "gmail_cleanup.py"], ...)
print(result.stdout)

# Step 2: Check gateway
status = subprocess.run(["hermes", "gateway", "status"], capture_output=True, text=True)
output = (status.stdout + status.stderr).lower()
if "running" not in output or "pid" not in output:
    subprocess.run(["hermes", "gateway", "restart"])
    time.sleep(5)
    # verify
```

### Agent-driven approach (reliable on all platforms)

When using the cronjob tool, set `no_agent: false` and let the agent execute the script via `terminal()` command. This bypasses the stdout capture issue and the agent can also read `hermes gateway status` output directly:

```json
{
  "prompt": "Run the cleanup script via terminal(), then check gateway status and restart if needed. Summarize results on Deutsch.",
  "schedule": "0 6 * * *",
  "deliver": "all",
  "no_agent": false
}
```

The terminal tool runs in the user's shell environment with proper PATH and env vars, so scripts that work when run interactively will also work from cron.

## Cron Job Setup

### Delivery mode comparison

| Mode | When to use | Behavior | Platforms |
|------|-------------|----------|-----------|
| `no_agent=True` + script | Rugged, no-LLM, raw stdout | Script stdout delivered verbatim. **Windows risk**: scripts may produce empty stdout under Scheduled Task context | Telegram, Discord |
| `no_agent=False` + script | Data collection + agent summary | Script runs first, its stdout feeds agent prompt, agent formulates reply | All platforms **including WhatsApp** |
| `no_agent=False`, no script | Full agent-driven | Agent runs all commands via terminal() itself | Most reliable for WhatsApp |
| `deliver: "all"` | Multi-platform | Fans out to every connected gateway channel | All configured platforms |

### Windows-specific: empty stdout from no_agent scripts

On Windows, the cron scheduler runs as a Scheduled Task. When `no_agent=True` with a script, the subprocess may produce **empty stdout** even though the same script prints output when run interactively. Root cause: the scheduler's process context differs from the user's interactive shell (different env vars, PATH, working directory).

**Solutions** (in order of reliability):
1. **Switch to agent-driven** (`no_agent: false`) — the agent calls `terminal()` to run the script, which inherits the user's shell environment
2. **Set explicit `workdir`** on the cron job — `"workdir": "C:\\Users\\<user>"` gives the subprocess a known starting directory
3. **Use absolute paths** inside the script for all file and binary references

### Create cron job via cronjob tool

```json
{
  "action": "create",
  "name": "Gmail Cleanup + Gateway Watchdog",
  "prompt": "Run the cleanup script, check gateway status, restart if needed, summarize.",
  "schedule": "0 6 * * *",
  "deliver": "all",
  "no_agent": false,
  "workdir": "C:\\Users\\kevin"
}
```

Scripts live in `~/AppData/Local/hermes/scripts/` (Windows) or `~/.hermes/scripts/` (Linux/Mac).

## Pitfalls

- **Label IDs vs Names**: Google API `modify` accepts label IDs, not names. System labels (INBOX, UNREAD, STARRED) have ID=Name. User labels have auto IDs like "Label_1". Always look up via label_map.
- **Subprocess chaining**: Calling `python google_api.py gmail modify ...` as a subprocess passes label names as IDs → fails. Use direct API instead.
- **Scopes**: `gmail.modify` scope is required for modify operations. `gmail.readonly` alone won't work.
- **Rate limits**: Gmail API has daily quotas. Paginate with maxResults=500 per request, not individual message fetches.
- **Google token path**: In cron context, `HERMES_HOME` env var must be set so the script finds `google_token.json`.
- **No deletion**: To keep inbox empty without losing data, always remove "INBOX" from labelIds while adding a user label. Messages remain searchable and in "All Mail".
- **Windows cron stdout**: `no_agent: true` scripts launched by the Windows Scheduled Task scheduler may produce empty stdout. Always test the delivery path, not just the script itself. Prefer agent-driven (`no_agent: false`) for WhatsApp/multi-platform delivery.
- **Gateway dependency**: Cron deliveries to gateway platforms fail silently if the gateway process is down. Add a gateway health check or watchdog to any cron job that needs to reach WhatsApp/Signal/Telegram.
- **`deliver: "all"` requires active gateway**: The delivery fans out via the gateway's live platform adapters. If the gateway was restarted mid-day, the platforms reconnect — but any cron deliveries that fired during the outage window are lost, not retried.
