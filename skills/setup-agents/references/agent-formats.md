# Agent file formats

Checked against vendor docs on 2026-12-14. Formats change, so re-check the linked page before writing a file. If a field isn't documented anymore, leave it out and mark the row "unverified".

## Claude Code

Docs: https://code.claude.com/docs/en/sub-agents · https://code.claude.com/docs/en/memory · https://code.claude.com/docs/en/skills

**CLAUDE.md** imports AGENTS.md with a line containing only `@AGENTS.md`. Claude reads AGENTS.md on its own only when no CLAUDE.md exists, so keep the import.

**Rule**: `.claude/rules/<topic>.md`. `paths` is the only frontmatter field. With `paths` set, the rule loads when Claude reads or edits a matching file. Without it, the rule loads at startup, so that content belongs in AGENTS.md instead.

```markdown
---
paths:
  - "src/db/migrations/**"
---

# Migrations
- File name `YYYYMMDD_create_<table>.sql`, sections `-- up` then `-- down`.
- Context: [docs/reference/database.md](../../docs/reference/database.md)
```

**Subagent**: `.claude/agents/<name>.md`

```markdown
---
name: add-resource
description: Adds a new API resource end to end (migration, route, mount in src/server.ts, test). Use when adding a resource under src/api/.
model: sonnet
effort: high
skills:
  - <installed skill that fits>
tools: Read, Edit, Write, Grep, Glob, Bash
---
<prompt, see subagents.md>
```

- `model`: `haiku` · `sonnet` · `opus` · a full model ID · `inherit`.
- `effort`: `low` · `medium` · `high` · `xhigh` · `max`.
- `skills`: preloads the listed installed skills. A skill with `disable-model-invocation: true` can't be preloaded.
- `disallowedTools: Write, Edit` makes the subagent read-only.

**MCP**: `.mcp.json` in the project root. Check it with `claude mcp list`.

```json
{ "mcpServers": { "codegraph": { "command": "codegraph", "args": ["serve", "--mcp"] } } }
```

## Codex

Docs: https://learn.chatgpt.com/docs/agent-configuration/subagents · https://learn.chatgpt.com/docs/config-file/config-reference · https://learn.chatgpt.com/docs/agent-configuration/agents-md. The old developers.openai.com/codex links redirect to these.

**Instructions**: Codex joins every `AGENTS.md` from the repo root down to the folder it starts in, and a deeper file wins. The default size cap is 32 KiB.

**Rule**: Codex has no path-scoped rules. Use a nested `<dir>/AGENTS.md`. It loads only when Codex starts in that folder or below it, so add a note saying so in the proposal row.

**Subagent**: `.codex/agents/<name>.toml`

```toml
name = "add-resource"
description = "Adds a new API resource end to end (migration, route, mount in src/server.ts, test). Use when adding a resource under src/api/."
model = "<mid-level model ID from current Codex docs>"
model_reasoning_effort = "high"
developer_instructions = """
<prompt, see subagents.md>
"""
```

- Required fields: `name`, `description`, `developer_instructions`.
- `model_reasoning_effort` accepts `low` · `medium` · `high` · `xhigh` · `max` · `ultra`. Which ones work depends on the model.
- There is no per-subagent skills field: subagents inherit the parent's skills. In the table, list the matches as advice followed by "(inherits all)".

**MCP**: `.codex/config.toml`, which loads only in trusted projects. Check it with `codex mcp list`.

```toml
[mcp_servers.codegraph]
command = "codegraph"
args = ["serve", "--mcp"]
```

## Cursor

Docs: https://cursor.com/docs. On 2026-12-14 this redirected to docs.grok.com/build/agents-window/, titled "Grok Build", still using `.cursor/` paths. Check where it points now.

**Instructions**: Cursor reads `AGENTS.md` at the root and in subfolders. The more deeply nested file wins.

**Rule**: `.cursor/rules/<topic>.mdc`. Cursor ignores plain `.md` files there.

```markdown
---
description: Database migration conventions
globs: src/db/migrations/**
alwaysApply: false
---
- File name `YYYYMMDD_create_<table>.sql`, sections `-- up` then `-- down`.
```

**Subagent**: Cursor reads `.cursor/agents/` and `.claude/agents/`. When both have the same name, the `.cursor/` file wins. Write `.cursor/agents/<name>.md` only when Claude isn't a target.

```markdown
---
name: add-resource
description: <same as above>
model: <model ID>[effort=high]
readonly: false
---
<prompt>
```

There's no separate effort field: effort goes in brackets after the model ID. `skills` and `tools` aren't documented, so the Skills cell says "not supported".

**MCP**: `.cursor/mcp.json`. Cursor may start servers outside the project, so pass `--path`.

```json
{ "mcpServers": { "codegraph": { "command": "codegraph", "args": ["serve", "--mcp", "--path", "${workspaceFolder}"] } } }
```
