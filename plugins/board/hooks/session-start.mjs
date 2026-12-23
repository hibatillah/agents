/** SessionStart hook: tell the agent which board project this is and what is held or unmerged. */
import * as state from "../scripts/board-state.mjs";

const START =
  "REQUIRED FIRST ACTION: when the user's first message arrives, whatever it says, invoke the board:next skill with " +
  "the Skill tool before you answer or use any other tool. It reads the board and picks the case: tasks exist (show " +
  "the list and propose one), no tasks (ask what to work on), or project not on the board (ask to add it and which " +
  "tasks go in). When the user describes several pieces of work, put all that are big enough for a task on " +
  "the board before claiming the first. If the message is only a question, answer it too, in the same reply. " +
  "Work without a claimed task is allowed, but tell the user in one line that it is not tracked.";
const CONTINUE =
  "This session holds a board task. Keep it tracked: post progress with reply_to_board_thread at each milestone, end " +
  "every commit with Task: <id>, and invoke the board:done skill as soon as the work is finished. You cannot end a " +
  "turn after working on it without either board:done or the helper's pause command. Any other work you " +
  "know about or are asked for goes on the board with board:add right away, all of it at once, not after this task.";
const UNCLAIMED =
  "No board task is claimed in this session. Before you work on a task from the board, " + state.CLAIM_FIRST;

function age(seconds) {
  const minutes = Math.floor(Math.max(seconds, 0) / 60);
  if (minutes < 60) return `${minutes} min`;
  const hours = Math.floor(minutes / 60);
  return hours < 48 ? `${hours}h` : `${Math.floor(hours / 24)}d`;
}

function summary(cache, now) {
  const { ready = 0, held = 0, needs_you: needsYou = 0, done = 0 } = cache.counts ?? {};
  const line =
    `Board summary (${age(now - (cache.fetched_at ?? now))} ago): ${ready} ready, ${held} held, ` +
    `${needsYou} need the user, ${done} done.`;
  const items = (cache.ready ?? []).slice(0, 5).map((item) => `${item.title} (${item.id})`);
  return items.length ? `${line} Ready: ${items.join("; ")}.` : line;
}

function unmerged(cwd) {
  const prefix = "branch refs/heads/";
  const branches = (state.git(cwd, "worktree", "list", "--porcelain") ?? "")
    .split(/\r?\n/)
    .filter((row) => row.startsWith(`${prefix}task/`))
    .map((row) => row.slice(prefix.length));
  const lines = [];
  for (const branch of branches) {
    const parent = state.git(cwd, "config", `branch.${branch}.parent`);
    if (!parent) continue;
    const count = Number(state.git(cwd, "rev-list", "--count", `${parent}..${branch}`) ?? 0);
    if (!count) continue;
    const log = state.git(cwd, "log", `${parent}..${branch}`, "--format=%B") ?? "";
    const ids = [...new Set([...log.matchAll(/^Task:(.*)$/gm)].map((match) => match[1].trim()))].sort();
    const tasks = ids.length ? ` (Task: ${ids.join(", ")})` : "";
    lines.push(`Unmerged: ${branch} has ${count} commit(s) not in ${parent}${tasks}.`);
  }
  return lines;
}

function heldLine(held, sessionId, now) {
  const status = state.isActive(held, now) ? "active" : held.released_at ? "released" : "expired";
  return (
    `Held claim${held.session_id === sessionId ? " (this session)" : ""}: ${held.task_id} "${held.title}" ` +
    `[${status}, phase ${held.phase}], work folder ${held.worktree_path}, branch ${held.branch}.` +
    (status === "active" ? "" : " To resume, re-claim it first.")
  );
}

export function handle(payload, env, now = state.nowSeconds()) {
  const cwd = payload.cwd || ".";
  const reply = (lines) => state.context("SessionStart", lines.join("\n"));
  const repo = state.repoName(cwd);
  if (!repo) {
    if (!state.gitToplevel(cwd)) return null;
    return reply(["This git repository has no origin remote, so it has no board project yet.", START]);
  }
  const lines = [`Board project: ${repo.split("/")[1]} (repo ${repo}).`];
  const directory = state.dataDir(env);
  const cache = state.readCache(directory, repo);
  if (cache) lines.push(summary(cache, now));

  const sessionId = payload.session_id;
  const markers = state.listMarkers(directory).filter((marker) => marker.repo === repo);
  lines.push(...markers.map((held) => heldLine(held, sessionId, now)));
  if (markers.some((marker) => marker.session_id === sessionId)) {
    lines.push("Offer to resume the held task in its work folder.");
  } else if (markers.length) {
    lines.push("None of these is clearly this session's. List them and ask the user which one to resume, if any.");
  }
  lines.push(...unmerged(cwd));

  const session = state.readSession(directory, sessionId);
  if (sessionId && !("baseline" in session)) {
    state.updateSession(directory, sessionId, { baseline: state.treeFingerprint(cwd) });
  }
  if (state.sessionClaim(directory, sessionId)) lines.push(CONTINUE);
  else lines.push(session.ran_next ? UNCLAIMED : START);
  return reply(lines);
}

state.runHook(import.meta.url, handle);
