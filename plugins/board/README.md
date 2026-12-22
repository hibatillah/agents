# board

Task tracking on Vercel Board for coding agents. The agent picks one task, claims it, asks before it starts, and finishes it cleanly. Hooks make sure the board is read first, block untracked edits, keep the claim alive and hand it back when the session ends.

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
| `/board:next` | Runs at the start of every session. Shows open tasks and proposes one, asks what to work on when there are none, or asks to add the project when the board does not know it. Puts every task it knows about on the board first, then claims one for one hour and starts after your go-ahead. |
| `/board:done` | Runs when the work is finished. Asks you to confirm the outcome, then settles the task (complete, block for review or input, release with progress, or fail), checks `Task:` commit trailers, cleans up, and recommends the next task. |
| `/board:add` | Creates all known tasks at once, with the right channel and labels. Work you asked for is created directly; tasks the agent finds are proposed first. |

## Hooks

| Event | Behavior |
| --- | --- |
| `SessionStart` | Injects the project, a cached board summary, held claims and unmerged task branches, and requires `board:next` as the first action. |
| `UserPromptSubmit` | Repeats that requirement with each message until `board:next` has run. While a task is claimed, reminds the agent to add any newly asked work to the board. |
| `PreToolUse` | Blocks file edits in the project until this session holds a claimed, approved, unexpired task. Files outside the repository and git-ignored files are not affected. |
| `PostToolUse` | Records that work happened on the task. When the agent writes a plan or to-do list, tells it to put those tasks on the board. Once per lease, tells the agent to renew a claim with under 15 minutes left. |
| `Stop` | Blocks the end of a turn that worked on a claimed task until the agent runs `board:done` or records a pause with a reason (at most 3 times per turn). Without a claim, reports changed files once so they can be recorded. |
| `SessionEnd` | Releases this session's active claims. Markers stay; lease expiry is the fallback after a crash. |

## Conventions

- Channels are `project/area`; the label is `repo=owner/name`; task text is `Title: description`.
- A second session in the same folder works in a git worktree on `task/<short>`; its parent branch is stored in `branch.<name>.parent`.
- Every task commit ends with `Task: <id>`. Merging is local, into the parent branch, and only when you ask.
- State lives in the plugin data directory: `claims/<task_id>.json`, `sessions/<session_id>.json` and `cache/<repo>.json`.

## Limits

- A hook cannot run a skill. It can add instructions, block a tool call, or block the end of a turn.
- The edit block covers the file tools, not files written by shell commands. The `Stop` hook catches those afterwards.
- To leave a session untracked, say so. The agent then runs the helper `skip --whole-session`.
- With many skills installed, Claude Code drops descriptions from the skill listing to fit its budget, least used first. The hooks name the skills directly, so they do not depend on it. Raising `skillListingBudgetFraction` keeps more descriptions.

Full design: [`docs/board-plugin-spec.md`](../../docs/board-plugin-spec.md).

## Development

```bash
uv run python -m unittest discover plugins/board/scripts/tests
```
