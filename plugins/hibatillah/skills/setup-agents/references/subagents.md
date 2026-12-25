# Subagents

Only findings that pass the procedure test in SKILL.md step 4 and are sent to a subagent by the skill-or-subagent questions there become subagents; the rest are skills (`skills.md`). Each one owns one repeated procedure in this repo.

## Name and description

- The name is kebab-case, named after the job (`add-resource`, `add-job`), and identical across agent formats.
- The description is what the main agent uses to decide when to delegate. Say what the subagent does in the repo's own terms, then when to use it, tied to paths or actions: "Adds a new API resource end to end (migration, route, mount in src/server.ts, test). Use when adding a resource under src/api/."
- A must-use subagent's description starts with "MUST be used for every …".

## Prompt contents, in this order

1. One line naming the job.
2. **Read first:** the docs it needs, plus one existing example file from the repo.
3. **Steps:** the procedure as the repo does it, with the real paths and scripts.
4. **Done means:** observable checks, such as "router is mounted in src/server.ts" or "`pnpm test` passes".
5. **Report:** the files changed, the commands run with their results, and anything it couldn't do.

Link shared context from a doc rather than pasting it. That way several subagents read one source.

## Model and effort ladder

Start at step 2. Go up a step only when the job needs judgment across modules. Go down only when the work is purely mechanical. Never go below step 1 or above step 4.

| Step | Claude | Fits |
|---|---|---|
| 1 | `haiku` · `medium` | mechanical: lint/format fixes, renames, index updates |
| 2 | `sonnet` · `high` | code that follows an established multi-file pattern |
| 3 | `opus` · `low` | changes that need judgment across modules |
| 4 | `opus` · `medium` | hard reasoning, such as debugging across services |

For Codex, map each step to the same level (small, mid or top) using its current model list, looked up in its docs at run time. Don't hard-code names. If the docs don't say which model sits at which level, write "level unverified" in the row.

## Skills

Match the subagent's job against the descriptions of the installed skills (locations in SKILL.md step 2). List only skills that clearly fit.

- Claude: list them under `skills:`. Leave out skills that have `disable-model-invocation: true`.
- Codex: show the matches followed by "(inherits all)".
- If none fit, write "none installed, search?". The user decides whether to search or skip.

Never name a skill that isn't installed.
