# Proposal output (step 5)

The output is five parts, in this order.

**1. Table**

| Kind | Name / path | Agent(s) | Evidence | Model · effort | Skills | Action |
|---|---|---|---|---|---|---|
| CodeGraph | `@colbymchenry/codegraph` | — | `codegraph` not on PATH | — | — | install |
| CodeGraph | index `.codegraph/` | — | not indexed | — | — | create |
| CodeGraph | `.mcp.json` entry | Claude | no entry | — | — | create |
| Instructions | marker block in `AGENTS.md` | all | scripts in `package.json`; 3 global conventions | — | — | create |
| Instructions | `CLAUDE.md`: add `@AGENTS.md` | Claude | both files exist, no import | — | — | update |
| Rule | `.claude/rules/migrations.md` (`src/db/migrations/**`) | Claude | 4/4 migrations: `YYYYMMDD_create_<t>.sql`, `-- up`/`-- down` | — | — | create |
| Rule | `src/db/migrations/AGENTS.md` | Codex | same; loads only when Codex starts in that folder | — | — | create |
| Doc | `docs/reference/api-routes.md` | all | linked by rule `api-routes` + skill `add-resource` | — | — | create |
| Skill | `.claude/skills/add-resource/` | Claude | 4 resources repeat migration + route + mount + test (`src/api/users.ts`, `src/api/orders.ts`, …) | — | — | create |
| Subagent | `audit-handlers` | Claude | read-only; 3 modules repeat the same handler check; question 2: parallel | sonnet · high | none installed, search? | create |
| Hook | `PostToolUse` `Edit\|Write`: `node .claude/hooks/format.mjs` | Claude | `.prettierrc`; `format` script in `package.json` | — | — | create |
| Rule | `.claude/rules/graphql.md` | Claude | `src/graphql/**` matches no files | — | — | remove |

**2. Targets:** "Writing for Claude. Left out: Codex. Ask if you want it." Add any target that doesn't read the instructions file.

**3. Unverified:** one line per format, field or model level that couldn't be confirmed. Write "none" if there aren't any.

**4. Found in the code:** bugs and gaps, reported only, never turned into rules. Example: "`GET /:id` routes don't check ownership."

**5.** `Proposal ready. Go?`

Column rules:

- **Evidence** is a count and paths from this repo, never a general benefit.
- **Model · effort** and **Skills** are filled only for subagents.
- **Action** is one of: `install`, `create`, `update`, `move`, `remove`.
- On a re-run, show only the rows that change.
