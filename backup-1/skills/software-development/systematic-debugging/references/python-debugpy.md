# Python Debugger Setup (pdb + debugpy)

## Overview

Three tools, picked by situation:

| Tool | When |
|------|------|
| **`breakpoint()` + pdb** | Local, interactive, simplest. Add `breakpoint()` in the source, run normally, get a REPL at that line. |
| **`python -m pdb`** | Launch an existing script under pdb with no source edits. Useful for quick poking. |
| **`debugpy`** | Remote / headless / "attach to already-running process." Talks DAP, scriptable from terminal, works for long-lived processes (gateway, daemon, PTY children). |

**Start with `breakpoint()`.** It's the cheapest thing that works.

## When to Use

- A test fails and the traceback doesn't reveal why a value is wrong
- You need to examine the state of an object at a specific point
- The logic flow is too complex to reason about statically
- You want to test behavior of code that runs inside a long-lived process

## Tool 1: `breakpoint()` + pdb

### Setup

Zero setup. `breakpoint()` is a built-in since Python 3.7.

```python
def process_data(items):
    breakpoint()  # Execution pauses here
    for item in items:
        do_something(item)
```

Run the script/function normally. Execution halts at `breakpoint()` and drops you into a `(Pdb++)` REPL.

### Common pdb Commands

| Command | Shortcut | What it does |
|---------|----------|-------------|
| `list` | `l` | Show 11 lines around current line |
| `next` | `n` | Execute next line (step over) |
| `step` | `s` | Step into function call |
| `continue` | `c` | Resume execution until next breakpoint |
| `return` | `r` | Run until current function returns |
| `print expr` | `p expr` | Evaluate and print expression |
| `pp expr` | | Pretty-print expression |
| `locals()` | | Show all local variables |
| `globals()` | | Show global variables |
| `where` | `w` | Print stack trace |
| `up` | `u` | Move up one frame in stack |
| `down` | `d` | Move down one frame in stack |
| `args` | `a` | Print argument list of current function |
| `break lineno` | `b lineno` | Set breakpoint at line number |
| `break file:lineno` | | Set breakpoint in different file |
| `clear bp_num` | `cl bp_num` | Clear breakpoint by number |
| `disable bp_num` | | Disable breakpoint |
| `enable bp_num` | | Enable breakpoint |
| `!expr` | | Execute Python statement (e.g., `!x = 5`) |
| `interact` | | Start interactive Python interpreter at current state |
| `help` | `h` | Show pdb help |
| `q` | `q` | Quit debugger, abort program |

### Conditional Breakpoints

```python
breakpoint()  # In code, then in pdb:
# (Pdb) break 42  # break at line 42
# (Pdb) condition 1 x > 5  # only stop if x > 5
```

Or directly in code:
```python
def process(items, threshold):
    for i, item in enumerate(items):
        if item > threshold:  # ← line 12
            breakpoint()  # only break on interesting values
```

### Pdb++ (Better pdb)

```bash
pip install pdbpp
```

Enables:
- Syntax highlighting
- Sticky mode (always shows source context)
- Tab completion
- Smart command parsing

With pdbpp, `breakpoint()` uses `Pdb++` automatically. No code changes needed.

## Tool 2: `python -m pdb`

Run a script under pdb without editing the source:

```bash
python -m pdb script.py arg1 arg2
```

Pauses at the **first line** of the script. Set breakpoints with `b`, then `c` to run to them.

Useful when:
- You can't edit the source file (read-only filesystem, production container)
- You're not sure where to put the `breakpoint()` yet
- Quick investigation of an entry point

## Tool 3: debugpy (Remote/Headless Debugging)

### Installation

```bash
pip install debugpy
```

### Attach to Running Process

```python
import debugpy

# Allow other machines to connect (listen on all interfaces)
debugpy.listen(("0.0.0.0", 5678))

# Or limit to localhost
debugpy.listen(5678)

# Wait for a debugger client to attach before continuing
debugpy.wait_for_client()

# Now execution continues, client can set breakpoints
```

Start the process normally. Then connect with a DAP client (VS Code, PyCharm, or debugpy's CLI).

### Breakpoints After Attach

With the process already running and a debugger attached:

```python
# Set a breakpoint programmatically
debugpy.breakpoint()
```

Or set them from the DAP client's UI/commands.

### Scripting debugpy from Terminal

For non-interactive or agent-driven debugging:

```bash
# Start script with debugpy listening
python -m debugpy --listen 0.0.0.0:5678 --wait-for-client script.py
```

Then from another terminal:
```bash
# Use debugpy's CLI client to interact
python -m debugpy --connect localhost:5678
```

### DAP Protocol Directly

For fine-grained control from an agent:
```python
# debugpy speaks DAP over TCP. You can send DAP commands directly.
# Start debugpy server, then connect with any DAP client.
```

## When to Use Which

| Situation | Tool |
|-----------|------|
| Quick investigation, one `breakpoint()` in a test | `breakpoint()` + pdb |
| Can't edit source | `python -m pdb` |
| Long-running daemon (gateway, watcher, server) | debugpy |
| Debugging in CI/headless environment | debugpy (no TTY needed) |
| Need to automate breakpoints across runs | debugpy + DAP script |

## Pitfalls

1. **`breakpoint()` left in production code** — will hang the process if `PYTHONBREAKPOINT` is set or pdb is available. Use `PYTHONBREAKPOINT=0` to disable all breakpoints without editing code.
2. **pdb doesn't work well with stdin piped** — if you're running a script with `echo "input" | python script.py`, pdb's REPL will interfere with stdin.
3. **debugpy and port conflicts** — always check if the port is free before calling `listen()`.
4. **Firewalls** — debugpy listens on TCP; make sure the port isn't blocked between debugger and debugee.
5. **Multi-threaded code** — pdb/debugpy handle multiple threads, but breakpoints hit in any thread. Use conditional breakpoints to filter.

## References

- [pdb docs](https://docs.python.org/3/library/pdb.html)
- [debugpy on PyPI](https://pypi.org/project/debugpy/)
