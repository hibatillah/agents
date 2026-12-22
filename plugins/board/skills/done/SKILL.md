---
name: done
description: Use when work on a claimed board task is finished or ready for review, without waiting to be asked, or when the user says to finish, wrap up, close, release, hand off or drop the task.
---

# Finish the claimed board task

Read `${CLAUDE_PLUGIN_ROOT}/references/conventions.md` first.

Local helper, called "the helper" below (use this exact command; the variables are not set in your shell):
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/board_marker.py" --data-dir "${CLAUDE_PLUGIN_DATA}" <command>`. This session's id is `${CLAUDE_SESSION_ID}`.

## 1. Find the marker

Run the helper `show` for the task id you know, or list the files in `${CLAUDE_PLUGIN_DATA}/claims/`. Use the marker whose `session_id` is `${CLAUDE_SESSION_ID}`. If none matches or several could, list them and ask the user which one. No marker at all: tell the user and stop.

## 2. Make the claim valid

If `lease_until` is in the past, call `claim_board_task` with the `taskId` again, then helper `renew` with the new `epoch`, `token` and `lease_until`. If someone else now holds it, tell the user and stop.

## 3. Check the commits

List the task's commits: `git log <parent>..HEAD` in `worktree_path`, where `<parent>` is `git config branch.<branch>.parent` (or the branch you started on). Every one must end with `Task: <task_id>`. If any is missing the trailer, show which and ask before rewriting; fix unpushed commits only.

## 4. Settle the task

Completing is final, so agree the outcome with the user first, unless they already told you. When the user asked you to work through several tasks, complete each one you have verified and report it; ask only if something is uncertain. Say what was done and recommend one:

| Outcome | Call |
| --- | --- |
| Done | `update_board_task_claim` `complete` with a one-sentence `result` |
| Waits for the user's review | `block`, `kind: "awaiting_approval"`, `reason` |
| Waits for an answer | `block`, `kind: "needs_input"`, `reason` |
| Partial progress, stopping here | `reply_to_board_thread` with progress, then `release` |
| Cannot be done | `fail` with `reason` |

Always pass `epoch`, `token` and `as: "claude"`. Then delete the marker (helper `delete`), refresh the board read and save the cache (helper `cache`, include the done count).

## 5. Worktree

If `worktree_path` is a worktree created for this task and everything is committed, run `git worktree remove <path>`; the branch stays. If anything is uncommitted, leave the folder and tell the user.

## 6. Follow-ups and next task

Work you know of that is still missing from the board goes to `/board:add` now, all of it at once, not into this task.

If the user asked for several tasks and some are left, claim the next one with `/board:next` and continue, without asking again. Otherwise list ready tasks as in `/board:next` and end with one recommended task and a one-line reason, then up to two other ready titles. If none are ready, say so in one line. Claim nothing.

## Merging (only when the user asks)

There is no pull request per task. In the main folder, switch to the parent branch stored in git config (for example a preview branch, not the default branch unless that is the parent), run `git merge task/<short>`, then `git branch -d task/<short>` and remove the worktree if it still exists. Push nothing unless asked.
