# Desktop Audit & Material-Seed Protocol

When Scott asks to clean the Desktop and move materials into Jerry's Home:

## Step 1: Full Desktop Inventory

```bash
ls -la /c/Users/kevin/Desktop/
# Then dive into each folder:
find /c/Users/kevin/Desktop/<folder> -maxdepth 2 -type d
find /c/Users/kevin/Desktop/<folder> -maxdepth 2 -type f | head -30
du -sh /c/Users/kevin/Desktop/<folder>
```

## Step 2: Classify Everything

Three buckets:
- **WICHTIG** → project data (Decks, Bilder, Templates, Inventory, Configs, Credentials)
- **KANN WEG** → temp files, duplicates, personal files, shortcuts, empty files, screenshots
- **BRAUCHBAR** → materials usable for future products (copy to D:\jerrys-brain\material\)

Present buckets to Scott before acting. Let him decide.

## Step 3: Move Trash

Create `C:\Users\kevin\Desktop\unwichtig\` and move all "KANN WEG" items there:

```bash
mkdir -p "/c/Users/kevin/Desktop/unwichtig"
mv "/c/Users/kevin/Desktop/something" "/c/Users/kevin/Desktop/unwichtig/"
```

DO NOT delete — always move to unwichtig. Scott might want something back.

## Step 4: Copy Materials to Jerry's Home

Structure:
```
D:\jerrys-brain\material\
├── deck-references\
│   ├── ffc-v5/              ← 29 Roacle Decks (v5, je 6 PDFs)
│   ├── etsy-fertig-decks/   ← Referenz-Decks
│   ├── master-pdfs/         ← Vorlagen
│   └── spirit-awakening/    ← Referenz-Deck
├── card-assets\
│   ├── vision-oracle/       ← Karten + Sheets
│   ├── grok-sheets/         ← Design-Sheets
│   ├── card-pages/          ← Print-Ready PNGs
│   └── mockups/             ← Mockups & Visuals
├── templates-guides\
│   ├── skills/              ← .skill files
│   ├── build-scripts/       ← Python build scripts
│   └── guides/              ← HTMLs, Markdowns, Pläne
└── product-tracker/
    └── processed_decks.xlsx
```

Use `cp -r` (COPY ONLY — never `mv` originals).
Create directory structure FIRST, then copy in parallel batches.

## Step 5: Verify Copies

Compare file counts between source and destination for EVERY folder. Use `wc -l` for counts. Report discrepancies immediately.

## Step 6: Seed & Build

```bash
cd /d/jerrys-brain && python3 web/build.py
```

This runs ALL seeds including `seed_material.py` which scans the material/ folder and creates Deck + File nodes for every deck and PDF.

## Pitfalls

- **Never copy .exe or unknown .zip files** from mockup folders — they may be suspicious.
- **Background copies large files** (>200 MB) with `terminal(background=True, notify_on_complete=True)`.
- **Verify the final build** — check `brain.html` was generated (du -sh /d/jerrys-brain/web/brain.html) and node count grew.
- **CLAUDE.md files** are guides, not credentials — they belong in templates-guides/guides/ not in credentials/.
- **LNK and .url files** are shortcuts — always trash, never copy.
- **Empty files** (0 bytes) are always trash.
