# Frameless Launcher (.bat) for WebGL Graphs

## Problem
Standalone HTML files open in a browser with full chrome (address bar, tabs, bookmarks bar). For a fullscreen graph visualization, this chrome is distracting.

## Solution: Edge/Chromium `--app` mode

```bat
@echo off
title Jerry 3D
start "" msedge --app="file:///D:/path/to/graph-3d.html" --no-first-run --no-default-browser-check
```

### How it works
- `--app=` flag creates an app-style window with NO browser UI
- No address bar, no tabs, no bookmarks bar, no menu bar
- Still has title bar and close/minimize/maximize buttons
- Full WebGL/Three.js support (unlike HTA which lacks WebGL)
- Works with Edge (msedge), Chrome (chrome), and most Chromium forks

### Which browser to use
| Browser | Command | Notes |
|---------|---------|-------|
| Edge (Win10+) | `msedge --app="..."` | Preinstalled, reliable |
| Chrome | `chrome --app="..."` | Needs install, same engine |
| Firefox | `firefox --app="..."` | Different flag syntax, less tested |

**Edge is recommended** — it's preinstalled on Windows 10/11, supports WebGL, and the `--app` flag works reliably.

### Placement
- Place one `.bat` in the same folder as the HTML (portable)
- Place a copy on the Desktop for quick access
- The bat uses `%~dp0` to find the HTML relative to itself (portable batch)

### File paths
Use POSIX-style paths with `file:///` prefix for local files:
```
file:///D:/path/to/file.html    ✅ works
file:///D:\path\to\file.html    ❌ backslash breaks URL parsing
```

## Cache Busting (Critical!)

In `--app` mode, the browser aggressively caches HTML pages. Even after editing, the OLD cached version shows. F5 does NOT help.

### Solution A: Cache-busting query param

Append `?v=%random%` to the URL. `%random%` is a unique Windows batch variable on each launch:

```bat
:: For HTTP-served pages:
start "" msedge --app="http://localhost:5000/page.html?v=%random%" --no-first-run

:: For file:// pages:
start "" msedge --app="file:///D:/path/to/page.html?v=%random%" --no-first-run
```

### Solution B: Meta tags in HTML

Add to `<head>` of any served HTML:

```html
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
<meta http-equiv="Pragma" content="no-cache">
<meta http-equiv="Expires" content="0">
```

Use both solutions together for bulletproof results.

## Combined Launcher (Server + Two Windows)

When you need to start a Python HTTP server first, then open multiple graph windows:

```bat
@echo off
title My Graphs

cd /d D:\path\to\web

:: Kill old server
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5000') do taskkill /f /pid %%a >nul 2>&1

:: Start server
start /min pythonw serve.py

:: Wait for server
:wait
timeout /t 2 /nobreak >nul
curl -s -o nul http://localhost:5000/page-a.html && goto :open
goto :wait

:open
:: Window 1 (served via HTTP, cache-busted)
start "" msedge --app="http://localhost:5000/page-a.html?v=%random%" --no-first-run

:: Window 2 (standalone file, cache-busted)
start "" msedge --app="file:///D:/path/to/page-b.html?v=%random%" --no-first-run

exit
```

## Alternative: Simple open (no frameless)

```bat
@echo off
start "" "D:\path\to\file.html"
```

Use this when:
- User wants to keep browser chrome (address bar, dev tools)
- No Edge/Chrome available
- Testing/debugging
