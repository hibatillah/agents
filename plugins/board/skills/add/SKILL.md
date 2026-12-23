---
name: add
description: Use when work the user asked for has no matching board task, when the user wants a task added or tracked, when you find work outside the claimed task, or when finished work was never recorded.
---

# Add board tasks

Read `${CLAUDE_PLUGIN_ROOT}/references/conventions.md` first. This is the only way new tasks reach the board.

Local helper, called "the helper" below (use this exact command; the variables are not set in your shell):
`node "${CLAUDE_PLUGIN_ROOT}/scripts/board-marker.mjs" --data-dir "${CLAUDE_PLUGIN_DATA}" <command>`. This session's id is `${CLAUDE_SESSION_ID}`.

## Who decides

- The user asked for the work, or agreed to a plan that contains it: create the tasks directly, without asking.
- You found the work yourself: propose it now, not when the current task ends. List all such tasks together, one line each, and create the ones the user confirms.

## Add all of them at once

Create every task you know about in one go, before working on any. One task per result that can be finished and reviewed on its own; the steps inside a task stay in your own to-do list. Create them in working order, so the oldest is the first to do. When the detail exists only in this conversation (decisions, constraints, file names), put it in a reply on that task's thread, so another session can do the task without this one.

## What is big enough

Judge each item in the request on its own, by what it changes, not by how many lines it takes or whether it gets its own commit.

| Task | No task: just do it |
| --- | --- |
| Behavior changes: a feature, a bug fix, a new rule in a calculation | Wording, a label, a color, spacing |
| Structure changes: a migration, a new dependency, a refactor that needs review | A mechanical rename, formatting, a comment, a short note in the docs |
| It needs a decision, or more than one session | Several of these small edits together |

- **Mixed request:** create tasks for the big items only. Do the small ones directly, before you claim the first task. A small edit does not become a task because it stands next to a big one.
- **Splitting:** parts that make no sense without each other are one task (a form and its validation). Split where one part can ship without the other.
- **In doubt:** if the user would look for it on the board later, create it.
- The user asks to track something small: create it.

## Create

1. Task text `Title: description` (one or two sentences).
2. Channel and label from the conventions: `<project>/<area>`, label `repo=<owner/name>`.
3. Add `needs` when it cannot start before another task completes.
4. Call `create_board_task` with `as: "claude"`, `channel`, `text`, `labels`, optional `needs`, and an `idempotencyKey` of `<owner/name>:<lowercase title slug>`. Reuse the same key if you retry.
5. Tell the user the ids and channels, as one list. Refresh the cache with the helper `cache` command if you have just read the board.
