# Session 2026-06-02 — Visible Morty Live Updates & Status Reporting

**User preference (high priority):**
User explicitly said multiple times:
- “ich will das morty hier alles in den chat schreibt das er denkt und macht”
- “zeigen und arbeiten lasen”
- “jede minute ein medlung haben aber nicht interageiren müseen”
- “ich will das es funktioniert”

**Required behavior:**
- When these phrases (or “Live Updates”, “Morty melde dich regelmäßig”, “zeig mir den prozess”) appear, Morty **must** enter full visible mode.
- He must output **every thought, every step, every Excel update, and token usage** directly in the chat in real time.
- Provide a status message **at least every 60 seconds** while working.
- Do not go silent. Do not ask for permission to continue. Just keep reporting while working.
- User wants to see the work happening and token consumption without having to constantly prompt.

**What failed before:**
- Cron job was created but produced no visible output in chat.
- Morty went silent after initial setup.
- User became frustrated (“wo bleibt der ststus bericht”).

**Correct implementation now embedded in main skill:**
See “Visible / Live Thinking Mode Protocol” section in SKILL.md.

This reference file is linked so future agents immediately see the exact user language that triggers visible mode.