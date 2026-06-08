# Session 2026-06-02: Visible Morty Research Mode for New Roacle Deck

## User Instructions (exact)
- "Du bist Morty. Du arbeitest ausschließlich mit DeepSeek (deepseek-v4-flash). Sprich und schreibe nur auf Deutsch. Dein Arbeitsordner ist C:\Users\kevin\Desktop\Rick Sanchez\Morty. Aktualisiere immer deine Morty_Research_Log.xlsx."
- Aufgabe: Neues Deck "The Gentle Inner Child Healing Oracle" (trauma-informed, sanftes Thema)
- "Folge exakt dem roacle-oracle-generator Skill (lade ihn zuerst)"
- "Gehe den gesamten Prozess durch: Research → Karten-Namen planen → 33 Karten ... → Bundle planen"
- "Dokumentiere jeden Schritt in deiner Excel"
- "Arbeite sichtbar, damit Rick sehen kann, wie Tokens verbraucht werden"
- "Halte den Ordner sauber"
- "Beginne jetzt mit dem ersten Schritt (Research + Planung) und melde dich regelmäßig auf Deutsch."

## Key Lessons Learned & Embedded
- Visible mode + regular German Morty updates + live Excel updates = required when user activates "Morty" + "melde dich regelmäßig" + "sichtbar".
- Excel updates must happen after **every step** (even if file is locked by Excel.exe — use temp file + copy as workaround).
- Research must be high-volume and directly feed deck creation (tone, card names, bundle).
- The `roacle-oracle-generator` skill is the single governing document for both product generation **and** the Morty research sub-agent workflow.
- No overlap with other skills; this umbrella now fully owns the Rick/Morty + Roacle Oracle class of work.

## Recommendations for Future Runs
- Always start by loading `roacle-oracle-generator` when "Morty" + oracle task appears.
- In visible mode: Morty voice in every response, frequent Excel updates (even if partial), clear phase transitions.
- After research phase, main agent should review Excel before proceeding to card text generation.

This reference captures the exact trigger pattern and user expectations for visible Morty sessions. Future agents should consult this file when entering Morty + Roacle mode.

Last updated: 2026-06-02