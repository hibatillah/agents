# Board plugin probe findings (2026-12-18)

Method: a scratch plugin with logging hooks, run with `claude -p --plugin-dir`, Claude Code 2.1.154 on Windows 11.

| Question | Result |
| --- | --- |
| Hook payload fields | `session_id`, `cwd`, `hook_event_name` on all events. SessionStart adds `source` (`startup` seen). PostToolUse adds `tool_name`, `tool_input`, `tool_use_id`. Stop adds `stop_hook_active`, `last_assistant_message`. SessionEnd adds `reason` (`other` seen in `-p`). |
| Env in hooks | `CLAUDE_PLUGIN_ROOT`, `CLAUDE_PLUGIN_DATA`, `CLAUDE_PROJECT_DIR`, `CLAUDE_CODE_SESSION_ID` (equals `session_id`). Paths use forward slashes. |
| Skill text substitution | `${CLAUDE_PLUGIN_DATA}`, `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_SESSION_ID}` are all replaced inside SKILL.md. The skills pass them to the helper script as arguments, so the agent's shell env is not needed. |
| SessionStart `additionalContext` reaches the agent | Yes (agent quoted the marker). Whether the user sees it in the UI: cannot confirm headless. |
| `python3` as a hook command | Works on this machine (`~/bin/python3` shim to `uv run --no-project python`). Cloud sessions: cannot confirm. Hook commands use `python3`. |
| PostToolUse tool names | `Bash` confirmed. `Write` did not fire because the write was denied. Other names (Edit, Write, MultiEdit, NotebookEdit, Agent, Task) not confirmed; the matcher keeps the spec list, since an unknown alternative in a regex matcher is harmless. |
| `/clear` changes `session_id` | Cannot confirm headless (needs an interactive session). The hooks never rely on it: SessionStart lists markers and asks when none matches the current `session_id`. |
| Vercel MCP signed in locally | `list_teams` works, but board reads (`list_board_channels`, `list_board_tasks`) returned 403 "You don't have permission to list the messageboard" in this session. The CLI (`vercel board ...`, same login) reads and writes the board fine. So manual skill tests through MCP are blocked until that is fixed; board tools need `teamId` (from `.vercel/project.json` `orgId`, else `list_teams`). |
| CLI release command | Verified on a throwaway task: `vercel board tasks release <task_id> --as claude --json` works with the MCP-style id (`msg_<uuid>_1`), needs no epoch or token, and returns the task to `ready`. `claim --lease 1h` worked. Cancel with `vercel board tasks cancel <id> <reason>`. |
| CLI lease limit | `vercel board tasks claim --lease` accepts 30s to 1h, consistent with the 3600 s lease. |
