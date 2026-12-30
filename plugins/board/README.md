# board

Task tracking on Vercel Board for coding agents. The agent picks one task, claims it, asks before it starts, and finishes it cleanly. Hooks make sure the board is read first, warn about untracked edits, keep the claim alive and hand it back when the session ends.

## Install

```bash
/plugin marketplace add hibatillah/agents
/plugin install board@hibatillah-agents
```

Then run `/board:setup` in your repository. It checks the requirements below, helps you fix what is missing, and offers a UI for your tasks (see [Your tasks in a UI](#your-tasks-in-a-ui)).

## Requirements

- The Vercel MCP server (`https://mcp.vercel.com`), which `board` declares in its own `.mcp.json` so the connector shows on the plugin's Connectors tab. It must be signed in; the skills call the board tools as the agent profile `claude`.
- Node.js 20 or later on `PATH` as `node`. The hooks are plain `.mjs` files with no packages to install.
- A git repository with an `origin` remote. The project name and the `repo=owner/name` label come from it.
- Optional: the Vercel CLI, logged in. With it, the `SessionEnd` hook releases claims right away. Without it, a claim lapses when its lease ends, after one hour at most.

## Commands

| Command | What it does |
| --- | --- |
| `/board:setup` | You run it once. Checks Node, the Vercel MCP sign-in, the team, the repository and the project, and guides you through what is missing. Then suggests building your own UI, or publishing a ready viewer. The agent never starts it by itself. |
| `/board:next` | Runs at the start of every session. Shows open tasks and proposes one, asks what to work on when there are none, or asks to add the project when the board does not know it. Puts every task it knows about on the board first, then claims one for one hour and starts after your go-ahead. |
| `/board:done` | Runs when the work is finished. Asks you to confirm the outcome, then settles the task (complete, block for review or input, release with progress, or fail), checks `Task:` commit trailers, cleans up, and recommends the next task. |
| `/board:add` | Creates all known tasks at once, with the right channel and labels. Work you asked for is created directly; tasks the agent finds are proposed first. |

## Your tasks in a UI

Your tasks live in Vercel Board, and the plugin ships no app. Build your own UI: [`references/schema.md`](references/schema.md) lists the fields, and the [example Tasks page](https://claude.ai/artifact/AgupW7zxfFdt73vAA1shQw) shows one way. If you don't want to build one, `/board:setup` can publish a private, read-only viewer to your claude.ai account.

## Hooks

| Event | Behavior |
| --- | --- |
| `SessionStart` | Injects the project, a cached board summary, held claims and unmerged task branches, and requires `board:next` as the first action. |
| `UserPromptSubmit` | Repeats that requirement with each message until `board:next` has run. While a task is claimed, reminds the agent to add any newly asked work to the board. While none is claimed, reminds it that your approval ("yes", "do all of them") starts with a claim. |
| `PreToolUse` | Warns the agent when it edits the project without a claimed, approved, unexpired task, so it can tell you. Once per situation. It never blocks an edit. |
| `PostToolUse` | Records that work happened on the task. Warns the agent once when a shell command changed files without a claim. When the agent writes a to-do list, tells it to put those tasks on the board. Once per lease, tells the agent to renew a claim with under 15 minutes left. |
| `Stop` | Blocks the end of a turn that worked on a claimed task until the agent runs `board:done` or records a pause with a reason (at most 3 times per turn). Without a claim, if files changed while the board has ready tasks, it asks the agent once per turn to claim and settle the task the work belongs to. With no ready tasks it blocks nothing, and shows you one notice if the agent was not warned. |
| `SessionEnd` | Releases this session's active claims when the Vercel CLI is there. Markers stay; lease expiry is the fallback, also after a crash. |

## Conventions

- Channels are `project/area`; the label is `repo=owner/name`; task text is `Title: description`.
- A second session in the same folder works in a git worktree on `task/<short>`; its parent branch is stored in `branch.<name>.parent`.
- Every task commit ends with `Task: <id>`. Merging is local, into the parent branch, and only when you ask.
- State lives in the plugin data directory: `claims/<task_id>.json`, `sessions/<session_id>.json` and `cache/<repo>.json`.

## Limits

- A hook cannot run a skill. It can add instructions or block an action.
- The warning for shell commands comes after the command, because a hook cannot know beforehand which files it changes.
- To leave a session untracked, say so. The agent then runs the helper `skip`.
- With many skills installed, Claude Code drops descriptions from the skill listing to fit its budget, least used first. The hooks name the skills directly, so they do not depend on it. Raising `skillListingBudgetFraction` keeps more descriptions.

Full design: [`docs/board-plugin-spec.md`](../../docs/board-plugin-spec.md).

## Development

```bash
node --test plugins/board/scripts/tests/*.test.mjs
```
