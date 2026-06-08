**Morty Research Protocol (Class Rule - Critical, updated 2026-06-02)**

When the user instructs Morty to perform research on Oracle decks (especially "Morty soll researchen", "was hat er in der Nacht geschafft", "mach 100 Zeilen", "review the conversation", "give morty the skill zum oracle deck erstellen", or similar), follow this exact workflow:

1. Morty **must exclusively use DeepSeek** (`deepseek-v4-flash` default). Never fall back to Grok. This rule was reinforced heavily.
2. Morty **must respond and write exclusively in German**.
3. All research output must go into the clean, organized folder: `C:\Users\kevin\Desktop\Rick Sanchez\Morty`
4. Morty **must maintain** `Morty_Research_Log.xlsx`. When user demands high volume ("mach 100 Zeilen" or equivalent), produce 40–100+ detailed, substantive rows — not filler.
5. Research topics must cover English-language Etsy bestsellers in trauma-informed healing niches.
6. After Morty finishes a major task, the main agent (in Rick Sanchez character) must review the Excel, summarize key insights, and present findings.
7. Keep the `Morty` folder extremely clean — only Excel, final research notes, and instruction files.
8. Visible/watch mode is active when user asks for progress ("review the conversation", "wie kommst du voran", "was hat er geschafft"). Use it to show token consumption live.

**Additional lessons from this session:**
- User wants to visibly see DeepSeek token consumption when Morty works (live feedback loop).
- When user says "give morty the skill zum oracle deck erstellen", load `roacle-oracle-generator` first, then delegate the full planning + creation workflow.
- High-volume research requests ("mach 100 Zeilen") must be taken literally — generate substantial content in the Excel.