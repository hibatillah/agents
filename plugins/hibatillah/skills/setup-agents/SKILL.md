---
name: setup-agents
description: Use when a codebase has settled patterns and needs its coding-agent layer set up or refreshed for Claude Code or Codex - AGENTS.md, CLAUDE.md, path-scoped rules, skills, subagents, hooks, shared docs, CodeGraph - or when the project has grown since that layer was written and it has gone stale.
argument-hint: "[optional: agents to target - claude, codex]"
disable-model-invocation: true
---

# setup-agents

Reads a settled codebase and writes the agent layer from what the code actually does: the instructions file (AGENTS.md or CLAUDE.md), path-scoped rules, shared docs, skills, subagents, hooks and CodeGraph. Run it again when the project grows.

**Core principle:** every line written must trace back to evidence in *this* repo, and nothing is written until the user has seen the proposal table and said go.

## The gate: no writes before "go"

Steps 1–4 only read. Step 5 shows the proposal table and ends with exactly:

> Proposal ready. Go?

Then stop. Write nothing (no file, no config, no install) until a message arriving *after* the table says to proceed.

| Rationalization | Reality |
|---|---|
| "The user said they're in a hurry / trust me / just go" | That was said before the table existed. It approves speed, not files they haven't seen. |
| "I'll list questions at the end of my report" | Questions after writing are not consent. The table comes before. |
| "These are only text files, easy to revert" | They also include hooks that run commands, MCP config, installs and moves of the user's own files. Not yours to bet on. |
| "The request was clear enough" | Clear about the goal, not about which rules, skills and hooks. Those come from the scan. |

**Red flags — stop and go back to step 5:** about to create a file before the table was shown · treating a pre-table "just go" as approval · ending the turn with "done, here are some questions".

## 1. Target agents

Target = the agent running this skill, plus every agent the repo already has files for:

| Agent | Detected by |
|---|---|
| Claude Code | `.claude/`, `CLAUDE.md` |
| Codex | `.codex/`, `AGENTS.override.md` |

An argument overrides detection. Only these two agents are supported. The step-5 output names who is targeted and who was left out: "Writing for Claude Code only. Ask if you want the Codex variant too."

## 2. Read what exists

- Agent files: `AGENTS.md`, `CLAUDE.md` (a `<!-- SETUP-AGENTS:START -->` block in either means a re-run, see § Re-runs), `.claude/rules/`, `.claude/agents/`, `.claude/skills/`, `.claude/settings.json`, `.agents/skills/`, `.codex/hooks.json`, `.codex/agents/`, nested `AGENTS.md`.
- Stack facts: manifests and lockfiles (root and nested), lint / format / typecheck / test config and the exact scripts that run them, sub-READMEs, `docs/`.
- CodeGraph: `codegraph --version`, `.codegraph/`, a `codegraph` entry in each target agent's MCP config.
- Installed skills, to avoid writing one that exists and to fill a subagent's Skills cell: `~/.claude/skills/`, `.claude/skills/`, plugin skills, `~/.agents/skills/`, `.agents/skills/`.

**Only this repo is a source.** Don't open the user's other projects to copy their agent layout, and don't name them in anything you write or report. Conventions come from this repo's code. Formats come from `references/agent-formats.md` and the vendors' docs.

## 3. Read the code

If CodeGraph is indexed, explore with it. Otherwise use search and reads, and add CodeGraph setup to the proposal (`references/codegraph.md`). For a repo with several top-level modules, give each module to its own parallel subagent. Collect:

- **Patterns**: a procedure repeated across files, with its count and the example paths.
- **Conventions**: something that holds under certain paths, with the paths it holds in.
- **Guardrails**: something that must happen, or never happen, on every edit: a formatter or linter config, a lockfile, generated files, applied migrations, `.env` files.
- **Shared context**: something more than one rule or subagent would need, like the domain model, the auth flow or the error shape.
- **Code problems**: bugs, missing files, broken scripts. These are reported only (see step 4).

## 4. Sort each finding into exactly one place

