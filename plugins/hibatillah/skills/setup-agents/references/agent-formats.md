# Agent file formats

Checked against vendor docs on 2026-12-14. Skill and hook formats are in `skills.md` and `hooks.md`. Formats change, so re-check the linked page before writing a file. If a field isn't documented anymore, leave it out and mark the row "unverified".

## Claude Code

Docs: https://code.claude.com/docs/en/sub-agents · https://code.claude.com/docs/en/memory · https://code.claude.com/docs/en/skills

**Instructions**: Claude reads `AGENTS.md` on its own only when no `CLAUDE.md` or `CLAUDE.local.md` is in the working directory or above (v2.1.277 or later). When both files are used, `CLAUDE.md` imports it with a line containing only `@AGENTS.md`.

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
