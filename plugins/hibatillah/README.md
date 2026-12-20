# hibatillah

A mix of skills I use day to day, plus desktop themes.

## Install

```bash
/plugin marketplace add hibatillah/agents
/plugin install hibatillah@hibatillah-agents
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

## Third-party skills

The plugin also loads skills copied unmodified from other authors, each under its upstream license. Full license texts and copyright lines are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

| Skill | License | Source |
| --- | --- | --- |
| `codegraph-ast-grep` | Apache-2.0 | [stark-ai-de/agent-skills](https://github.com/stark-ai-de/agent-skills) |
| `create-readme` | MIT | [github/awesome-copilot](https://github.com/github/awesome-copilot) |
| `documentation-writer` | MIT | [github/awesome-copilot](https://github.com/github/awesome-copilot) |
| `documentation-and-adrs` | MIT | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) |
| `privacy-policy` | MIT | [phuryn/pm-skills](https://github.com/phuryn/pm-skills) |
| `security-audit` | MIT | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) |
| `subagent-creator` | CC-BY-4.0 | [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills) |
| `terms-of-service` | MIT | [shawnpang/startup-founder-skills](https://github.com/shawnpang/startup-founder-skills) |

Maintainers: `third-party-sources.json` is the source list, and `python3 scripts/check_third_party.py` checks that every entry has a section in the notices file.
