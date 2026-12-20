---
name: setup-agents
description: Use when a codebase has settled patterns and needs its coding-agent layer set up or refreshed for Claude Code, Codex or Grok Build (formerly Cursor) - AGENTS.md, CLAUDE.md, path-scoped rules, subagents, shared docs, CodeGraph - or when the project has grown since that layer was written and it has gone stale.
argument-hint: "[optional: agents to target - claude, codex, grok, grok-cli]"
disable-model-invocation: true
---

# setup-agents

Reads a settled codebase and writes the agent layer from what the code actually does: AGENTS.md, a CLAUDE.md pointer, path-scoped rules, shared docs, subagents and CodeGraph. Run it again when the project grows.

**Core principle:** every line written must trace back to evidence in *this* repo, and nothing is written until the user has seen the proposal table and said go.

## The gate: no writes before "go"

Steps 1–4 only read. Step 5 shows the proposal table and ends with exactly:

> Proposal ready. Go?

Then stop. Write nothing (no file, no config, no install) until a message arriving *after* the table says to proceed.

| Rationalization | Reality |
|---|---|
| "The user said they're in a hurry / trust me / just go" | That was said before the table existed. It approves speed, not files they haven't seen. |
| "I'll list questions at the end of my report" | Questions after writing are not consent. The table comes before. |
| "These are only text files, easy to revert" | They also include MCP config, installs and moves of the user's own files. Not yours to bet on. |
| "The request was clear enough" | Clear about the goal, not about which rules and subagents. Those come from the scan. |

**Red flags — stop and go back to step 5:** about to create a file before the table was shown · treating a pre-table "just go" as approval · ending the turn with "done, here are some questions".

## 1. Target agents

Target = the agent running this skill, plus every agent the repo already has files for:

| Agent | Detected by |
|---|---|
| Claude Code | `.claude/`, `CLAUDE.md` |
| Codex | `.codex/`, `AGENTS.override.md` |
| Grok Build desktop (Agents Window, formerly Cursor) | `.cursor/`, `.cursorrules` |
| Grok Build terminal (`grok` CLI) | `.grok/` |

Grok Build ships as two apps that read different paths, and both use `.cursor/`, so `.cursor/` alone means the desktop app. Add the terminal app only when `.grok/` exists or the argument names `grok-cli`.

An argument overrides detection. Only these agents are supported. The step-5 output names who is targeted and who was left out: "Writing for Grok Build desktop only. Ask if you want the Claude, Codex or Grok terminal variants too."

## 2. Read what exists

- Agent files: `AGENTS.md` (does it have a `<!-- SETUP-AGENTS:START -->` block? then this is a re-run, see § Re-runs), `CLAUDE.md`, `.claude/rules/`, `.claude/agents/`, `.cursor/rules/`, `.cursor/agents/`, `.grok/rules/`, `.grok/agents/`, `.codex/agents/`, nested `AGENTS.md`.
- Stack facts: manifests and lockfiles (root and nested), lint / format / typecheck / test config and the exact scripts that run them, sub-READMEs, `docs/`.
- CodeGraph: `codegraph --version`, `.codegraph/`, a `codegraph` entry in each target agent's MCP config.
- Installed skills, for subagents: `~/.claude/skills/`, `.claude/skills/`, plugin skills, `~/.agents/skills/`, `.agents/skills/`, `.cursor/skills/`, `.grok/skills/`, `~/.grok/skills/`.

**Only this repo is a source.** Don't open the user's other projects to copy their agent layout, and don't name them in anything you write or report. Conventions come from this repo's code. Formats come from `references/agent-formats.md` and the vendors' docs.

## 3. Read the code

If CodeGraph is indexed, explore with it. Otherwise use search and reads, and add CodeGraph setup to the proposal (`references/codegraph.md`). For a repo with several top-level modules, give each module to its own parallel subagent. Collect:

- **Patterns**: a procedure repeated across files, with its count and the example paths.
- **Conventions**: something that holds under certain paths, with the paths it holds in.
- **Shared context**: something more than one rule or subagent would need, like the domain model, the auth flow or the error shape.
- **Code problems**: bugs, missing files, broken scripts. These are reported only (see step 4).

## 4. Sort each finding into exactly one place

| Finding | Goes to | Evidence required |
|---|---|---|
| Project-wide: commands, layout, global conventions | `AGENTS.md` marker block | the script or config it comes from |
| Holds only under certain paths | path-scoped rule | ≥2 files where it already holds |
| Context needed by ≥2 rules or subagents | doc, Diátaxis layout (`references/docs.md`) | the rules or subagents that link it |
| Passes the subagent test | subagent (`references/subagents.md`) | count + example paths of the repeated procedure |
| Code problem | the "Found in the code" list under the table | — |

**A rule states what the code already does.** If the code doesn't follow a practice, it isn't a convention, however good the practice is. A gap like "GET /:id has no ownership check" goes in the code-problems list, not in a rule, and not in a reviewer subagent.

**Subagent test.** All three must hold:
1. **Multi-step**: 2+ steps or 2+ files per run, e.g. route + mount + test + migration.
2. **Repeated**: the procedure appears 2+ times in the code.
3. **Easy to drift**: two sessions doing it by hand would plausibly do it differently.

