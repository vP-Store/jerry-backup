# Umbrella-Building Consolidation Pass — June 2026

## Summary of Work

**19 skills processed** (14 consolidations, 5 prunings), **5 new/reinforced umbrella skills.**

### Clusters Processed

**1. GitHub Fragmentation (5 skills → 1 umbrella)**
The five narrow GitHub skills (`github-auth`, `github-code-review`, `github-issues`, `github-pr-workflow`, `github-repo-management`) were each a single facet of GitHub operations — auth setup, PR review, issues, lifecycle, repo management. A human maintainer writes ONE "GitHub Workflows" guide with labeled sections. Created `github-workflows` umbrella with 5 labeled sections (Auth, PR Lifecycle, Code Review, Issues, Repo Management), each showing `gh` CLI first then `curl` fallback. All 5 archived as absorbed.

**2. Baoyu Visual Content Fragmentation (2 archived into umbrella)**
`baoyu-comic` and `baoyu-infographic` were zero-use disabled siblings of `baoyu-article-illustrator`. Created `baoyu-visual-content` umbrella covering all three modes (article illustration, knowledge comic, infographic) with shared pipeline notes and per-mode reference files. Archived the two zero-use siblings. `baoyu-article-illustrator` remains active for backward compatibility.

**3. Plan / Writing Plans Near-Duplicate (1 absorbed)**
`writing-plans` and `plan` had ~95% identical content (both about writing implementation plans with bite-sized tasks, exact paths, complete code). `plan` already included "Writing the Plan Well" which was a copy of `writing-plans`. Absorbed `writing-plans` into `plan` with a note at the top.

**4. Debugger Tooling (2 absorbed into systematic-debugging)**
`python-debugpy` (375 lines) and `node-inspect-debugger` (319 lines) are tool-specific debugger setup guides. `systematic-debugging` covers the *methodology* of debugging. Absorbed both as references under `systematic-debugging` with a new "Companion: Debugger Setup References" section. Content preserved as `references/python-debugpy.md` and `references/node-inspect-debugger.md`.

**5. Hermes-Specific Narrow Skills (3 absorbed into hermes-agent)**
`debugging-hermes-tui-commands` (Hermes TUI slash command debugging), `hermes-s6-container-supervision` (Docker s6-overlay supervision), and `webhook-subscriptions` (webhook event triggers) are all Hermes-specific knowledge too narrow to be standalone skills. Absorbed as reference files under `hermes-agent`. Added "Absorbed References" section to hermes-agent SKILL.md.

**6. Kanban Codex Lane (1 absorbed into kanban-orchestrator)**
`kanban-codex-lane` defined the Hermes+Codex dual-lane convention — a narrow extension of Kanban orchestration. Absorbed into `kanban-orchestrator` as a "Sub-Lane: Codex CLI Integration" section.

**7. Stale Built-Ins Pruned (5 with no merge target)**
`heartmula`, `pretext`, `touchdesigner-mcp`, `songwriting-and-ai-music`, and `creative-ideation` were all zero-use, disabled, bundled built-in skills for niche tools with no configured backends. Archived as pure prunings.

### Skills Left Unchanged

- **apple/*** — Already categorized under `apple/`. Category IS the umbrella. No value in further consolidation.
- **software-development/*** — Remaining skills (spike, subagent-driven-development, requesting-code-review, test-driven-development, plan, hermes-agent-skill-authoring) are well-defined, active, and distinct.
- **kanban-orchestrator + kanban-worker** — Complementary pair, correct size.
- **roacle/*** — Active user project with high activity. Not touching.
- **research/***, **media/*** — Distinguishable tools under category organization. Splitting would not improve discoverability.
- **creative/*** — Ascii-art, p5js, architecture-diagram, claude-design, design-md, popular-web-designs, sketch, pixel-art, humanizer, ascii-video, manim-video, comfyui, excalidraw are all distinct creative domains.
- **productivity/***, **gaming/***, **smart-home/*** — Distinct tool integrations.

### Impact

- **Before:** ~92 skills on disk (78 candidate + bundled extras)
- **After:** 82 skills on disk (14 consolidated, 5 pruned)
- **New umbrellas:** `github-workflows`, `baoyu-visual-content`
- **Reinforced umbrellas:** `plan`, `systematic-debugging`, `hermes-agent`, `kanban-orchestrator` (each gained absorbed content + references)
