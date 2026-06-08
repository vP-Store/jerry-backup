# Scott's Roacle Team — Workflow & Pipeline

Stand: 2026-06-02 (major restructure: Morty starts, fix-loop with Beth Re-Check)

## Team

| Agent | Profil | Rolle | Modell |
|-------|--------|-------|--------|
| Jerry 🤝 | `default` | Orchestrator — delegiert, koordiniert, entscheidet | DeepSeek v4-flash |
| Morty 🐭 | `morty` | Inhalte + File-Moving + Inventory (START + ENDE) | DeepSeek v4-flash |
| Rick 🧪 | `rick` | Bilder via Grok Imagine CLI | Grok (grok-composer-2.5-fast) |
| Summer 🎨 | `summer` | PDF-Bau (6 PDFs pro Deck aus MDs + Bildern) | DeepSeek v4-flash |
| Beth 🧐 | `beth` | QA/Kritik — Vollreview + Re-Check nach Fixes | DeepSeek v4-flash |

## Pipeline für ein neues Deck (KORREKTE REIHENFOLGE)

```
Scott → Jerry (Orchestrator)

  ❶ MORTY — Inhalte erstellen
  • Wählt nächstes Thema aus Inventory XLSX (Status "Planned")
  • Schreibt ALLE Texte (Englisch!):
    - 28 Karten mit Titeln + Prompts (Format: **Card N — Title** + **Prompts**)
    - Welcome Guide (A5, 3 Seiten)
    - Gentle Ritual Companion (A4, 7 Rituale, 1 pro Seite)
    - 30-Tage Journal (A4, 33 Seiten)
    - Closing Blessing (A4, 2 Seiten)
    - Etsy Listing Text

  ❷ RICK — Bilder generieren (WEISS jetzt Thema + Karten-Titel!)
  • grok agent headless -m grok-composer-2.5-fast -p "..."
  • Stil: watercolor, ethereal, trauma-informed healing

  ❸ SUMMER — 6 PDFs bauen
  • Lädt Mortys MDs + Ricks Bilder
  • Baut ALLE 6 PDFs per python3 roacle_build.py

  ❹ BETH — QA Vollreview (KOMPLETT)
  • Öffnet QA-Checkliste (siehe references/beth-qa-checklist.md)
  • Prüft ALLE 6 PDFs
  • Meldet Fehler als: [KRITISCH/KOSMETISCH] [PDF] Seite X: Was → SOLL → WER

  ❺ JERRY — Entscheidung
  • Prüft Beths Fehlerliste
  • Entscheidet: Summer/Layout? Morty/Inhalt? Rick/Bilder?

  ❻ FIX-LOOP (nur bei Mängeln)
  • Summer/Morty/Rick fixen (jeder nur seinen Part)
  • BETH RE-CHECK (MINIMAL — nur die kritisierten Punkte)
  • Jerry prüft erneut → OK? → weiter

  ❼ MORTY — Finalisierung
  • Files verschieben: fertig für claude/<Deck>/PDFs/ + MDs/
  • Inventory XLSX: neues Deck → Status "New"
  • CSV-Kopien syncen
  • "Fertig ✅"
```

## Beth QA Re-Check Pattern

| Review # | Umfang | Kosten |
|----------|--------|--------|
| #1 Vollreview | Alle 6 PDFs, komplette Checkliste | Hoch (einmalig) |
| #2 Re-Check (nach Fixes) | Nur die kritisierten Punkte | ~10% von #1 |

Beth bekommt beim Re-Check: "Prüfe nur Punkt 3, 7, 12 — sind die sauber gefixt?"

## Kanban-Board

Board: roacle | DB: ~/AppData/Local/hermes/kanban/boards/roacle/kanban.db
Dashboard: http://127.0.0.1:9119/kanban
Dispatcher: alle 30s | Cross-profile notifications aktiv

Profile als Assignees: default (Jerry), summer, beth, morty, rick

## Wichtige Regeln

- **Reihenfolge:** Morty (Inhalt) → Rick (Bilder) → Summer (PDFs) → Beth (QA) → Jerry (Fix-Entscheid) → Fix-Loop → Morty (Finale)
- **Jerry baut nix selbst** — delegiert nur
- **Rick = Grok CLI** (grok agent headless -m grok-composer-2.5-fast), nie DeepSeek
- **Morty/Summer/Beth = DeepSeek** (v4-flash), nie Grok
- **Card Format:** `**Card N — Title**` + `**Prompts**` (NICHT `### Card N: Title`)
- **Layout:** mm-Einheiten (nie pts), Footer y=278(A4)/195(A5)
- **Inventory CSV:** Semicolon, Spalten: Product Name;Full Folder Name;Main Theme;Status;Version;Cards;Price;Priority;Notes
