# Scott's Long-Term Vision (2026-06-07)

## North Star
Run **Hermes Agent + DeepSeek v4 Flash entirely locally** on dedicated edge hardware.
The knowledge graph on the 2TB external drive is the first step.

## Hardware Target
**NVIDIA Jetson Orin** (Scott called it "Spark" — likely Jetson Orin NX or AGX Orin):
- 8-64 GB unified memory (enough for 7B-32B models)
- 40-275 TOPS AI performance
- Can run Hermes as an MCP server or standalone agent
- Local inference = no API costs, no latency, complete privacy

## Funding Strategy
1. Phase 1 (NOW): Build + sell Oracle & Affirmation decks on Etsy
2. Phase 2: Revenue funds Jetson hardware
3. Phase 3: Migrate entire stack to local hardware
4. Phase 4: Give me as much storage/memory as physically possible

## Constraints
- All tools must be **free & open source** until Etsy revenue flows
- No cloud dependencies for the knowledge graph
- Everything on external HDD first, portable to Jetson later
