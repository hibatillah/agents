---
name: next
description: Use when a session starts in a git repository, before anything else, and before the first file edit of any request to build, fix, change, refactor or document something. Also when the user wants the next task or says to pick, claim, start or resume one, or approves tasks you proposed ("yes", "continue", "do all of them").
---

# Read the board and start a task

Read `${CLAUDE_PLUGIN_ROOT}/references/conventions.md` first. Run this at the start of every session, even when the first message is a question: answer the question too, in the same reply.

Local helper, called "the helper" below (use this exact command; the variables are not set in your shell):
`node "${CLAUDE_PLUGIN_ROOT}/scripts/board-marker.mjs" --data-dir "${CLAUDE_PLUGIN_DATA}" <command>`. This session's id is `${CLAUDE_SESSION_ID}`.

## 1. Read the board and pick the case

1. If the repository has no `origin` remote, go to case C.
2. Call `list_board_tasks` with `state: "open"`, `channel: "<project>/"` and `label: ["repo=<owner/name>"]`, then again with `channel: "<project>"`. Save the summary with the helper `cache` command.
3. If both are empty, call `list_board_channels` with `prefix: "<project>"`. A channel named exactly `<project>` or starting with `<project>/` means the project exists.

| Case | What to do |
| --- | --- |
| **A. Open tasks exist** | Show the list (title, area, state, id) and propose one with a one-line reason. |
| **B. Project exists, no open tasks** | Say the board is clear and ask what to work on. |
| **C. Project not on the board** | Say so. Ask whether to add it as `<project>` and which tasks should go in first. With no remote, ask for one first, since the project name comes from it. |

If the board tools are missing or not signed in, say that in one line, tell the user to run `/board:setup`, and continue with the user's message, including the work it asks for. A missing claim never stops the work. Do not guess what the board holds.

**When the user already described the work**, skip the question in B and C. In case C, ask before adding the project. Do section 2, then claim the first task: the request is the user's pick. In case A, still mention the other ready tasks in one line.

**Proposing in case A:** a task held by this session comes first (offer to resume it), then tasks whose `needs` just completed, then oldest. Prefer areas where no other session holds a claim. List tasks waiting on the user separately. Claim nothing until the user picks.

## 2. Put every known task on the board first

Only this session knows what was said in it, so a task that is not on the board is lost when the session ends. Before claiming anything:

1. List every piece of work you know is to be done and that is big enough for a task (see `/board:add`; small edits are done directly, without one): each item in the user's request, the agreed plan, and earlier messages, not only the one you start with.
2. Match each to an existing board task. Create all the missing ones now, in one go, with `/board:add`.
3. Show the user the resulting list in working order, then claim only the first.

Never hold a task back to add when the current one is finished. When new work comes up later (the user adds something, a plan is agreed), add all of it at once before you continue.

## 3. Choose where to work

- If an active marker (lease in the future) exists for this same folder, create a worktree so the two sessions do not share a tree:
  `git worktree add ../<repo>-<short> -b task/<short> <current branch of the main folder>`, then `git config branch.task/<short>.parent <that branch>`. `<short>` is two or three words from the title, lowercase, hyphenated. Use absolute paths in that worktree for all work.
- Otherwise work in the main tree on its current branch.

## 4. Claim

1. `claim_board_task` with `taskId`, `lease: 3600`, `as: "claude"`. If it is refused, stop and tell the user why. Do not try another task.
2. Write the marker with the helper (`write`): `phase: "claimed"`, `session_id`, `repo`, `channel`, `title`, `epoch`, `claim_token` (the returned `token`), `lease_until`, `worktree_path`, `branch`, and `other_tasks`: the ids of the other board tasks from section 2, or `[]` when this is the only one. The helper refuses a marker without `other_tasks`. It records `head_at_claim`.
3. Reply on the task thread (`reply_to_board_thread`) with the machine name (`hostname`) and `${CLAUDE_SESSION_ID}`.

**Several tasks approved at once** ("yes", "do all of them"): that approves each task, not work without a claim. Go through them in order, one at a time: claim, write the marker, work, `/board:done`, then claim the next. Never do the work of two tasks under one claim, and never leave the claims for the end.

## 5. Understand, then ask

Read the thread with `get_board_thread`. Write down what you understand the task to be and what you would do, and ask your open questions. Write in the language the user is using. Do not change any file yet.

## 6. Start only on a clear go-ahead

Any wording, in any language, that shows the user approves or wants to start counts. A direct request for this work is already a go-ahead when you have no open questions, and a request for several tasks is a go-ahead for each of them. If it is unclear, ask once. On approval run the helper `phase <task_id> working`, then do the work. Commit with the `Task: <task_id>` trailer.

If the user cancels: `update_board_task_claim` with `action: "release"`, delete the marker, and remove the worktree if you created one and it is empty.

## Keeping the claim alive

A claim lasts one hour. When a hook reports that the lease is nearly up, call `update_board_task_claim` with `action: "renew"`, `lease: 3600`, the stored `epoch` and `token`, then run the helper `renew` with the new `lease_until`. If the renew fails with `claim_lost`, tell the user and re-claim with `claim_board_task` if the task is still ready.

## When the work looks finished

Run `/board:done` yourself, without asking whether to run it. It asks the user to confirm the outcome.

If a turn ends with the task unfinished, post progress with `reply_to_board_thread` and run the helper `pause <task_id> --reason "<what is left>"`. A hook blocks the end of a turn that worked on the task and did neither.
