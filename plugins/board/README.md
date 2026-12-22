# board

Task tracking on Vercel Board for coding agents. The agent picks one task, claims it, asks before it starts, and finishes it cleanly. Hooks keep the claim alive and hand it back when the session ends.

## Install

```bash
/plugin marketplace add hibatillah/agents
/plugin install board@hibatillah-agents
```

## Requirements

- The Vercel MCP server (`https://mcp.vercel.com`), which `board` declares in its own `.mcp.json` so the connector shows on the plugin's Connectors tab. It must be signed in; the skills call the board tools as the agent profile `claude`.
- Vercel CLI logged in. The `SessionEnd` hook releases claims with `vercel board tasks release`, since hooks cannot call MCP.
- Python 3 on `PATH` as `python3` (standard library only).
- A git repository with an `origin` remote. The project name and the `repo=owner/name` label come from it.

## Commands

| Command | What it does |
| --- | --- |
| `/board:next` | Lists ready tasks for this repo, lets you pick one, claims it for one hour, reads the thread, states its understanding and asks questions. It starts work only after you approve, in any wording or language. |
| `/board:done` | Settles the claimed task (complete, block for review or input, release with progress, or fail), checks `Task:` commit trailers, cleans up, and recommends the next task. |
| `/board:add` | Creates a task with the right channel and labels. Your requests create directly; tasks the agent finds are proposed first. |

## Hooks

| Event | Behavior |
| --- | --- |
| `SessionStart` | Injects the project, a cached board summary, held claims, unmerged task branches and a standing tracking protocol (claim before the first edit, or keep tracking and run `board:done`). Records a baseline of the tree. |
| `PostToolUse` | Once per lease, tells the agent to renew a claim with under 15 minutes left. |
| `Stop` | Blocks once when a claimed task changed without a progress post or `board:done`, and once when files changed with no claim at all (work was never tracked). |
| `SessionEnd` | Releases this session's active claims. Markers stay; lease expiry is the fallback after a crash. |

## Conventions

- Channels are `project/area`; the label is `repo=owner/name`; task text is `Title: description`.
- A second session in the same folder works in a git worktree on `task/<short>`; its parent branch is stored in `branch.<name>.parent`.
- Every task commit ends with `Task: <id>`. Merging is local, into the parent branch, and only when you ask.
- State lives in the plugin data directory: `claims/<task_id>.json` and `cache/<repo>.json`.

Full design: [`docs/board-plugin-spec.md`](../../docs/board-plugin-spec.md).

## Development

```bash
uv run python -m unittest discover plugins/board/scripts/tests
```
