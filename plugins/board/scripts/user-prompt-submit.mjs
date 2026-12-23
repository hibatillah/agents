/** UserPromptSubmit hook: start a new turn, point at board:next until it has run, and catch newly asked work. */
import * as state from "./board-state.mjs";

const REMINDER =
  "The board has not been read in this session yet. Invoke the board:next skill with the Skill tool now, before you " +
  "answer this message or use any other tool.";
const NEW_WORK =
  "A board task is claimed. If this message asks for work beyond that task, create a board task for every such item " +
  "with the board:add skill before you continue.";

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
  return ranNext ? null : state.context("UserPromptSubmit", REMINDER);
}

state.runHook(import.meta.url, handle);
