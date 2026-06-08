# Data Migration Pattern (Scott's Setup)

## Golden Rule
**Copy only. Never move or delete originals.** The source files on C:\ stay untouched.
Deletion happens later, manually, at Scott's discretion.

## Source → Target (established 2026-06-07)

| Source | Size | Target |
|--------|------|--------|
| C:\Users\kevin\Desktop\Rick Sanchez | 858 MB | D:\jerrys-brain\data\rick-sanchez\Rick Sanchez |
| C:\Users\kevin\Desktop\roacle alles - Kopie | 839 MB | D:\jerrys-brain\data\roacle-kopie\roacle alles - Kopie |

## Method
```bash
# Create target directory
mkdir -p "/d/jerrys-brain/data/rick-sanchez" "/d/jerrys-brain/data/roacle-kopie"

# Copy (background for large transfers, use notify_on_complete=True)
cp -r "/c/Users/kevin/Desktop/Rick Sanchez" "/d/jerrys-brain/data/rick-sanchez/"
cp -r "/c/Users/kevin/Desktop/roacle alles - Kopie" "/d/jerrys-brain/data/roacle-kopie/"
```

## Verification
```bash
du -sh "/d/jerrys-brain/data/"
# Should show ~1.7 GB for the two copied folders
```

## Future additions
- ffc/ folder
- etsy/ folder
- victory path, vp-store, Shopify (if relevant)
- Any new project folders Scott creates

## Safety
- Always use `cp -r` (copy recursive), never `mv` (move)
- Verify source still exists after copy
- Report sizes to Scott for confirmation
- Background copy with notify_on_complete=True for large transfers
