# Credential & Memory Seed — seed_credentials.py

## Purpose
Adds API-Token-Storage, Connections, Shop-Data and Jerry's Memory Facts to the graph.
Runs automatically in `build.py` after `seed_everything.py` + `seed_second_brain.py`.

## What It Creates

### Project Nodes (8)
| Node ID | Label | Attributes |
|---------|-------|------------|
| `credential_vault` | 🔐 Jerry's Credential Vault | path, security notice |
| `cred_etsy_api` | Etsy API v3 — vpdeDigital | shop_id, keystring, secret, shipping, taxonomy |
| `cred_grok_api` | Grok Imagine CLI (Rick) | command, rate_limit |
| `cred_github` | GitHub — vP-Store/jerry-backup | repo |
| `cred_fal_ai` | FAL.ai Image Generation (Nous) | cost_per_image |
| `memory_vault` | 🧠 Jerry's Memory Vault | purpose, location |
| `jerrys_home` | 🏠 Jerry's Home (D:\\) | drive_size, purpose |
| `jerry_hermes` | 🤖 Jerry (Hermes Agent) | model, provider, host |

### File Nodes (2)
| Node ID | Label | Path |
|---------|-------|------|
| `cred_etsy_token` | etsy_token.json | D:\jerrys-brain\data\credentials\ |
| `cred_etsy_info` | etsy_api.md | D:\jerrys-brain\data\credentials\ |

### Theme Nodes (1)
| Node ID | Label | Attributes |
|---------|-------|------------|
| `etsy_shop_vpde` | vpdeDigital Shop | shop_id, url |

### Deck Nodes (8)
One per Etsy product: Anger, Anxiety, Burnout, Codependency, Emotional Regulation, Grief, HSP, Inner Child.
Each has `status: "aktiv auf Etsy"` + `versions: "MINI €4.99 / CORE €9.99 / PREMIUM €17.77"`.

### Concept Nodes (11 Memory Facts)
`mem_*` nodes with truncated name + full description, all linked to `memory_vault`.

## Edges Created

```
credential_vault -[CONTAINS]-> cred_etsy_api
credential_vault -[CONTAINS]-> cred_grok_api
credential_vault -[CONTAINS]-> cred_github
credential_vault -[CONTAINS]-> cred_fal_ai
cred_etsy_token -[BELONGS_TO]-> cred_etsy_api
cred_etsy_info -[BELONGS_TO]-> cred_etsy_api
cred_etsy_api -[OWNS_SHOP]-> etsy_shop_vpde
etsy_shop_vpde -[SELLS]-> deck_etsy_anger (×8)
cred_etsy_api -[USED_BY]-> skill_etsy_draft  (if exists)
cred_grok_api -[USED_BY]-> skill_anger_resentment  (if exists)
mem_* -[BELONGS_TO]-> memory_vault
jerrys_home -[CONTAINS]-> memory_vault
jerrys_home -[CONTAINS]-> credential_vault
jerry_hermes -[LIVES_IN]-> jerrys_home
jerry_hermes -[USES]-> memory_vault
```

## Adding New Credentials (Pattern)

1. Create info file in `D:\\jerrys-brain\\data\\credentials\\`
2. Add node definition to `seed_credentials.py` (Project + File + optional supporting nodes)
3. Add edge connections to existing services/skills
4. Run `build.py` to rebuild the graph

Security: store live access_tokens in the JSON files, NOT as node attributes.
The graph stores only meta-info (keystring, shop IDs, etc.).

**For a complete step-by-step guide on adding new services (like Shopify, Stripe, Pinterest), see `references/adding-new-service.md`.**
