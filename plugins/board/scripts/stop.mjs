/**
 * Stop hook: a turn that worked on a claimed task ends with board:done or an explicit pause.
 *
 * Without a claim nothing is blocked. If files changed and the agent was not warned about it, the user sees one notice.
 */
import * as state from "./board-state.mjs";

export const MAX_BLOCKS = 3; // per turn, so a broken board can never trap the session

function claimed(directory, sessionId, session, claim, env) {
  if (claim.phase !== "working" || !session.worked || session.settling) return null;
  const blocks = Number(session.stop_blocks || 0);
  if (blocks >= MAX_BLOCKS) {
    return { systemMessage: `Board task ${claim.task_id} was left open: the agent ran neither board:done nor pause.` };
  }
  state.updateSession(directory, sessionId, { stop_blocks: blocks + 1 });
  return {
    decision: "block",
    reason:
      `You worked on board task ${claim.task_id} "${claim.title}" this turn and it is not settled. Do one now. ` +
      "Work finished, or finished pending the user's review: invoke the board:done skill with the Skill tool; do not ask " +
      "whether to run it. Work not finished: post progress with reply_to_board_thread, then run: " +
      `${state.helperCommand(directory, env)} pause ${claim.task_id} --reason "<what is left or what you wait for>".`,
  };
}

function untracked(directory, sessionId, session, payload) {
  const current = state.treeFingerprint(payload.cwd || ".");
  if (session.baseline == null || current === null || current === session.baseline) return null;
  const notify = !session.skip && !session.warned;
  state.updateSession(directory, sessionId, { baseline: current, ...(notify && { warned: "unclaimed" }) });
  if (!notify) return null;
  return {
    systemMessage: "Files changed in this session without a claimed board task. Use /board:add to record the work.",
  };
}

export function handle(payload, env) {
  const sessionId = payload.session_id;
  if (!sessionId || payload.background_tasks?.length) return null; // waiting on background work, not finished
  const directory = state.dataDir(env);
  const session = state.readSession(directory, sessionId);
  const claim = state.sessionClaim(directory, sessionId);
  return claim
    ? claimed(directory, sessionId, session, claim, env)
    : untracked(directory, sessionId, session, payload);
}

state.runHook(import.meta.url, handle);
