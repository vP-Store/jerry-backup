# Second Brain & Token Efficiency (2026-06-02 Session)

## Discovered Problems

1. **Memory overflow**: Constantly hitting 2,200 char limit, needing to delete/merge entries
2. **skill_view() bloat**: Loading the full SKILL.md (15K tokens) just for a quick fact check
3. **Roundtrip waste**: Each read_file/write_file/patch is a separate API roundtrip
4. **Context window bloat**: Old verbose memory stays in context for every call

## Implemented Solutions

### 1. second_brain/ Folder
Created at `C:\Users\kevin\Desktop\Rick Sanchez\second_brain\` with 5 files:
- fpdf2/critial-pitfalls.md - All PDF generation errors
- fpdf2/design-patterns.md - Colors, borders, diamonds
- roacle/produkt-struktur.md - Bundle formats, pricing
- user/preferences.md - User communication preferences
- workflows/roacle-deck-erstellung.md - Step-by-step workflow

### 2. jerry_tools.py Batch Helper
Created at `C:\Users\kevin\Desktop\Rick Sanchez\Jerry\jerry_tools.py`
All-in-one batch operations via execute_code. Import with:
```python
import sys, os
sys.path.insert(0, r"C:\Users\kevin\Desktop\Rick Sanchez\Jerry")
from jerry_tools import JerryTools
```

### 3. Memory Compaction
Reduced from 87% (1,906 chars) to 29% (657 chars) by:
- Removing duplicate information already in second_brain/
- Using compact key=value format
- Keeping only absolute essentials

### Token Savings Summary
| Change | Before | After | Saving |
|--------|--------|-------|--------|
| Memory compaction | 1,906 chars | 657 chars | -1,249/call |
| skill_view → second_brain | 15K tokens | 1.3K tokens | -90%/load |
| N×tool_calls → execute_code | N roundtrips | 1 roundtrip | -80%/batch |
| Verbose preferences | 3 entries | 1 compact entry | -66% |
