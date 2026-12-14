# Shared docs (Diátaxis)

A doc holds context that at least two rules or subagents need. It is written once and linked from each of them. Write only the docs the findings call for, not a whole docs site.

| Folder | Diátaxis kind | Reader is… | Typical content |
|---|---|---|---|
| `docs/how-to/` | How-to | doing a task | "Add a resource": the steps, as this repo does them |
| `docs/reference/` | Reference | looking something up | route shape, error format, env vars, migration conventions |
| `docs/explanation/` | Explanation | trying to understand why | domain model, auth flow, why the modules are split this way |
| `docs/tutorials/` | Tutorial | learning from scratch | agents rarely need this; skip it unless it already exists |

- Each doc is one kind. If a finding has both steps and background, write two docs and link them.
- Create only the folders that get a doc. If `docs/` already uses another layout, follow that layout and note it in the proposal.
- Each doc is one topic, named after it (`docs/reference/api-routes.md`). Use real paths and commands, check every snippet against the repo, and keep it short, because agents read the whole file.
- Don't copy a good sub-README. Link it from the docs index instead.
- Every doc gets a row in the AGENTS.md docs index (`| Working on… | Read first |`), and each rule or subagent that needs it links to it by relative path.
- On a re-run, remove any doc nothing links to and fix any link to a missing doc.
