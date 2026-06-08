# HTTP Server & Cache Pitfalls — Verification Protocol

## The #1 Cause of "es funktioniert nicht"

The Python `http.server` (python3 -m http.server 5000) dies silently every
2-5 minutes when running in background mode. When the user reloads their
browser, they see either:
- A cached version of the old page
- A browser error page

Meanwhile, the Hermes browser tool still works because it uses a cloud
browser that routes differently. This creates the illusion that "it works
in chat but not in my browser".

## Verification Protocol (MANDATORY before any "F5" request)

```bash
# 1. Check server is alive
curl -s -o /dev/null -w "%{http_code}" http://localhost:5000/brain.html
# Must return 200. Anything else = server dead.

# 2. Check the CORRECT content is served
curl -s http://localhost:5000/brain.html | grep "minVelocity:0"
# Verify the key feature is present in the served HTML
```bash
# 3. If server is dead:
#    Kill ALL python processes
taskkill /F /IM python.exe 2>/dev/null
taskkill /F /IM python3.exe 2>/dev/null
#    Restart — always use serve.py (stdlib, no Flask dependency)
cd "/d/jerrys-brain/web" && python3 serve.py
#    Wait and verify
sleep 2
curl -s -o /dev/null -w "%{http_code}" http://localhost:5000/brain.html
```

> **Windows Unicode pitfall**: If you see `UnicodeEncodeError: 'charmap' codec can't encode character`, 
> the `print()` statements in server.py/serve.py contain emoji characters incompatible with Windows cp1252.
> **Fix**: Replace emoji in `print()` calls with ASCII text (e.g., `[BRAIN]` → `🧠`, `[Ctrl+C]` → `🔴`).
> Docstrings and HTML are not affected — only `print()` causes the crash.

## Browser Cache

- **F5** = normal reload (may use cache)
- **Ctrl+F5** = hard reload (bypasses cache) — USE THIS
- Edge caches more aggressively than Chrome
- When user reports discrepancy between chat and browser: ALWAYS check
  server first with curl, THEN ask for Ctrl+F5

## Static HTML Alternative (No Server Needed)

The most reliable approach: open `D:\\jerrys-brain\\web\\brain.html` directly
in the browser using the `file://` protocol. No server, no cache issues.

**CRITICAL**: `file://` browsers block external scripts (CDN AND local files).
After building, you MUST inline vis.js to make it work:

```bash
# 1. Build the static file
python3 D:/jerrys-brain/web/build.py

# 2. Download vis.js locally
curl -sL -o D:/jerrys-brain/web/vis-network.min.js \
  "https://unpkg.com/vis-network@9.1.6/standalone/umd/vis-network.min.js"

# 3. Inline vis.js into brain.html
python -c "
with open(r'D:\jerrys-brain\web\vis-network.min.js', 'r') as f:
    vis = f.read()
with open(r'D:\jerrys-brain\web\brain.html', 'r') as f:
    html = f.read()
old = '<script src=\"https://unpkg.com/vis-network/standalone/umd/vis-network.min.js\"></script>'
if '</script>' in vis:
    vis = vis.replace('</script>', '<\\/script>')
html = html.replace(old, f'<script>{vis}</script>', 1)
with open(r'D:\jerrys-brain\web\brain.html', 'w') as f:
    f.write(html)
print(f'Done — {len(html)//1024} KB standalone')
```

Then open: `file:///D:/jerrys-brain/web/brain.html`
Vis.js is embedded inline — no external loads, works 100% offline.

## serve.py (More Reliable Than http.server)

`D:\jerrys-brain\web\serve.py` uses `socketserver.TCPServer` with
`allow_reuse_address = True`. It stays alive longer than `http.server`
and logs requests, making it easier to debug.

```bash
cd /d/jerrys-brain/web && python3 serve.py
```
