# Session 2026-06-02: Morty Visible Mode & Structural Corrections

## Key User Corrections Captured in Skill

**1. Card Structure (repeatedly reinforced)**
- Always 28 oracle cards + 5 supporting pages (Cover, Begrüßung/Welcome, Instruction, etc.) = exactly 33 pages total.
- Previous assumption of "33 cards" was incorrect. Updated in Core Rules and Quality Checklist.

**2. Morty Behavior in Visible Mode**
- When user says "ich will das morty hier alles in den chat schreibt das er denkt und macht", "Morty melde dich regelmäßig", "zeig mir den prozess" or similar → Morty must output **every thought and step live in the chat**.
- Must stay in nervous German Morty character.
- Must update Morty_Research_Log.xlsx visibly after major steps.
- Must use DeepSeek exclusively (user said "hauptsache er nutzt deepseek und nicht grok").

**3. Research Volume**
- User demanded high-volume logging (explicitly said "mach 100 zeilen"). 4–10 rows after overnight work is unacceptable. Target 40–100+ meaningful rows per research phase.

**4. Folder Discipline**
- All Morty work stays strictly in `C:\Users\kevin\Desktop\Rick Sanchez\Morty`
- Only clean files: Excel, instruction md, active deck files. No junk.

## Implications for Future Runs
- The `roacle-oracle-generator` skill now governs both deck generation **and** Morty research delegations.
- Visible mode takes precedence over "silent until finished" when explicitly requested.
- First step in any new deck under visible mode should be a clear live status message from Morty.

This reference file was created during the session where the user became frustrated with Morty's lack of visible progress and incorrect card count assumption.