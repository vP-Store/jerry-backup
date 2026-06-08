# Node.js Inspect Debugger Setup

## Overview

When `console.log` isn't enough, drive Node's built-in V8 inspector programmatically from the terminal. You get real breakpoints, step in/over/out, call-stack walking, local/closure scope dumps, and arbitrary expression evaluation in the paused frame.

Two tools, pick one:

- **`node inspect`** — built-in, zero install, CLI REPL. Best for quick poking.
- **`ndb` / CDP via `chrome-remote-interface`** — scriptable from Node/Python; best when you want to automate many breakpoints, collect state across runs, or debug non-interactively from an agent loop.

**Prefer `node inspect` first.** It's always available and the REPL is fast.

## When to Use

- A Node test fails and you need to see intermediate state
- ui-tui crashes or behaves wrong and you want to inspect React/Ink state pre-render
- A TypeScript build step produces surprising output
- You need to inspect the state of a long-running Node process (gateway, language server, dev server)
- You're in an agent environment without a browser DevTools

## Tool 1: `node inspect`

### Basic Usage

```bash
# Pause at first line
node inspect script.js

# Or add an explicit breakpoint in the source
# debugger;  // ← insert this line
node inspect script.js
```

### Commands

| Command | Shortcut | What it does |
|---------|----------|-------------|
| `cont` | `c` | Continue execution |
| `next` | `n` | Step next |
| `step` | `s` | Step in |
| `out` | `o` | Step out |
| `pause` | | Pause running code |
| `watch('expr')` | | Watch expression |
| `unwatch('expr')` | | Remove watch |
| `watchers` | | List watchers |
| `repl` | | Enter REPL mode to evaluate expressions |
| `.exit` | | Exit debugger |
| `exec expr` | | Evaluate expression in debugged context |
| `backtrace` | `bt` | Print backtrace |
| `setBreakpoint()` | `sb()` | Set breakpoint |
| `clearBreakpoint()` | `cb()` | Clear breakpoint |
| `list(n)` | | Show n lines of source context |
| `run` | | Run script (after restart) |
| `restart` | | Restart script |
| `kill` | | Kill script |

### Practical Example

```bash
$ node inspect src/server.js
< Debugger listening on ws://127.0.0.1:9229/abc123
< For help, see: https://nodejs.org/en/docs/inspector
debug> n
break in src/server.js:4
  2   const app = express();
  3   
  4   const PORT = process.env.PORT || 3000;  // ← paused here
  5   app.listen(PORT, () => {
  6     console.log(`Server running on port ${PORT}`);
debug> repl
> PORT
< 3000
> process.env.PORT
< undefined
> 
debug> c
```

### `debugger;` Statement

Insert `debugger;` in source code to act as a breakpoint when run with `node inspect`:

```javascript
function calculateTotal(items) {
  debugger;  // Execution pauses here
  return items.reduce((sum, item) => sum + item.price, 0);
}
```

## Tool 2: CDP (Chrome DevTools Protocol)

For non-interactive, scriptable, or automated debugging.

### Connection

```javascript
// Node.js client
import CDP from 'chrome-remote-interface';

async function debugProcess() {
  // Connect to already-running process
  // Launch with --inspect first
  let client;
  try {
    client = await CDP({ host: '127.0.0.1', port: 9229 });
  } catch {
    console.log('No debuggable process found on port 9229');
    return;
  }
  
  const { Debugger, Runtime } = client;
  
  await Debugger.enable();
  await Runtime.runIfWaitingForDebugger();
  
  // Set breakpoint in specific file at line 42
  await Debugger.setBreakpointByUrl({
    urlRegex: 'server\\.js',
    lineNumber: 42,
  });
  
  // Watch for paused event
  Debugger.paused((params) => {
    console.log('Paused at:', params.callFrames[0].location);
    
    // Evaluate expressions in paused context
    Runtime.evaluate({
      expression: 'JSON.stringify(myVariable)',
    }).then(result => {
      console.log('myVariable:', result.result.value);
    });
  });
}
```

### Launch + Attach

```bash
# Start with inspector enabled
node --inspect=0.0.0.0:9230 script.js

# Or for the process that's already running:
# 1. Send SIGUSR1 to enable inspector
# 2. Kill -USR1 <pid>
# 3. Then connect CDP client to the default port
```

## Setting Breakpoints Without Source Edits

```bash
# Start and pause immediately
node --inspect-brk script.js
# Then set breakpoints via CDP or REPL before continuing

# Connect to an already-running process
# (It must have been started with --inspect or --inspect-brk)
node inspect -p <pid>
```

## Pitfalls

1. **`node inspect` blocks stdin** — the debugger REPL takes over stdin. If the process needs pipe input, use CDP instead.
2. **Port conflicts** — default port 9229. Use `--inspect=0.0.0.0:9230` to specify a different port.
3. **Windows firewall** — may block ports 9229+. Add a firewall rule for the Node.js binary.
4. **Docker containers** — need to expose the debug port and bind to 0.0.0.0: `node --inspect=0.0.0.0:9229`
5. **Multiple --inspect processes** — each needs a unique port. Node auto-increments if port is busy.
6. **CDP and async stacks** — async stack traces require `--async-stack-traces` flag.
7. **Production security** — never leave `--inspect` enabled in production or on public interfaces.

## Reference

- [Node.js debugging guide](https://nodejs.org/en/docs/guides/debugging-getting-started/)
- [chrome-remote-interface on npm](https://www.npmjs.com/package/chrome-remote-interface)
