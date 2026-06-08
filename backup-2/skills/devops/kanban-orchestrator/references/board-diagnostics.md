# Board Diagnostics — Why Is My Kanban Empty?

## Quick Reference

```
# Board exists? Which is active?
hermes kanban boards list
hermes kanban boards switch <slug>

# Any tasks? Which columns?
hermes kanban list
hermes kanban stats

# Dashboard web UI reachable?
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:9119/kanban
# → 200 = server läuft, SPA wird ausgeliefert
```

## Conceptual Model: Profiles ≠ Kanban Tasks

This is the single most common confusion when setting up Kanban.

| Concept | What it is | How to create/manage |
|---|---|---|
| **Profile** (Agent) | A named persona config (`hermes -p summer`). Has its own model, skills, tools. Configured in profiles/ dir or `hermes profile create`. | `hermes profile list` to see them |
| **Kanban Board** | A columnar task queue. Exists once globally. | `hermes kanban boards list/switcheslug> |
| **Kanban Task** | A card on the board. Assigned to a profile. Lives in a column (triage→todo→ready→running→done). | `hermes kanban create` or orchestrator via `kanban_create()` tool |

**Agents do not appear on the board automatically.** The board is a WORK QUEUE, not an agent roster. For an agent to show up on the board, someone must create a task and assign it to that agent (`--assignee <profile-name>`).

## Common "Empty Board" Scenarios

### 1. Board exists, no tasks (most common)
```
Active board: roacle
(no matching tasks)
```
The board is configured and the right one is active — it just has zero cards. Populate it:
```
hermes kanban create "Build Cycle Breaker PDFs" --assignee summer
```

### 2. Wrong board is active
Board `roacle` exists but `default` is active. Switch:
```
hermes kanban boards switch roacle
```

### 3. Dashboard shows blank SPA (no kanban tab)
The Hermes Dashboard is a single-page React app. The `/kanban` route loads the same SPA. If you see the dark-themed dashboard with no visible board, the SPA may need client-side routing (check navigation tabs). The URL alone won't show a kanban column view — that's rendered client-side after JS loads.

Check the browser console for errors. The SPA expects:
- `__HERMES_AUTH_REQUIRED__=false` in the HTML (for local access)
- The session token embedded in the page for API calls

### 4. API returns 401 Unauthorized
The board's REST API (e.g. `/api/kanban/tasks`) requires the session token from the HTML page. The CLI (`hermes kanban list`) bypasses this — always use CLI for diagnostics.

### 5. Profile doesn't exist
A task assigned to a non-existent profile (`--assignee phantom`) sits in `ready` forever. The dispatcher silently fails — no error, no warning. The card just never spawns a worker.

Always verify profiles first:
```
hermes profile list
```

## Diagnostic Flow (step by step)

```
1. hermes kanban boards list
   → Check if board exists. If not: hermes kanban init

2. hermes kanban boards switch <slug>
   → Make sure the right board is active

3. hermes kanban list
   → If empty: board is configured, just needs tasks

4. hermes kanban stats
   → Shows distribution across columns

5. curl http://127.0.0.1:9119/kanban
   → Verify dashboard SPA serves (200 = OK)

6. hermes profile list
   → Verify assignee profiles exist
```

## Typical Onboarding Flow

```
# 1. Create a board
hermes kanban init
# Creates default board with columns: triage, todo, scheduled, ready, running, blocked, done

# 2. Switch to it (or create a named board)
hermes kanban boards switch roacle

# 3. Create tasks
hermes kanban create "Build Inner Child PDFs" \
  --body "Generate all 6 PDFs from markdown" \
  --assignee summer

# 4. Verify
hermes kanban list
→ Task appears in 'ready' column
```
