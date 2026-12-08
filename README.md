# Agents

Agent skills and tooling by [hibatillah](https://github.com/hibatillah). Skills, commands and desktop themes are available now; subagents will follow.

## Install

### Claude Code plugin (recommended)

Installs everything in this repo as one plugin, including future subagents and hooks. Updates come with one command.

```bash
/plugin marketplace add hibatillah/agents
/plugin install hibatillah@hibatillah-agents

# Update later
/plugin marketplace update hibatillah-agents
/reload-plugins
```

### Generic skills only

For other agents, or to pick individual skills. This installs skills only, not commands or subagents.

```bash
# Select skills interactively
npx skills add hibatillah/agents
```

## Available skills

| Skill        | What it's for                                                                                                                                                                                                                         |
| ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `tone`       | Write and rewrite prose in Hibatillah's voice, in English by default or Indonesian on request. Keeps the facts, and adds no motives, results, or promises that were not given.                                                       |
| `add-issues` | Turn a discussion into tracker issues written as decision-locked specs (decisions with rejected alternatives, anchors, contracts, acceptance checklist). Needs a tracker the project uses, such as an MCP connector or a CLI.        |
| `run-issues` | Fetch tracker issues, check each spec against current code, group them into PR batches, confirm the plan once, then implement every batch to its PR, gated on each issue's acceptance checklist. Needs a tracker and a git host CLI. |

## Available commands

| Command                      | What it's for                                                                                                                       |
| ---------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| `/hibatillah:theme`          | Show or switch the desktop theme: `/hibatillah:theme cobalt`, `off`, or no argument to list. Saves the choice for new sessions. |
| `/hibatillah:docker-cleanup` | Windows only. Prune Docker build cache, then compact the Docker Desktop (WSL2) VHDX so freed disk space returns to Windows. |

## Available themes

Themes draw in the Claude desktop app's Code tab only; the terminal draws none. One theme is active at a time.

| Theme           | What it's for                                                                                                                  |
| --------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| `dithered-blue` | A dimmed blue gradient behind the conversation, with thin-bordered bubbles for your messages and tool calls. The default.      |
| `cobalt`        | The same treatment on a more saturated blue image, with an 80% dark layer so its pale corner never reads as white.             |

Pick the theme for new sessions in the plugin's `theme` setting (a picker, with `off` to turn themes off). Switch the current session with a command, which also saves the choice to that setting:

```bash
/hibatillah:theme cobalt
/hibatillah:theme off
/hibatillah:theme
```

The last form lists the available themes and the current one. To add a theme, add an entry to `hooks/themes.ts` and its name to `userConfig.theme.options` in `plugin.json`.

## Structure

```text
.claude-plugin/
├── plugin.json        plugin manifest
└── marketplace.json   marketplace listing
commands/
├── docker-cleanup.md  /hibatillah:docker-cleanup
└── theme.md           /hibatillah:theme, answered by hooks/theme.tsx
hooks/
├── hooks.json         hooks module list
├── theme.tsx          theme setting, /hibatillah:theme command, backdrop drawing
├── themes.ts          the themes: names, look, backdrop SVG
└── theme.test.tsx     tests for the theme command
scripts/
└── docker-reclaim.ps1 VHDX compact helper, called by docker-cleanup
skills/add-issues/
└── SKILL.md           spec template, sizing gate, publish to the project's tracker
skills/run-issues/
├── SKILL.md           fetch, group, confirm, implement, tick acceptance, open PRs
└── stacked-prs.md     GitHub stack registration, read only for stacked batches
skills/tone/
├── SKILL.md         scope, language choice, rules shared by both languages
├── en.md            English rules
├── id.md            Indonesian rules
├── examples.md      English patterns, neutral templates, corrections log
├── examples-id.md   Indonesian patterns, neutral templates, corrections log
└── check-voice.py   mechanical checker for both languages
```