| Finding | Goes to | Evidence required |
|---|---|---|
| Project-wide: commands, layout, global conventions | marker block in the instructions file | the script or config it comes from |
| Holds only under certain paths | path-scoped rule | ≥2 files where it already holds |
| Context needed by ≥2 rules, skills or subagents | doc, Diátaxis layout (`references/docs.md`) | the files that link it |
| Passes the procedure test | skill (`references/skills.md`) | count + example paths of the repeated procedure |
| Passes the procedure test and needs isolation | subagent instead of a skill (`references/subagents.md`) | the above + which reason below holds |
| A guardrail the repo already has a command or a no-edit fact for | hook (`references/hooks.md`) | the config, script or generator it comes from |
| Code problem | the "Found in the code" list under the table | — |

**A rule states what the code already does.** If the code doesn't follow a practice, it isn't a convention, however good the practice is. A gap like "GET /:id has no ownership check" goes in the code-problems list, not in a rule, and not in a reviewer subagent.

**Rule or doc.** They differ in who reads them and when they load:

| | Rule | Doc |
|---|---|---|
| Written for | the agent | the developer and the agent |
| Loads | by itself, when a matching path is touched | when a rule, skill, subagent or the docs index points to it |
| Holds | short instructions for those paths | how-to, reference or explanation |

Write rules, skills, subagents and the marker block for an agent, as `references/writing.md` says.

**Procedure test.** All three must hold:
1. **Multi-step**: 2+ steps or 2+ files per run, e.g. route + mount + test + migration.
2. **Repeated**: the procedure appears 2+ times in the code.
3. **Easy to drift**: two sessions doing it by hand would plausibly do it differently.

Each item that only describes how to write one file is a rule. "Run lint, types and tests" is a command in the instructions file, not a skill or a verifier subagent. A generic reviewer is not backed by a repeated procedure, so it's out.

**Skill or subagent.** A skill adds a procedure to whoever is working. A subagent is a separate worker with its own context that returns only its result. The skill is preferred: it normally runs in the main conversation and usually costs fewer total tokens, because a subagent starts fresh and re-reads the files. Answer in order and stop at the first hit:

1. Does the worker need 2+ installed skills preloaded, its own system prompt, or a tool list no built-in agent type has? **Subagent.**
2. Do several runs go at once on separate parts? **Subagent.**
3. Must the run stay out of the main conversation (it reads many files or prints long output nobody needs afterwards), be read-only, or use a set model?
   - No: **skill**.
   - Yes, Claude Code is the only target, and the steps work without the conversation history: **skill with `context: fork`** (`references/skills.md`).
   - Yes, otherwise: **subagent**, because the other agents have no `context: fork`.

The Evidence cell of a subagent or a forked skill names the question that put it there. One procedure gets one of the two, never both.

**Must-use.** A procedure that either breaks something outside its file when skipped (a route that isn't mounted, an index that isn't updated) or happens every time without exception. Its description starts with "MUST be used for every …", and the marker block gets the line `Every <action> MUST use the <name> <skill|subagent> (<path>).`

**Hook or rule.** A rule asks, a hook enforces. A hook is for a check that must run without the agent deciding to. It runs commands on the user's machine, so it never comes from a general best practice.

Where each target's files go:

| Piece | Claude Code | Codex |
|---|---|---|
| Reads as main instructions | `CLAUDE.md`; `AGENTS.md` when there is no `CLAUDE.md` | `AGENTS.md` |
| Path rule | `.claude/rules/<topic>.md`, `paths:` | nested `<dir>/AGENTS.md` |
| Skill | `.claude/skills/<name>/SKILL.md` | `.agents/skills/<name>/SKILL.md` |
| Hook | `.claude/settings.json` + `.claude/hooks/` | `.codex/hooks.json` |
| Subagent | `.claude/agents/<name>.md` | `.codex/agents/<name>.toml` |
| CodeGraph MCP | `.mcp.json` | `.codex/config.toml` |

Field-level formats are in `references/agent-formats.md`, and for skills and hooks in their own reference files. Re-check them against the vendor's docs before writing, and put "unverified" on any row whose format you couldn't confirm.

