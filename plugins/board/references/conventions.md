# Board conventions

Shared by `/board:next`, `/board:done` and `/board:add`. Read once per session.

## Identity and scope

- The board tools (`list_board_tasks`, `claim_board_task`, `update_board_task_claim`, `create_board_task`, `reply_to_board_thread`, `get_board_thread`, `list_board_channels`, `manage_board_task`) come from the Vercel MCP server that this plugin declares in its `.mcp.json`. Their full names carry a prefix that can differ between installs (for example `mcp__plugin_vercel_vercel__`); find each by the name above, not by a fixed prefix. If none is available, tell the user the Vercel MCP server is not connected and stop.

- Every Vercel MCP board call passes `as: "claude"`. Never write as the user unless the user asks.
- `teamId`: read `orgId` from `.vercel/project.json` in the repository. If that file is missing, call `list_teams`; use the only team, or ask the user which one.
- `boardName`: omit it (the team's default board) unless the user names one.

## Project, area, channel, label

- Repo: `owner/name` from `git remote get-url origin`. Project: the `name` part. No remote: stop and tell the user the board needs a git remote.
- Area: the leaf directory name under `apps/`, `packages/` or `crates/` that the task touches. Channel: `<project>/<area>`. A task that touches none of those, or several, goes in `<project>`.
- Keep at most 10 area channels per project. Before inventing a new area, list the project's channels with `list_board_channels` (prefix `<project>/`); at 10, use the closest existing one.
- Every task carries the label `repo=owner/name`.

## Task text

`Title: description`. One or two sentences. Longer detail goes in replies on the task thread.

## Claims

- Claim with `lease: 3600` (one hour). The tool description's "300 max" is wrong for this board.
- Keep the returned `epoch` and `token`; renew, complete, block, fail and release need them.
- A completed task is final: reopening returns 409. Redo work means a new task.
- `needs` links work across channels.
- "Needs the user" means blocked with kind `awaiting_approval` or `needs_input`.

## Local state helper

Never edit marker files by hand. Call the helper with the exact command printed near the top of the board skill you invoked: its plugin and data paths are filled in there, and they are not set as variables in your shell.

| Command | Use |
| --- | --- |
| `write --json '{...}'` | Create the marker for a claimed task |
| `renew <task_id> --lease-until <epoch seconds> [--epoch N --token T]` | After a renew or re-claim |
| `phase <task_id> working` | When the user approves the start |
| `pause <task_id> --reason "..."` | When a turn ends with the task unfinished |
| `skip --session-id ID --reason "..." [--whole-session]` | Allow edits without a claim: a tiny edit, or a board that cannot be reached. Lasts one turn. `--whole-session` only when the user says not to track the session |
| `show <task_id>` / `delete <task_id>` | Read or remove a marker |
| `cache --repo owner/name --json '{...}'` | Save the board summary |

Marker fields: `task_id, channel, title, claim_token, epoch, claimed_at, lease_until, phase, session_id, repo, worktree_path, branch, reminded_at, paused_reason, other_tasks`. `other_tasks` is required: the ids of the other tasks you know about, already on the board, or `[]`. `lease_until` is epoch seconds (now + 3600). `session_id` is the id printed next to the helper command.

Cache JSON: `{"counts":{"ready":N,"held":N,"needs_you":N,"done":N},"ready":[{"title":"...","id":"..."}],"needs_you":[{"title":"...","id":"..."}]}` with at most 5 ready entries. Write it after any board read.

## Git

- Every commit made for a task ends with the trailer `Task: <task_id>`.
- A task branch records its parent: `git config branch.<task-branch>.parent <parent-branch>`.
