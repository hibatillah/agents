# Skills

A finding becomes a skill when it passes the procedure test and the skill-or-subagent questions in SKILL.md step 4 send it here. Checked against vendor docs on 2026-12-25. Re-check before writing.

Docs: https://code.claude.com/docs/en/skills · https://learn.chatgpt.com/docs/build-skills

## Format

One folder per skill, named like the skill, with a `SKILL.md`. `name` and `description` work in both agents, so write only those unless a row below applies.

```markdown
---
name: add-resource
description: Use when adding a resource under src/api/ (migration, route, mount in src/server.ts, test).
---
<body>
```

The description says when to use it, tied to paths or actions. The body holds the same parts as a subagent prompt in `subagents.md`: job, read first, steps, done means, report.

## Invocation

A procedure with side effects outside the working tree (deploy, publish, release, a migration on a shared database) is started by the user only:

| Agent | How |
|---|---|
| Claude Code | `disable-model-invocation: true` |
| Codex | `agents/openai.yaml` in the skill folder: `policy:` with `allow_implicit_invocation: false` |

Such a skill can't be must-use or preloaded into a subagent.

## Claude-only fields

Leave these out unless the procedure needs one, and say why in the row.

- `model`: applies when the user types `/name`. When Claude starts the skill, the session keeps its model, unless `context: fork` is set. A procedure that needs a set model is a subagent.
- `effort`, `hooks`.
- `context: fork`: runs the skill in a subagent that doesn't see the conversation and returns only its result. `agent:` picks the agent type, which sets model, tools and permissions (`Explore` for read-only work). It runs in the background unless `background: false`, with a narrower tool set. The body must be a task with steps, not background knowledge. Other agents have no such field.

## Both targets

Write the same folder to `.claude/skills/` and `.agents/skills/`, and keep the two in step on re-runs.

## Signals to check

Places where a repeated procedure often hides. Each still needs to pass the procedure test.

| Seen in the repo | Possible skill |
|---|---|
| Migration folder | create a migration |
| Test files with a shared setup | add a test |
| Component folders with the same file set | add a component |
| Changelog or release script | prepare a release (user only) |
