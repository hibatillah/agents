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
| [`copywriting`](skills/copywriting/SKILL.md) | Skill | Writes and rewrites sales pages, product and service copy, headlines and UI text in the reader's language. Picks the formula from the reader's awareness level, keeps every claim and price anchor honest, and applies anti-slop rules |
| [`council`](skills/council/SKILL.md) | Skill | Pressure-tests a real decision with five advisors who answer alone, review each other anonymously, revise, and are summarized with Borda scores and the dissent kept visible |
| [`huh`](skills/huh/SKILL.md) | Skill | Restates the last message in plain language with no jargon (manual only) |
| [`rate`](skills/rate/SKILL.md) | Skill | Scores and ranks movies, series or dramas you name from IMDb, Letterboxd, MyDramaList and Rotten Tomatoes ratings with one fixed formula, giving a WATCH IT / MAYBE / SKIP IT verdict. Add `personal` to also score them against your taste. Never invents a score. |
| [`journal-research`](skills/journal-research/SKILL.md) | Skill | Checks a guess, number or claim against Scopus Q1-Q2 and SINTA 1-3 journals and returns a verdict that separates what is proven directly, what is borrowed from another setting and what nobody has shown |
| [`premortem`](skills/premortem/SKILL.md) | Skill | Treats a project as already failed, before building or before production, collects your reasons first, then ties each reason to evidence and ranks it Stop, Soon or Accept |
| [`vet-repo`](skills/vet-repo/SKILL.md) | Skill | Checks whether someone else's repository does harm before you install or use it: reads it first, runs it only in an isolated sandbox when something stays unexplained, and reports `signs of harm`, `no signs found` or `can't judge`, never `safe` |
| [`setup-agents`](skills/setup-agents/SKILL.md) | Skill | Reads a settled codebase and sets up its agent layer for Claude Code and Codex: AGENTS.md or CLAUDE.md, path-scoped rules, shared docs, skills (preferred over subagents), hooks and CodeGraph, all from the repo's own patterns. Re-run as the project grows (manual only) |
| [`add-issues`](skills/add-issues/SKILL.md) | Skill | Turns a discussion into tracker issues written as decision-locked specs (manual only) |
| [`run-issues`](skills/run-issues/SKILL.md) | Skill | Implements tracker issues from spec check to PRs, gated on each issue's acceptance checklist (manual only) |
| [`theme`](skills/theme/SKILL.md) | Skill | Shows or switches the desktop theme (manual only) |
| [`docker-cleanup`](skills/docker-cleanup/SKILL.md) | Skill | Frees Docker Desktop disk space on Windows (manual) |
| [`sticker-mockup`](skills/sticker-mockup/README.md) | Skill | Designs sticker mockups from a description in six finishes (glossy, holographic, matte, clear, gold foil, glitter) and four cuts (die-cut, kiss-cut, standard shape, sheet), as transparent PNG mockups plus clean versions |
| `dithered-blue` | Theme | Dimmed blue gradient, the default |
| `cobalt` | Theme | Brighter blue with a dark layer |

Themes draw in the Claude desktop app's Code tab only. Switch with `/hibatillah:theme <name>` or `off`.

## Third-party skills

The plugin also loads skills copied from other authors, each under its upstream license. Each skill's license text and copyright line are in the `LICENSE` file in its own folder under `external_skills/`.

| Skill | License | Source |
| --- | --- | --- |
| `anatomy` | MIT | [wheresryan22/anatomy](https://github.com/wheresryan22/anatomy) |
| `codegraph-ast-grep` | Apache-2.0 | [stark-ai-de/agent-skills](https://github.com/stark-ai-de/agent-skills) |
| `create-readme` | MIT | [github/awesome-copilot](https://github.com/github/awesome-copilot) |
| `design-md` | Apache-2.0 | [google-labs-code/stitch-skills](https://github.com/google-labs-code/stitch-skills) |
| `documentation-and-adrs` | MIT | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) |
| `documentation-writer` | MIT | [github/awesome-copilot](https://github.com/github/awesome-copilot) |
| `find-skills` | MIT | [vercel-labs/skills](https://github.com/vercel-labs/skills) |
| `isometric-technical-drawing` | MIT | [Smintfy/skills](https://github.com/Smintfy/skills) |
| `privacy-policy` | MIT | [phuryn/pm-skills](https://github.com/phuryn/pm-skills) |
| `security-audit` | MIT | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) |
| `subagent-creator` | CC-BY-4.0 | [tech-leads-club/agent-skills](https://github.com/tech-leads-club/agent-skills) |
| `teardown` | MIT | [jakubkrehel/skills](https://github.com/jakubkrehel/skills) (removed upstream; last version from history) |
| `terms-of-service` | MIT | [shawnpang/startup-founder-skills](https://github.com/shawnpang/startup-founder-skills) |
| `ui-wireframe-reveal` | MIT | [willdphan/willphan-skills](https://github.com/willdphan/willphan-skills) (adds `disable-model-invocation: true`) |

Maintainers: `third-party-sources.json` is the source list, and `uv run scripts/check_third_party.py` checks that every entry matches an `external_skills/` folder with a `SKILL.md`, a `LICENSE` of the declared license and a `SOURCE.md` naming that license and source, and the reverse.
