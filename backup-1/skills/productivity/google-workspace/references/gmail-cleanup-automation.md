# Gmail Cleanup Automation — Rules-Based Inbox Sorting

Automate daily Gmail inbox sorting using label rules (by sender + subject).
Everything unmatched goes to a "Sonstiges" catch-all. Inbox stays empty.
Nothing is deleted — only labelled and removed from INBOX.

## Architecture

- **Script**: `~/AppData/Local/hermes/scripts/gmail_cleanup.py`
- **Trigger**: Hermes cron job (daily, no_agent=False)
- **Delivery**: via `deliver="all"` — agent formats summary for WhatsApp
- **Google API**: uses `googleapiclient` directly (NOT the `google_api.py` wrapper for modify)

## CRITICAL: Label IDs vs Label Names

The `google_api.py` wrapper's `gmail modify --add-labels LABEL_NAME` passes **label names** as IDs.
This works for **system labels** (`INBOX`, `UNREAD`, `SENT`) because their names ARE their IDs.
It FAILS for **user-created labels** with: `HttpError 400: "Invalid label: <name>"` because
user labels have auto-generated IDs (`Label_1`, `Label_2`, etc.).

**Fix**: Make API calls directly via `googleapiclient` with a label name→ID map:

```python
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file(str(TOKEN_PATH))
service = build("gmail", "v1", credentials=creds)

# Build label map
labels = service.users().labels().list(userId="me").execute()
label_map = {l["name"]: l["id"] for l in labels.get("labels", [])}

# Modify using label IDs
body = {
    "addLabelIds": [label_map["Gelato"]],     # ID like "Label_2"
    "removeLabelIds": ["INBOX"],              # System label, name=ID
}
service.users().messages().modify(userId="me", id=msg_id, body=body).execute()
```

## Rule Design

Rules are tuples of `(sender_patterns, subject_patterns, label_name)`.
They run sequentially — first match wins:

```python
RULES = [
    (["@etsy.com"], ["etsy"], "Etsy"),
    (["@gelato.com"], ["gelato"], "Gelato"),
    (["@paypal.com", "@paypal.de"], ["paypal", "rechnung"], "Finanzen"),
    # ... more rules
]
```

### Matching Tips

- Sender patterns match on the full `from` field (includes display name)
- Cover multiple domains for the same service:
  - Pinterest → match `@pinterest.com`, `@account.pinterest.com`, `@marketing.pinterest.com`
  - Google → match `@accounts.google.com` AND `@google.com`
  - CJdropshipping → match `@cjdropshipping.com` AND `@cjdropship.com`
  - Section → match `@section.io` AND `@section.store`
- Keep subject patterns lowercase — comparison is `pat.lower() in subject.lower()`

## Catch-All Pattern

Every unmatched mail goes to "Sonstiges" to keep inbox empty:

```python
if matched_label:
    target_id = label_map[matched_label]
else:
    target_id = label_map["Sonstiges"]  # Everything out of inbox
```

Create a "Sonstiges" label once (script handles creation automatically).

## Cron Job Setup (WhatsApp Delivery)

Agent-mode cron (not raw script) for formatted delivery:

```bash
hermes cron create \
  --schedule "0 6 * * *" \
  --prompt "Run the Gmail cleanup script and summarize results" \
  --script gmail_cleanup.py \
  --deliver all
```

- **no_agent=False** (default): the agent reads the script output, formats a summary
- **no_agent=True**: delivers raw stdout — breaks on WhatsApp, use sparingly
- **deliver="all"**: fan-out to every connected home channel (WhatsApp, Telegram, etc.)
