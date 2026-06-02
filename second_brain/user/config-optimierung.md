# Jerry's Config-Optimierung (2026-06-02)

## Toolsets deaktiviert
- `browser` — Browser Automation (10 Tools)
- `vision` — vision_analyze
- `image_gen` — image_generate
- `x_search` — X/Twitter Search
- `tts` — text_to_speech
- `messaging` — send_message (Telegram etc.)

## Skills aktiv (19)
Core: hermes-agent, hermes-agent-skill-authoring, roacle-oracle-generator, etsy-draft-listing-automation, morty-agent
Dev: plan, writing-plans, test-driven-development, systematic-debugging, requesting-code-review, subagent-driven-development, spike, codebase-inspection
Design: architecture-diagram, design-md, humanizer, nano-pdf
Kanban: kanban-orchestrator, kanban-worker

## Config-Pfad
`C:\Users\kevin\AppData\Local\hermes\config.yaml`
Backup: `config.yaml.bak`

## Wieder aktivieren
Toolsets: `hermes config set agent.disabled_toolsets '[]'` (leere Liste = alle aktiv)
Ein Skill: Config manuell editieren, Eintrag aus `skills.disabled` entfernen
Alle Skills: `skills.disabled` auf `[]` setzen
