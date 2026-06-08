# Case: Gmail Cleanup — WhatsApp Delivery Missing Due to Gateway Crash

**Date:** 2026-06-08
**Cron Job:** Gmail Cleanup (`4646dbd0d51f`)
**Script:** `gmail_cleanup.py` (no_agent: true)
**Schedule:** Daily at 06:00
**Delivery:** `"all"` (should reach WhatsApp + current chat)

## Symptoms

- User (Scott) asked: "Hast du heute morgen meine Email sortiert?"
- Cron job status: `last_status=ok`, `last_run_at=2026-06-08T06:01:02`
- User confirmed WhatsApp is set up and he can chat with the agent there
- But he received **no notification** from the 06:00 run

## Investigation

1. **Manually ran the script** to confirm it still works:
   ```bash
   cd /c/Users/kevin && python "$HERMES_HOME/scripts/gmail_cleanup.py"
   ```
   Result: script ran fine, sorted 1 new mail.

2. **Checked gateway status:**
   ```bash
   hermes gateway status
   ```
   Showed `✓ Scheduled Task registered: Hermes_Gateway / Status: Wird ausgeführt`
   — but the **PID line was missing**, meaning the process was dead even though the Scheduled Task thought it was running.

3. **Checked gateway logs:**
   ```bash
   grep -i "whatsapp\|cron\|deliver\|4646dbd" "$HERMES_HOME/logs/gateway.log" | tail -40
   ```
   Last log entry was at **04:01** — the gateway had crashed between 04:01 and 06:00. No log entries exist for the 06:00 timeframe.

4. **Root cause:** The gateway process died overnight. The cron scheduler (independent process) still fired at 06:00 and ran the script successfully (status "ok"), but with no gateway running, `deliver: "all"` had no active channels to send to.

## Resolution (Phase 1: Restore)

```bash
hermes gateway restart
```

Waited 8 seconds, then verified:

```bash
grep -i "whatsapp connected" "$HERMES_HOME/logs/gateway.log" | tail -3
```

Output:
```
2026-06-08 15:02:57,324 INFO gateway.run: ✓ whatsapp connected
```

## Resolution (Phase 2: Prevent Recurrence)

Two root causes were fixed, not just the symptom:

### Problem A: Gateway crashes silently

**Fix:** Added a **Gateway Watchdog** to the cron job itself. The job now checks `hermes gateway status` and automatically restarts if the gateway is down, BEFORE trying to deliver.

Created `gmail_cleanup_with_gateway.py` — a wrapper script that:
1. Runs the Gmail cleanup
2. Calls `hermes gateway status`
3. Restarts with `hermes gateway restart` if needed
4. Prints combined output for delivery

### Problem B: no_agent scripts produce empty stdout on Windows

**Fix:** Switched from `no_agent: true` (script-only) to **agent-driven mode** (`no_agent: false`). The cron job prompt now instructs the agent to run the script via `terminal()` (inheriting the user's shell environment) instead of relying on the scheduler's subprocess context.

Also added explicit `"workdir": "C:\\Users\\kevin"` to the cron job config.

### Final cron job config

```json
{
  "job_id": "4646dbd0d51f",
  "name": "Gmail Cleanup + Gateway Watchdog",
  "schedule": "0 6 * * *",
  "deliver": "all",
  "no_agent": false,
  "workdir": "C:\\Users\\kevin",
  "script": "gmail_cleanup_with_gateway.py",
  "prompt": "Führe das Gmail Cleanup Skript aus, prüfe den Gateway, restart bei Bedarf, fasse auf Deutsch zusammen."
}
```

## Verification

A test run after the fix confirmed delivery:

```
2026-06-08 15:06:18,870 INFO cron.scheduler: 
  Job '4646dbd0d51f': delivered to whatsapp:39776296136811@lid via live adapter
```

## Key Takeaways

**"ok" status on a cron job does NOT mean the user received the output.** The cron scheduler and gateway are completely independent. A crashed gateway = silent delivery failure for all platform channels.
