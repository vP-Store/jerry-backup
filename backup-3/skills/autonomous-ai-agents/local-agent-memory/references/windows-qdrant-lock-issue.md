# Windows Qdrant Local Lock Issue

## Error Signatures

### First symptom — Lock persists after clean exit
```
RuntimeError: Storage folder D:/jerrys-brain/mem0/qdrant_db is already accessed
by another instance of Qdrant client. If you require concurrent access,
use Qdrant server instead.
```

### Second symptom — Even fresh path fails (telemetry store locked)
```
RuntimeError: Storage folder C:\Users\kevin\.mem0\migrations_qdrant is already
accessed by another instance of Qdrant client.
```

### Cleanup error on shutdown
```
Exception ignored while calling deallocator <function QdrantClient.__del__ ...>:
  ...
  File "portalocker/portalocker.py", line 223, in lock
    msvcrt.locking(fd, mode, self._msvcrt_lock_length)
PermissionError: [Errno 13] Permission denied
```

## Root Cause

`qdrant-client` >= 1.18.0 uses `portalocker` for exclusive file locking on the on-disk QdrantLocal storage directory. On Windows, `portalocker` delegates to `msvcrt.locking()`, which:

1. Creates a `.lock` file in the storage directory
2. Holds an OS-level file lock via `msvcrt.locking()` (not advisory — Windows mandatory)
3. The lock **survives process termination** because `portalocker`'s cleanup in `__del__` fails with `PermissionError` (msvcrt can't unlock what it couldn't lock fully)
4. On next `QdrantClient(location=path)` init, `_load()` sees the stale `.lock` and raises `AlreadyLocked`

## Failed Fixes

| Attempt | Result |
|---------|--------|
| `rm -f .lock` | "Device or resource busy" — Windows holds the handle |
| `rm -rf qdrant_db/` | Directory recreates itself (deleted processes still writing) |
| `taskkill /F /IM python.exe` | Lock file handle persists in kernel |
| `rm -rf ~/.mem0/` | Telemetry store has same lock |
| New path (`qdrant_db_alt`) | Blocks on telemetry store (`~/.mem0/migrations_qdrant`) |
| `force_disable_check_same_thread=True` | Not accepted by Mem0 config validation |
| `PORTALOCKER_DISABLE=1` env var | Portalocker does not honour this |

## Working Alternative

Replace on-disk Qdrant with `:memory:` mode (Mem0 config):
```python
'vector_store': {
    'provider': 'qdrant',
    'config': {
        'client': ':memory:',  # No file locking
        'collection_name': 'jerrys_brain',
        'embedding_model_dims': 768,
    }
}
```
**Downside**: data is lost on process restart.

Or use the custom JSON+Ollama approach (see SKILL.md) for persistent, no-lock storage.
