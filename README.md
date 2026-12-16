# Agents

Agent skills and tooling by [hibatillah](https://github.com/hibatillah). Skills and desktop themes are available now; subagents will follow.

## Install

### Claude Code (CLI)

Installs everything in this repo as one plugin, including future subagents and hooks. Updates come with one command.

```bash
/plugin marketplace add hibatillah/agents
/plugin install hibatillah@hibatillah-agents
```

### Claude desktop app (Code tab)

1. Open the **Plugins** page.
2. Click **Add marketplace** and choose **From repository**.
3. Paste the repository URL, `https://github.com/hibatillah/agents`, then click **Add**.

### Skills only

For other agents, or to pick individual skills. This installs skills only, not hooks, themes or subagents.

```bash
# Select skills interactively
npx skills add hibatillah/agents
```

## What's inside

| Name | Type | What it does |
| --- | --- | --- |
| [`tone`](skills/tone/SKILL.md) | Skill | Writes in Hibatillah's voice, English or Indonesian |
| [`rate`](skills/rate/SKILL.md) | Skill | Scores and ranks movies, series or dramas you name from IMDb, Letterboxd, MyDramaList and Rotten Tomatoes ratings with one fixed formula, giving a WATCH IT / MAYBE / SKIP IT verdict. Add `personal` to also score them against your taste. Never invents a score. |
| [`setup-agents`](skills/setup-agents/SKILL.md) | Skill | Reads a settled codebase and sets up its agent layer for Claude Code, Codex and Grok Build (formerly Cursor): AGENTS.md, path-scoped rules, shared docs, subagents and CodeGraph, all from the repo's own patterns. Re-run as the project grows (manual only) |
| [`add-issues`](skills/add-issues/SKILL.md) | Skill | Turns a discussion into tracker issues written as decision-locked specs (manual only) |
| [`run-issues`](skills/run-issues/SKILL.md) | Skill | Implements tracker issues from spec check to PRs, gated on each issue's acceptance checklist (manual only) |
| [`theme`](skills/theme/SKILL.md) | Skill | Shows or switches the desktop theme (manual only) |
| [`docker-cleanup`](skills/docker-cleanup/SKILL.md) | Skill | Frees Docker Desktop disk space on Windows (manual) |
| [`sticker-mockup`](skills/sticker-mockup/README.md) | Skill | Designs sticker mockups from a description in six finishes (glossy, holographic, matte, clear, gold foil, glitter) and four cuts (die-cut, kiss-cut, standard shape, sheet), as transparent PNG mockups plus clean versions |
| `dithered-blue` | Theme | Dimmed blue gradient, the default |
| `cobalt` | Theme | Brighter blue with a dark layer |

Themes draw in the Claude desktop app's Code tab only. Switch with `/hibatillah:theme <name>` or `off`.
