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

### Generic skills only

For other agents, or to pick individual skills. This installs skills only, not hooks, themes or subagents.

```bash
# Select skills interactively
npx skills add hibatillah/agents
```

## What's inside

| Name | Type | What it does |
| --- | --- | --- |
| `tone` | Skill | Writes in Hibatillah's voice, English or Indonesian |
| `rate` | Skill | Scores and ranks movies, series or dramas you name from IMDb, Letterboxd, MyDramaList and Rotten Tomatoes ratings with one fixed formula, giving a WATCH IT / MAYBE / SKIP IT verdict. Add `personal` to also score them against your taste. Never invents a score. |
| `setup-agents` | Skill | Reads a settled codebase and sets up its agent layer for Claude Code, Codex and Grok Build (formerly Cursor): AGENTS.md, path-scoped rules, shared docs, subagents and CodeGraph, all from the repo's own patterns. Re-run as the project grows (manual only) |
| `add-issues` | Skill | Turns a discussion into tracker issues written as decision-locked specs (manual only) |
| `run-issues` | Skill | Implements tracker issues from spec check to PRs, gated on each issue's acceptance checklist (manual only) |
| `theme` | Skill | Shows or switches the desktop theme (manual only) |
| `docker-cleanup` | Skill | Frees Docker Desktop disk space on Windows (manual) |
| `sticker` | Skill | Designs sticker mockups from a description in six finishes (glossy, holographic, matte, clear, gold foil, glitter) and four cuts (die-cut, kiss-cut, standard shape, sheet), as transparent PNG mockups plus clean versions |
| `dithered-blue` | Theme | Dimmed blue gradient, the default |
| `cobalt` | Theme | Brighter blue with a dark layer |

Themes draw in the Claude desktop app's Code tab only. Switch with `/hibatillah:theme <name>` or `off`.

## Skills from other repositories

The marketplace also lists these skills. Each one is fetched from its upstream repo at a pinned commit, so this repo holds no copy of them. Each installs as its own plugin, and only the listed skill folder is downloaded:

```bash
/plugin install create-readme@hibatillah-agents
```

| Name | Source | License | What it does |
| --- | --- | --- | --- |
| `codegraph-ast-grep` | [stark-ai-de/agent-skills](https://github.com/stark-ai-de/agent-skills) | Apache-2.0 | Sets up, updates or diagnoses CodeGraph and ast-grep for coding agents |
| `create-readme` | [github/awesome-copilot](https://github.com/github/awesome-copilot) | MIT | Creates a README.md for a project |
| `documentation-writer` | [github/awesome-copilot](https://github.com/github/awesome-copilot) | MIT | Writes software documentation using the Diátaxis framework |
| `security-audit` | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) | MIT | Security review and audit of codebases, APIs and services |
| `terms-of-service` | [shawnpang/startup-founder-skills](https://github.com/shawnpang/startup-founder-skills) | MIT | Drafts, reviews or updates terms of service for a SaaS product |
| `privacy-policy` | [phuryn/pm-skills](https://github.com/phuryn/pm-skills) | MIT | Drafts a privacy policy with compliance considerations |
| `subagent-creator` | [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills) | CC-BY-4.0 | Guides creating subagents with isolated context |
| `documentation-and-adrs` | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | MIT | Records architecture decisions (ADRs) and documentation, and checks whether docs have drifted from the code |

The commit each one is pinned to is in `.claude-plugin/marketplace.json`. `npx skills add hibatillah/agents` does not include them; install them from their source repos instead.