Each item that only describes how to write one file is a rule. "Run lint, types and tests" is a command in AGENTS.md, not a verifier subagent. A generic reviewer is not backed by a repeated procedure, so it's out.

**Must-use subagent.** It passes the test and either breaks something outside its file when skipped (a route that isn't mounted, an index that isn't updated) or happens every time without exception. Its description starts with "MUST be used for every …", and AGENTS.md gets the line `Every <action> MUST go through the <name> subagent (<path>).`

Where each target's files go:

| Piece | Claude Code | Codex | Grok Build desktop | Grok Build terminal |
|---|---|---|---|---|
| Main instructions | `AGENTS.md` + `CLAUDE.md` = `@AGENTS.md` | `AGENTS.md` | `AGENTS.md` | `AGENTS.md` |
| Path rule | `.claude/rules/<topic>.md`, `paths:` | nested `<dir>/AGENTS.md` | `.cursor/rules/<topic>.mdc`, `globs:` | `.grok/rules/<topic>.md`; skip when Claude is a target (it also reads `.claude/rules/*.md`) |
| Subagent | `.claude/agents/<name>.md` | `.codex/agents/<name>.toml` | `.cursor/agents/<name>.md`, only when Claude isn't a target (desktop also reads `.claude/agents/`) | `.grok/agents/<name>.md`, always (it reads no other agents folder) |
| CodeGraph MCP | `.mcp.json` | `.codex/config.toml` | `.cursor/mcp.json` | same `.cursor/mcp.json` (read for compatibility) |

The desktop app ignores `.md` in `.cursor/rules/`, and the terminal app ignores `.mdc`, so a project targeting both gets the rule in both forms with the same content.

Field-level formats are in `references/agent-formats.md`. Re-check them against the vendor's docs before writing, and put "unverified" on any row whose format you couldn't confirm.

**AGENTS.md holds the shared instructions, even when only Claude is targeted.** CLAUDE.md becomes `@AGENTS.md` plus any lines that apply to Claude alone. If CLAUDE.md already has shared content, moving it into AGENTS.md is a proposal row.

**Grok Build desktop subagents with Claude added later.** If `.cursor/agents/` exists and Claude becomes a target, propose moving each file to `.claude/agents/` so only one copy exists. The `.cursor/` copy wins on a name clash, so two copies drift apart. Grok Build's docs don't confirm that it reads Claude's `model` alias and `effort` field, so the row says so and the user can keep the `.cursor/` copy. `.grok/agents/` copies for the terminal app stay, since that app reads nothing else; keep their content in step with the other copy.

## 5. Show the proposal and stop

Output exactly this shape (more in `references/proposal-table.md`):

1. One table: `Kind | Name / path | Agent(s) | Evidence | Model · effort | Skills | Action`. Every create, update, move, remove and install is one row. **Evidence** is a count plus paths from this repo. Model · effort and Skills are filled only for subagents.
2. **Targets:** the agents written for, and the agents left out with an offer to add them.
3. **Unverified:** each format or model level you couldn't confirm.
4. **Found in the code:** code problems, reported only.
5. `Proposal ready. Go?`

## 6. Write, after go

Write in this order: CodeGraph (install, index, MCP entry per target), docs, the AGENTS.md block, CLAUDE.md, rules, subagents. After each file, check that its frontmatter or TOML parses, that its linked paths exist, and that the skills it names are installed. If the CodeGraph index couldn't be built, leave the CodeGraph note and the MCP entries out and report them as pending, so no agent is told to use an index that doesn't exist. Report the written paths. Don't commit.

## AGENTS.md marker block

Everything this skill writes into AGENTS.md goes between `<!-- SETUP-AGENTS:START -->` and `<!-- SETUP-AGENTS:END -->`. Append the block at the end of an existing file, or create the file around it. Never edit a line outside the block. Leave out anything the user's own text already says. The block holds:

- commands, exactly as the repo's scripts define them
- project-wide conventions
- a docs index table, `| Working on… | Read first |`
- must-use subagent lines
- the CodeGraph usage note

Keep it short: Codex reads at most 32 KiB of AGENTS.md by default, so details go in docs.

## Re-runs

A marker block means a re-run. Run steps 1–4 in full again and compare the result with what exists. Each changed piece gets a row:

- **create**: a new pattern or convention.
- **update**: the evidence changed, for example new paths or a renamed script.
- **remove**: the evidence is gone, for example a rule whose `paths` match no files.

Show only the changed rows, then stop at the gate as in step 5. Rewrite only the text inside the marker block and the files this skill created. A file written by hand outside the block gets an update or remove row and is never silently rewritten.

## Common mistakes

| Mistake | Fix |
|---|---|
| Rule for a practice the code doesn't follow | It goes in "Found in the code" |
| Reviewer / verifier / test-writer subagent with no repeated procedure behind it | Use a rule or an AGENTS.md command |
| Subagent for single-file work (one job file, one migration) | Use a rule |
| Everything written into CLAUDE.md | Put it in AGENTS.md; CLAUDE.md = `@AGENTS.md` |
| Rewriting the user's AGENTS.md | Only the marker block is yours |
| CodeGraph left as "run `codegraph init` later" with no MCP entry | Write an MCP entry for every target agent |
| Model picked by feel (`inherit`, `fast`, sonnet · medium) | Use the ladder in `references/subagents.md` |
