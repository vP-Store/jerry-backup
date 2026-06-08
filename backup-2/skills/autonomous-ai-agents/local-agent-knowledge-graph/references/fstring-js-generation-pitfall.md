# F-String Double-Brace Pitfall (JS Generation)

## Symptom
`brain.html` shows **"Nodes: 0 · Edges: 0"** — graph canvas is blank (dark blue), no error in browser console. The `var DATA = {...}` assignment works fine but `var groups = ...` and `var levelCounts = ...` fail silently.

## Root Cause
When a Python **f-string** generates JavaScript, `{{` and `}}` are escape sequences for literal `{` and `}`. If the *value being injected* is already a JSON string (which starts with `{`), the escape pattern becomes:

```python
# Template:
var groups = {{{groups_js}}};

# How Python parses it:
#   {{        → literal {
#   {groups_js} → inject value (starts with {)
#   }}        → literal }
#
# Output:
var groups = {{"Template": {"count": 22}}};
#          ^^                          ^^
#          WRONG! Double braces = JS syntax error
```

**Correct version:**
```python
# Template:
var groups = {groups_js};

# How Python parses it:
#   {groups_js} → inject value directly
#
# Output:
var groups = {"Template": {"count": 22}};
#          ^                           ^
#          CORRECT! Valid JS object literal
```

## Why It Passes Python Execution
The f-string itself produces valid output — Python doesn't detect the error because the injected value is correctly placed. The error only appears at JavaScript parse time in the browser.

## How to Verify

```bash
# Check for double braces in JS variable assignments
grep -n 'var groups = {' /d/jerrys-brain/web/brain.html | head -3
# CORRECT: var groups = {"Template":...
# WRONG:   var groups = {{"Template":...

grep -n 'var levelCounts = {' /d/jerrys-brain/web/brain.html | head -3
```

## Affected Patterns

All `{{{variable}}}` or `{{{variable}}}` patterns in rebuild_brain.py where `variable` is already a JSON string:

| Pattern | Variable Type | Fix |
|---------|--------------|-----|
| `{{{groups_js}}}` | `json.dumps(dict)` → `{"key":...}` | `{groups_js}` |
| `{{{levels_js}}}` | `json.dumps(dict)` → `{"0":5,...}` | `{levels_js}` |

Safe patterns (these correctly use `{{}}`):
- CSS content: `*{{margin:0;padding:0}}` — literal braces in CSS
- JS object literals: `return {{id: n.id, ...}};` — literal braces in JS
- Template strings: `'...'+otherId+'...'` — string concatenation, no injection

## Real Fix Applied
In `rebuild_brain.py`, the f-string template changed from:
```python
var groups = {{{groups_js}}};
var levelCounts = {{{levels_js}}};
```
to:
```python
var groups = {groups_js};
var levelCounts = {levels_js};
```

After rebuild, the graph showed 373 nodes, 1950 edges correctly.
