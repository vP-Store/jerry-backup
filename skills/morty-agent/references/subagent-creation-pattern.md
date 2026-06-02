# Subagent Creation Pattern — Morty / Summer / Beth

## Prerequisites on this machine
- Hermes installed with `hermes` CLI available
- DeepSeek provider configured in main config.yaml (`DEEPSEEK_API_KEY` set)
- Base path: `/c/Users/kevin/Desktop/Rick Sanchez/`

## Commands template

```bash
# 1. Create profile
hermes profile create <name> --description "<one-liner>"

# 2. Set model + provider
hermes -p <name> config set model.default deepseek-v4-flash
hermes -p <name> config set model.provider deepseek

# 3. Write SOUL.md (personality)
# Edit ~/AppData/Local/hermes/profiles/<name>/SOUL.md

# 4. Create workspace folder
mkdir -p "/c/Users/kevin/Desktop/Rick Sanchez/<Name>/"
echo "# README" > "/c/Users/kevin/Desktop/Rick Sanchez/<Name>/README.md"
```

## Verification
```bash
hermes profile list
ls "/c/Users/kevin/Desktop/Rick Sanchez/<Name>/"
```

## Rules for all subagents
- **DeepSeek only** — Grok strictly forbidden
- **Task-focussed** — never more words than necessary
- **Communication:** Deutsch mit Rick, Englisch für Produktinhalte
- **Work in own folder** — never touch another subagent's workspace
