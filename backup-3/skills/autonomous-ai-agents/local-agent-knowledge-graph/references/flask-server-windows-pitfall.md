# Windows HTTP Server for brain.html

## The problem with Flask

On Windows + MSYS bash, Flask background processes (`terminal(background=True)`)
may crash silently with no output — the process shows "running" but nothing
listens on port 5000. The output buffer remains empty.

## The fix: Python's built-in http.server

```python
# Start (background)
terminal(background=True, command="cd /d/jerrys-brain/web && python3 -m http.server 5000")

# Verify
terminal(command="sleep 2 && curl -s http://localhost:5000/brain.html | head -3")
```

Advantages:
- No Flask dependency needed
- Serves static files instantly
- Reliable in MSYS background mode
- Zero config

## Lifecycle

```bash
# Check if running
netstat -ano | grep 5000 | grep LISTEN

# Kill old server (if port in use but not responding)
# Use process(action='kill') first; if that fails:
taskkill /F /IM python.exe && taskkill /F /IM python3.exe

# Reseed + rebuild + restart
python3 D:/jerrys-brain/web/build.py
# Then start http.server again
```

## Cache busting

When the user says "bei mir läuft die alte Version":
1. Kill the HTTP server
2. Rebuild brain.html
3. Restart the server
4. Tell user to close browser tab AND reopen (refresh not always enough)

If it STILL shows old data, the server is serving from a different directory
or there's a stale process overwriting the export. Kill ALL Pythons and restart.
