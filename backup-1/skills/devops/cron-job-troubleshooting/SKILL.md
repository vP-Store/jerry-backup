---
name: cron-job-troubleshooting
description: Debugging patterns for Hermes cron jobs — delivery failures, gateway dependency, scheduler state, and script output diagnosis.
author: Jerry Smith
version: 1.0.0
created_by: agent
---

# Cron Job Troubleshooting

Debugging patterns for when a Hermes cron job doesn't behave as expected — no delivery, wrong output, or silent failure.

## Trigger Conditions

Use this skill when:
- A cron job's status says "ok" but the user didn't get the notification
- A cron job seems to have run but produced no visible output
- The user asks "did X run?" and expects delivery on a specific platform
- A `deliver: "all"` job only reached some channels

## Investigation Flow

### 1. Check Cron Job Status

```bash
hermes cron list
```

Look for `last_run_at`, `last_status`, and `last_delivery_error`. A status of "ok" means the script ran and exited cleanly — but that doesn't guarantee delivery.

### 2. Is the Gateway Running?

Delivery to messaging platforms (WhatsApp, Telegram, Discord, etc.) requires the **gateway** to be active. The cron scheduler runs independently — it can execute scripts even when the gateway is down.

```bash
hermes gateway status
```

Expected output: `✓ Gateway process running (PID: XXXX)` plus connected platforms.

If you see only `✓ Scheduled Task registered` without a running PID, the gateway is down and deliveries will fail silently.

### 3. Check Gateway Logs

Look for the delivery window around the cron job's `last_run_at`:

```bash
grep -i "cron\|deliver\|<platform>\|<job_id_prefix>" "$HERMES_HOME/logs/gateway.log" | tail -30
```

Signs of gateway crash:
- Last log entry is hours before the cron run time
- No entries around the expected delivery time
- A `disconnected` entry with no reconnection afterward

### 4. Restart the Gateway

```bash
hermes gateway restart
```

Wait 5–10 seconds, then verify the platform reconnected:

```bash
sleep 8 && grep -i "<platform> connected" "$HERMES_HOME/logs/gateway.log" | tail -3
```

### 5. For `no_agent: true` Script Jobs

These deliver stdout verbatim. Check what the script actually outputs by running it manually:

```bash
cd /c/Users/<user> && python "$HERMES_HOME/scripts/<script_name>.py"
```

`no_agent: true` jobs with empty stdout send nothing — silent by design.

**Windows-specific: empty stdout from `no_agent: true` scripts**

On Windows, the cron scheduler (via Scheduled Task) launches `no_agent: true` scripts in a subprocess context that differs from the user's interactive shell. The script may produce **empty stdout** even though it prints output when run manually. Root cause: different env vars, PATH, and working directory.

**Solutions** (in order of reliability):
1. **Switch to agent-driven mode** (`no_agent: false`) — the agent calls `terminal()` to run the script, inheriting the user's full shell environment. This reliably produces output and enables multi-step workflows (e.g. run script → check gateway → summarize).
2. **Set explicit `workdir`** on the cron job — `"workdir": "C:\\Users\\<user>"` ensures the subprocess has a known starting directory.
3. **Use absolute paths** inside the script for all file and binary references.

**Delivery mode comparison:**

| Mode | When to use | Behavior | Platforms | Reliability |
|------|-------------|----------|-----------|-------------|
| `no_agent=True` + script | Rugged, no-LLM, raw stdout | Script stdout delivered verbatim | Telegram, Discord | ⚠️ Windows risk |
| `no_agent=False` + script | Data collection + agent summary | Script runs first, stdout feeds agent, agent formulates reply | All including WhatsApp | ✅ Reliable |
| `no_agent=False`, no script | Full agent-driven | Agent runs all commands via terminal() itself | Most reliable for WhatsApp | ✅✅ Best |
| `deliver: "all"` | Multi-platform | Fans out to every connected gateway channel | All configured platforms | 🔌 Depends on gateway

## Common Root Causes

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| Job status "ok", no delivery | Gateway down at run time | `hermes gateway restart` |
| Job never ran | Scheduler paused/crashed | `hermes cron list` → check `state` |
| Job ran but no visible effect | Script logic issue | Run script manually |
| Delivery only on some channels | Gateway reconnect race | Restart gateway, check all platform logs |
| Gateway shows "running" but platform not connected | Platform adapter crashed | Check `grep -i "error.*<platform>" gateway.log` |
| Recurring "no delivery" on same job | Gateway crashes between runs | Add Gateway Watchdog to the cron job itself |
| `no_agent: true` job shows "ok" but no output | Windows Scheduled Task stdout capture | Switch to agent-driven mode (`no_agent: false` + terminal()) |

## Session DB Maintenance

A bloated session database (`state.db`) degrades every Hermes operation — session search slows, cron delivery can time out, and general responsiveness suffers. After weeks of heavy use, the DB can exceed 200MB.

**Key facts from production cleanup:**
- 237 MB → 26.2 MB after deleting old user sessions and optimizing
- 6.188 orphaned messages removed
- DB health directly affects cron job reliability

👉 **Full guide:** `references/session-db-maintenance.md` — CLI prune, SQLite bulk delete, message cleanup, VACUUM optimize, and verification.

## Pitfalls

- **Status "ok" ≠ delivery.** The cron scheduler and gateway are independent processes. "ok" means the script ran — nothing about where the output went.
- **Gateway can crash silently.** The Scheduled Task may show "Running" while the actual process is dead. Always check `hermes gateway status` → look for the PID.
- **Bloated session DB hurts everything.** Run `hermes sessions optimize` periodically. If the DB is >50MB, check `references/session-db-maintenance.md` for cleanup steps.
- **Gateway logs rotate.** If the crash was days ago, the relevant log section may already be in `gateway.log.1`. Check both.
- **Cron jobs run with `skip_memory=True` by default.** They don't see your memory — don't expect them to act on remembered context unless you pass explicit context.
- **`deliver: "all"` resolves at fire time.** If WhatsApp was connected at creation time but not at fire time, the job won't retroactively know about it. Only currently-connected platforms receive delivery.

## Proactive Prevention: Gateway Watchdog

The most reliable fix for "cron ran but WhatsApp didn't get it" is to **embed a gateway health check directly into the cron job**. Instead of relying on the gateway being up at fire time, make the job check and restart it.

### Agent-driven approach (recommended)

Set `no_agent: false` on the cron job and write a prompt that instructs the agent to run the task via `terminal()`, then check `hermes gateway status` and restart if needed. This is **reliable on all platforms** because `terminal()` inherits the user's full shell environment with proper PATH and env vars.

```json
{
  "no_agent": false,
  "deliver": "all",
  "workdir": "C:\\Users\\kevin"
}
```

### Wrapper script fallback

Create a script that runs your main task, then checks the gateway and restarts if down. Set it as the cron job's `script` with `no_agent: true`. Note the Windows stdout risk (see step 5 above for the comparison).

### Cross-reference

For a complete implementation (Gmail Cleanup + Gateway Watchdog with both patterns), see the `gmail-inbox-automation` skill (Gateway Watchdog Pattern section + `scripts/gmail_cleanup_with_gateway.py`).
