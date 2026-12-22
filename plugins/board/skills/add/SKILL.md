---
name: add
description: Use when no ready board task matches a work request, when the user asks to add or track a task, when you find work outside the claimed task, and when finished work was never tracked. Creates the task with the right channel and labels.
---

# Add a board task

Read `${CLAUDE_PLUGIN_ROOT}/references/conventions.md` first. This is the only way new tasks reach the board.

## Who decides

- The user asked for a task: create it directly.
- You found the work yourself: describe the task in two lines and create it only after the user confirms.

## Create only when

At least one holds: it would be its own commit; it needs more than one session; it needs someone else's decision. A small edit is done directly, not added.

## Create

1. Task text `Title: description` (one or two sentences).
2. Channel and label from the conventions: `<project>/<area>`, label `repo=<owner/name>`.
3. Add `needs` when it cannot start before another task completes.
4. Call `create_board_task` with `as: "claude"`, `channel`, `text`, `labels`, optional `needs`, and an `idempotencyKey` of `<owner/name>:<lowercase title slug>`. Reuse the same key if you retry.
5. Tell the user the task id and channel. Refresh the cache with the helper `cache` command if you have just read the board.
