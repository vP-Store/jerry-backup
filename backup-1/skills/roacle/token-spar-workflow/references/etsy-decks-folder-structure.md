# Etsy Decks Folder Structure (Stand: 2026-06-04)

```
C:\Users\kevin\Desktop\etsy\
├── CLAUDE.md                          → Projektregeln für Subagents
├── etsy plan.txt                      → Arbeitsnotizen
├── claude instructions.txt            → Build-Anleitungen
│
└── Decks/
    ├── grokcards/              → RAW-Kartenbilder (QUELLE für neue v5 Builds)
    │   ├── mudras deck/                 53 JPGs (52+1)
    │   ├── The Wildheart Animal Spirit Oracle/  53 JPGs (52+1)
    │   ├── The Golden Thorn Oracle/      53 JPGs (52+1)
    │   ├── The Lumina Veil Oracle/       53 JPGs (52+1)
    │   └── Oracle Shadow work_MOVED/     37 JPGs ❌ unvollständig
    │
    ├── fertig/                 → Alte PDFs (NICHT v5! Nur Ideenquelle)
    │   ├── mudras deck/                   5 PDFs + 53 Karten ✅ (alt)
    │   ├── The Wildheart Animal Spirit Oracle/  5 PDFs + 53 Karten ✅ (alt)
    │   ├── The Golden Thorn Oracle/       5 PDFs + 53 Karten ✅ (alt)
    │   ├── The Lumina Veil Oracle/        5 PDFs + 53 Karten ✅ (alt)
    │   ├── Oracle Shadow work/            5 PDFs + 37 Karten ❌
    │   ├── oracle The Creatrix/           5 PDFs + 0 Karten ❌
    │   └── 7x "Nur Previews": 
    │       Cosmic Rose, Akash Library, Oracle Deck Light,
    │       mindful, nature, shadow work 2, Cosmic Weaver
    │
    ├── outputs/                → Backup alter fertig/ Kopien (gleicher Zustand)
    │
    ├── nicht fertig/           → Rohlinge mit Code-Dateinamen (selten nutzbar)
    │   └── Oracle Shadow work/All Cards/  37 Code-JPGs
    │
    ├── masterdokumente/        → 5 PDF-Vorlagen (identisch für ALLE Decks)
    │   ├── 52_Printable_Cards_PDF.pdf
    │   ├── Full_Guidebook_PDF.pdf
    │   ├── Sacred_Spreads_Cheat_Sheet_PDF.pdf
    │   ├── Print_Guide_Creatrix_Oracle_PDF.pdf
    │   └── Welcome__Instructions_PDF.pdf
    │
    ├── tracking/               → processed_decks.xlsx
    │
    ├── Decks Bilder/           → LEER
    └── etsy_drafts/            → LEER
```

## Wichtige Regeln

1. **Nur grokcards/ ist die Quelle für neue v5 Builds.** Alles andere ist Legacy/Vorschau.
2. **Ein Deck ist erst "fertig" wenn es via v5 Generator gebaut wurde.** Alte PDFs in fertig/ zählen nicht.
3. **Jedes vollständige Set = 53 JPGs** (52 Front-Karten + 1 Back.jpg). Ohne 53 Dateien kein Build.
4. **Master-PDFs** in masterdokumente/ sind identisch für alle Decks — werden nicht pro Deck angepasst.
5. **Generator-Pfad:** `C:\Users\kevin\Desktop\Rick Sanchez\anger-resentment-system\generate_deck_v5.py`