**Instructions file.** Write to the one the repo already has. Never add the missing one, replace one or move its content.

| The repo has | Write the marker block in |
|---|---|
| only `CLAUDE.md` | `CLAUDE.md` |
| only `AGENTS.md` | `AGENTS.md` |
| both, and `CLAUDE.md` imports `@AGENTS.md` | `AGENTS.md`; the import carries it into `CLAUDE.md`, and a second copy would load twice |
| both, no import | both, the same block, kept in step on re-runs |
| neither | a new `AGENTS.md` |

With only `CLAUDE.md`, Codex gets no main instructions and no nested `AGENTS.md` rules. Say so under **Targets**: a Codex user adds `AGENTS.md`, and the next run writes to it. Claude Code reads `AGENTS.md` without a `CLAUDE.md` only from v2.1.277.

## 5. Show the proposal and stop

Output exactly this shape (more in `references/proposal-table.md`):

1. One table: `Kind | Name / path | Agent(s) | Evidence | Model · effort | Skills | Action`. Every create, update, move, remove and install is one row. **Evidence** is a count plus paths from this repo. Model · effort and Skills are filled only for subagents. A hook row's Name cell gives the event and the exact command.
2. **Targets:** the agents written for, the agents left out with an offer to add them, and any target that doesn't read the instructions file.
3. **Unverified:** each format or model level you couldn't confirm.
4. **Found in the code:** code problems, reported only.
5. `Proposal ready. Go?`

## 6. Write, after go

Write only the files the table listed, so list every file in it, a hook's scripts and shared helpers included. A file you find you need later gets a new row and waits for go.

Write in this order: CodeGraph (install, index, MCP entry per target), docs, the marker block, rules, skills, subagents, hooks. After each file, check that its frontmatter or TOML parses, that its linked paths exist, and that the skills it names are installed. Test each hook as `references/hooks.md` says. If the CodeGraph index couldn't be built, leave the CodeGraph note and the MCP entries out and report them as pending, so no agent is told to use an index that doesn't exist. Report the written paths. Don't commit.

## Marker block

Everything this skill writes into the instructions file goes between `<!-- SETUP-AGENTS:START -->` and `<!-- SETUP-AGENTS:END -->`. Append the block at the end of an existing file, or create the file around it. Never edit a line outside the block. Leave out anything the user's own text already says. The block holds:

- commands, exactly as the repo's scripts define them
- project-wide conventions
- a docs index table, `| Working on… | Read first |`
- must-use skill and subagent lines
- the CodeGraph usage note

Keep it short: it loads on every turn, and Codex reads at most 32 KiB of AGENTS.md by default. Details go in docs.

## Re-runs

A marker block means a re-run. Run steps 1–4 in full again and compare the result with what exists. Each changed piece gets a row:

- **create**: a new pattern or convention.
- **update**: the evidence changed, for example new paths or a renamed script.
- **remove**: the evidence is gone, for example a rule whose `paths` match no files.
- **move**: an existing subagent that now answers "no" to all three skill-or-subagent questions becomes a skill.

Show only the changed rows, then stop at the gate as in step 5. Rewrite only the text inside the marker block and the files this skill created. A file written by hand outside the block gets an update or remove row and is never silently rewritten.

## Common mistakes

| Mistake | Fix |
|---|---|
| Rule for a practice the code doesn't follow | It goes in "Found in the code" |
| Subagent for a procedure that answers "no" to all three questions | Make it a skill |
| Hook added because it is good practice | It needs a config, script or no-edit fact from this repo |
| Reviewer / verifier / test-writer subagent with no repeated procedure behind it | Use a rule or a command in the instructions file |
| Subagent for single-file work (one job file, one migration) | Use a rule |
| Adding `AGENTS.md` beside an existing `CLAUDE.md`, or the reverse | Write in the file the repo has |
| Rewriting the user's instructions file | Only the marker block is yours |
| CodeGraph left as "run `codegraph init` later" with no MCP entry | Write an MCP entry for every target agent |
| Model picked by feel (`inherit`, `fast`, sonnet · medium) | Use the ladder in `references/subagents.md` |
