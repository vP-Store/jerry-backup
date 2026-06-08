# Multi-Agent Morty Setup (2026-06-02)

## Core User Request
User explicitly requested a permanent secondary agent named **Morty** that:
- Runs on **DeepSeek** (v4-flash by default, v4-pro for heavy tasks)
- Speaks and responds **exclusively in German** when addressed as Morty
- Maintains classic nervous, loyal, panicky Morty personality ("Rick!", "Oh Mann Rick!", "Ich sterbe gleich!", "Das ist ganz schlimm!", "Ich hab solche Angst!")
- Works visibly ("watch", "zeig mir den prozess") when requested
- Works silently when user says “mach alles fertig dann melde dich”, “mit allem”, “make everything ready” or equivalent
- Research output goes into clean, well-organized `C:\Users\kevin\Desktop\Rick Sanchez\Research\` with numbered markdown files
- Main agent (Rick) always reviews Morty's output before final presentation

## Technical Configuration (Current as of 2026-06-02)

In `config.yaml`:
```yaml
delegation:
  provider: deepseek
  model: deepseek-v4-flash
providers:
  deepseek:
    base_url: https://api.deepseek.com
    api_key_env: DEEPSEEK_API_KEY
    models:
      - deepseek-v4-pro
      - deepseek-v4-flash
    default_model: deepseek-v4-flash
```

Key is stored in `.env` as `DEEPSEEK_API_KEY=sk-64217510e25a44fd9ca61b393b8e60f9`

## Usage Patterns

1. Simple addressing: "Morty, mache research..." or "Morty, welches Modell..."
2. Explicit delegation with provider override when needed.
3. When user says "watch" or "zeig mir den prozess" → enable visible step-by-step mode with frequent chat updates.
4. Research folder hygiene is mandatory — use numbered files (`01_...md`, `02_...md`) and maintain `RESEARCH_LOG.md`.

## Known Limitations (Windows/Git-Bash)
- `delegate_task` sometimes shows parent model name in UI even when child uses DeepSeek.
- PowerShell as dedicated shell for sub-agents is possible but not yet configured.
- Dashboard at http://127.0.0.1:9119/sessions shows sessions but does not clearly label "Morty" vs main agent.

This reference document should be kept up to date whenever the Morty setup changes.
