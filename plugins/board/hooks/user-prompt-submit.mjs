/** UserPromptSubmit hook: start a new turn, point at board:next until it has run, and catch newly asked work. */
import * as state from "../scripts/board-state.mjs";

const REMINDER =
  "The board has not been read in this session yet. Invoke the board:next skill with the Skill tool now, before you " +
  "answer this message or use any other tool.";
const NEW_WORK =
  "A board task is claimed. If this message asks for work beyond that task, create a board task for every such item " +
  "that is big enough with the board:add skill before you continue. Small edits, such as wording or a color, need no " +
  "task: just do them.";
const UNCLAIMED =
  "No board task is claimed. If this message approves or asks for work that is on the board, in any wording (\"yes\", " +
  "\"continue\", \"do all of them\"), claiming is the first step, before you read code or change files: take the first task, " +
  state.CLAIM_FIRST +
  " If it asks for work that is big enough for a task and not on the board, add it with board:add first. If it asks for no work, ignore this.";

export function handle(payload, env) {
  const sessionId = payload.session_id;
  if (!sessionId || !state.gitToplevel(payload.cwd || ".")) return null;
  const directory = state.dataDir(env);
  const session = state.readSession(directory, sessionId);
  const typed = new Set([...(payload.prompt || "").matchAll(/^\s*\/board:(\w+)/gm)].map((match) => match[1]));
  const ranNext = Boolean(session.ran_next || typed.has("next"));
  state.updateSession(directory, sessionId, {
    ran_next: ranNext,
    settling: typed.has("done"),
    stop_blocks: 0,
    plan_reminded: false,
  });
  if (typed.size || session.skip) return null;
  if (state.sessionClaim(directory, sessionId)) return state.context("UserPromptSubmit", NEW_WORK);
  return state.context("UserPromptSubmit", ranNext ? UNCLAIMED : REMINDER);
}

state.runHook(import.meta.url, handle);
