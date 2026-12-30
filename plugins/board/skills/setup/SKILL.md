---
name: setup
description: Use when the user asks to set up, connect, check or repair the board plugin on this machine or for this repository.
disable-model-invocation: true
---

# Set up the board plugin

Check what the plugin needs, fix what is missing together with the user, then offer a UI for the tasks. This takes the place of `board:next` for this message; `board:next` comes at the end.

Read `${CLAUDE_PLUGIN_ROOT}/references/conventions.md` first.

## 1. Run every check

Run all of them before you report, even when one fails. Change nothing in this step.

| # | Check | How | Passes when |
| --- | --- | --- | --- |
| 1 | Node | `node --version` | Version 20 or later. The hooks run on it. |
| 2 | Vercel MCP | Call `list_teams` | The call returns. A missing tool or a sign-in error fails the check. |
| 3 | Team | `teamId` rule in the conventions | Exactly one team is known. |
| 4 | Board | `list_board_channels` with `prefix: "<project>"` | The call returns, even with an empty list. |
| 5 | Repository | `git remote get-url origin` | There is an `origin` remote. |
| 6 | Project | Result of check 4 | A channel is named `<project>` or starts with `<project>/`. |

When an earlier check fails, mark the ones that depend on it as "not checked". The Vercel CLI is optional: do not check for it, install it or list it as missing.

Show one table: check, result, what to do. Report only what a command or call returned.

## 2. Fix what failed

Go through the failures in order. You cannot sign in or install Node for the user, so give the step and wait.

- **Node:** install the current LTS from https://nodejs.org, then restart Claude Code. Until then the hooks do nothing; the skills still work, but claims are not saved.
- **Vercel MCP:** in Claude Code, run `/mcp`, choose the Vercel server and authenticate. In the Claude app, connect Vercel at https://claude.ai/customize/connectors. The plugin declares the server itself, so nothing has to be added by hand. Then run `/board:setup` again.
- **Team:** with several teams, ask which one holds the board.
- **Board:** quote the error. It is usually the wrong team or missing access.
- **Repository:** ask for the remote URL, then run `git remote add origin <url>`. The project name comes from it.
- **Project:** ask whether to add it as `<project>`, and which tasks go in first. A project appears on the board with its first task, so create them with `board:add`. Never create a test task.

## 3. Offer a UI for the tasks

Say that their tasks live in Vercel Board and that the plugin ships no app. Ask once, with these choices, the first as the default; if they decline, go to step 4.

1. **Build their own UI** (suggest this). Show the [example Tasks page](https://claude.ai/artifact/AgupW7zxfFdt73vAA1shQw): a read-only claude.ai page that lists tasks by project and opens threads, read through the Vercel connector. It is one example, not a template they must follow. For their own, read `${CLAUDE_PLUGIN_ROOT}/references/schema.md` so the fields need no working out. Build only when they ask.
2. **Publish the ready viewer** to their own account, as below.

### Publish the ready viewer

The page file is `${CLAUDE_SKILL_DIR}/assets/tasks-viewer.html`.

1. You need a tool that publishes artifacts. Without one, say that the viewer needs a claude.ai sign-in and stop here.
2. List the user's artifacts. If one titled "Tasks" is already this viewer, give its link instead of publishing a second one.
3. Publish the file as it is, as a new artifact titled `Tasks`, with this capability declared, either in the publish call or right after it:
   `{"mcp": {"servers": [{"server": "Vercel", "tools": ["list_board_tasks", "get_board_thread", "list_teams"]}]}}`
4. Give the link and say that:
   - it is private to them, and reads the board with their own account;
   - the page uses the **Vercel connector on claude.ai**, not the MCP server in Claude Code. If the page says it cannot reach Vercel, they connect it at https://claude.ai/customize/connectors and reload;
   - claude.ai asks for permission the first time the page opens.

If their connector has another display name, copy the file outside the plugin, change `var SERVER = 'Vercel'` to that name, use the same name in the capability, and publish the copy.

## 4. Finish

Say what works now and what is still open. When checks 1 to 5 pass, continue with `board:next`.
