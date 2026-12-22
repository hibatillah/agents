---
name: next
description: Use BEFORE the first file edit of any request to build, fix, change, refactor or document something in a repo with a Vercel Board, and whenever the user asks for the next task or to pick, claim or start one. Claims a ready task so work is tracked; skip only for questions and read-only help.
---

# Pick and start the next board task

Read `${CLAUDE_PLUGIN_ROOT}/references/conventions.md` first. Claim nothing until the user has picked a task.

## 1. List ready tasks

1. Call `list_board_tasks` with `state: "ready"`, `channel: "<project>/"` and `label: ["repo=<owner/name>"]`. Also read `claimed` and `blocked` tasks for the cache counts.
2. Save the summary with the helper `cache` command.
3. Order: tasks that have `needs` and just became ready first, then oldest first. If the user named an area, keep only that channel. Prefer areas where no other session holds a claimed task. Leave out tasks waiting on the user.
4. Show the list (title, area, id) and let the user pick. Do not pick for them.
5. If the user already described the work, propose the matching ready task as your recommendation. If none matches, run `/board:add` for it first, then claim that task.

## 2. Choose where to work

- If an active marker (lease in the future) exists for this same folder, create a worktree so the two sessions do not share a tree:
  `git worktree add ../<repo>-<short> -b task/<short> <current branch of the main folder>`, then `git config branch.task/<short>.parent <that branch>`. `<short>` is two or three words from the title, lowercase, hyphenated. Use absolute paths in that worktree for all work.
- Otherwise work in the main tree on its current branch.

## 3. Claim

1. `claim_board_task` with `taskId`, `lease: 3600`, `as: "claude"`. If it is refused, stop and tell the user why. Do not try another task.
2. Write the marker with the helper (`write`): `phase: "claimed"`, `session_id`, `repo`, `channel`, `title`, `epoch`, `claim_token` (the returned `token`), `lease_until`, `worktree_path`, `branch`. The helper records `head_at_claim`.
3. Reply on the task thread (`reply_to_board_thread`) with the machine name (`hostname`) and `${CLAUDE_SESSION_ID}`.

## 4. Understand, then ask

Read the thread with `get_board_thread`. Write down what you understand the task to be and what you would do, and ask your open questions. Write in the language the user is using. Do not change any file yet.

## 5. Start only on a clear go-ahead

Any wording, in any language, that shows the user approves or wants to start counts. If it is unclear, ask once. On approval run the helper `phase <task_id> working`, then do the work. Commit with the `Task: <task_id>` trailer.

If the user cancels: `update_board_task_claim` with `action: "release"`, delete the marker, and remove the worktree if you created one and it is empty.

## Keeping the claim alive

A claim lasts one hour. When a hook reports that the lease is nearly up, call `update_board_task_claim` with `action: "renew"`, `lease: 3600`, the stored `epoch` and `token`, then run the helper `renew` with the new `lease_until`. If the renew fails with `claim_lost`, tell the user and re-claim with `claim_board_task` if the task is still ready.

## When the work looks finished

Ask the user, in their language, whether the task is finished and whether to run `/board:done`. Run it only after they say yes.
