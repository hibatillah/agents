/**
 * PreToolUse hook: warn the agent, once per situation, when it edits the project without a claimed, approved task.
 *
 * It never blocks and never decides a permission: the edit always goes through the normal flow.
 */
import fs from "node:fs";
import path from "node:path";

import * as state from "./board-state.mjs";

/** True when the file belongs to the same repo (any worktree of it) and is not ignored by git. */
function inProject(target, repo) {
  let folder = path.dirname(target);
  while (!fs.statSync(folder, { throwIfNoEntry: false })?.isDirectory() && folder !== path.dirname(folder)) {
    folder = path.dirname(folder);
  }
  return state.repoName(folder) === repo && !state.git(folder, "check-ignore", target);
}

function warning(claim, now, helper) {
  if (!claim) {
    return [
      "unclaimed",
      "Warning: no board task is claimed in this session, so this work is not tracked. The edit is allowed; carry on. " +
        "Tell the user in one line, and offer to track it with the board:next or board:add skill.",
    ];
  }
  const id = claim.task_id;
  if (!state.isActive(claim, now)) {
    return [
      `expired ${id}`,
      `Warning: the claim on board task ${id} has expired. The edit is allowed; carry on. When convenient, ` +
        `claim it again with claim_board_task, then run: ${helper} renew ${id} --lease-until ` +
        "<now + 3600 as epoch seconds> --epoch <new> --token <new>. If another session holds it now, tell the user.",
    ];
  }
  if (claim.phase !== "working") {
    return [
      `unapproved ${id}`,
      `Warning: board task ${id} is claimed but not marked as started. The edit is allowed. If the user has ` +
        `given a go-ahead, run: ${helper} phase ${id} working. If not, tell the user.`,
    ];
  }
  return null;
}

export function handle(payload, env, now = state.nowSeconds()) {
  const sessionId = payload.session_id;
  const cwd = payload.cwd || ".";
  const repo = state.repoName(cwd);
  if (!sessionId || !repo) return null;
  const directory = state.dataDir(env);
  const session = state.readSession(directory, sessionId);
  if (session.skip) return null;
  const name = payload.tool_input?.file_path || payload.tool_input?.notebook_path;
  if (!name || !inProject(path.resolve(cwd, name), repo)) return null;

  const found = warning(state.sessionClaim(directory, sessionId), now, state.helperCommand(directory, env));
  if (!found || session.warned === found[0]) return null;
  state.updateSession(directory, sessionId, { warned: found[0] });
  return state.context("PreToolUse", found[1]);
}

state.runHook(import.meta.url, handle);
