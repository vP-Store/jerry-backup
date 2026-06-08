# Mini-Test Workflow

## Wann
Scott sagt "testlauf", "mini test", oder vor dem ersten Build eines neuen Decks.

## Umfang
- 6 Karten (2 Themen × 3 Karten)
- 2 Rituale (statt 6)
- 3 Journal-Tage (statt 30)
- 1 kurzer Closing Blessing
- 1 kurzer Welcome Guide
- 1 kurzes Etsy Listing

## Agenten-Reihenfolge
1. **Jerry** → Config via `roacle_new.py --deck "Name" --themes "3,3"`
2. **Morty** → Alle Quelldateien schreiben (Mini-Versionen)
3. **Rick** → 6 Karten-Bilder mit Text via Grok (1/Minute)
4. **Summer** → `roacle_build.py` — baut 6 PDFs
5. **Beth** → QA-Review mit QA-Checkliste.md

## Wichtig
- `delegate_task` timeout ist 600s (10 Minuten)
  → Rick mit 6 Karten × ~2-3min = ~12-18min — könnte knapp werden
  → Bei 28 Karten: Batch-Grösse = 3 Karten pro Delegation (sicher in 600s), ~10 Batches
- Alle Dateinamen müssen KONKRET und ABSOLUT sein (subagents speichern sonst im falschen Ordner)
- Summary: `mach alles fertig` = keine Zwischen-Updates — einmal losschicken und warten