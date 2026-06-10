# n8n Workflow Templates

JSON templates for common n8n workflows used on this setup.

## Available Templates

| Template | Source | Best for |
|----------|--------|----------|
| `health-check.json` | Built 09.06.2026 | Service monitoring |
| `daily-backup.json` | Built 09.06.2026 | Git + DB backup |
| `ollama-query.json` | Built 09.06.2026 | Local AI endpoint |
| `dashboard-refresh.json` | Built 09.06.2026 | Periodic dashboard ping |
| `etsy-monitor.json` | Built 09.06.2026 | Etsy order polling |

## Usage

Copy a template to a new file, modify, then import:

```bash
cp "references/health-check.json" "my-custom-health-check.json"
# edit my-custom-health-check.json (change name, id, parameters)
n8n import:workflow --input="my-custom-health-check.json" --userId="USER_UUID"
```

**Important:** Always change the `id` field at root level (and all node `id`s) to avoid conflicts with existing workflows.

## Related References

| File | Covers |
|------|--------|
| `session-2026-06-09-db-activation.md` | DB-level workflow activation, credential linking, webhook registration — when browser UI is unreliable |
