# Hooks

A hook runs a command at a fixed point, whether or not the agent thinks of it. Propose one only when this repo already has the command or the no-edit fact behind it. Checked against vendor docs on 2026-12-25. Re-check before writing.

Docs: https://code.claude.com/docs/en/hooks · https://learn.chatgpt.com/docs/hooks

## What qualifies

| Seen in the repo | Hook |
|---|---|
| Formatter or lint-fix config and script | after an edit, run it on the changed file |
| Lockfile, generated files, applied migrations | before an edit, block it and name the command that regenerates the file |
| `.env` in `.gitignore` or a `.env.example` | before an edit, block changes to `.env` |
| A type check or test command that finishes in seconds for one file | after an edit, run it |

A slow check stays a command in AGENTS.md. A hook on every edit must be fast.

## Script

Write it in the language of the repo's stack and add no dependency for it. It reads one JSON object from stdin. Exit 0 allows. Exit 2 blocks, with the reason on stderr; exit 1 does **not** block. A post-edit hook can't undo the edit. No secrets in the script or the config.

Put the script in `.claude/hooks/` when Claude Code is a target, otherwise in `.codex/hooks/`, and point both configs at the one copy. When the tool the hook runs isn't installed, the script says so on stderr and exits 1: a silent exit 0 looks like a passed check.

## Config per target

Merge into an existing file; never replace it.

**Claude Code** (`.claude/settings.json`). The edited path is `tool_input.file_path`.

```json
{ "hooks": { "PostToolUse": [ { "matcher": "Edit|Write", "hooks": [
  { "type": "command", "command": "node", "args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/format.mjs"] } ] } ] } }
```

**Codex** (`.codex/hooks.json`, trusted projects only). Same shape, with `"command"` as one string; resolve the script from `$(git rev-parse --show-toplevel)`. `Edit|Write` matches `apply_patch`, which documents no `file_path`: the patch appears to be in `tool_input.command`, so take paths from the patch text and mark the row "unverified". The user must approve each new or changed hook in `/hooks`.

A blocking hook fails closed when it finds no path.

## Test

After writing, pipe a sample input of each target's shape into the script: one call it must allow and one it must block or act on. Report both results. A live run in an agent you can't start is "written but not verified", and the report names the trust step the user still has to do.
