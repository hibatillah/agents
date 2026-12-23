/** PostToolUse hook: record skills and work, warn about untracked shell changes, and remind once per lease to renew. */
import * as state from "../scripts/board-state.mjs";

const WARN_SECONDS = 15 * 60;
// Not ExitPlanMode: naming it in a matcher turns off the /plan sidebar.
const PLAN_TOOLS = new Set(["TaskCreate", "TodoWrite"]);
const PLAN =
  "You just wrote down planned work. Your own list disappears with this session. Every item that is big enough for " +
  "a task must be on the board before you work on any of them: create all the missing ones now with the board:add skill. " +
  "Small edits and steps inside one task stay in your list.";
const SHELL_TOOLS = new Set(["Bash", "PowerShell"]);
const SKILL_FIELDS = new Map([
  ["board:next", "ran_next"],
  ["board:done", "settling"],
]);

/** Keep the facts the Stop hook needs: board skills used, and tool use on a task that is under way. */
function record(directory, payload) {
  const sessionId = payload.session_id;
  if (!sessionId) return;
  const input = payload.tool_input ?? {};
  if (payload.tool_name === "Skill") {
    const field = SKILL_FIELDS.get(input.skill);
    if (field) state.updateSession(directory, sessionId, { [field]: true });
    return;
  }
  if (String(input.command ?? "").includes("board-marker.mjs")) return;
  if (state.sessionClaim(directory, sessionId)?.phase !== "working") return;
  if (!state.readSession(directory, sessionId).worked) state.updateSession(directory, sessionId, { worked: true });
}

/** The edit tools have a warning of their own (pre-tool-use). This one catches files changed by a shell command. */
function shellWarning(directory, payload) {
  const sessionId = payload.session_id;
  if (!sessionId || !SHELL_TOOLS.has(payload.tool_name) || state.sessionClaim(directory, sessionId)) return null;
  const session = state.readSession(directory, sessionId);
  if (session.skip || session.warned === "unclaimed" || session.baseline == null) return null;
  const current = state.treeFingerprint(payload.cwd || ".");
  if (current === null || current === session.baseline) return null;
  state.updateSession(directory, sessionId, { warned: "unclaimed" });
  return state.context("PostToolUse", state.UNTRACKED);
}

/** Once per turn: a to-do list was written, so move its tasks to the board. */
function planReminder(directory, payload) {
  const sessionId = payload.session_id;
  if (!sessionId || !state.repoName(payload.cwd || ".")) return null;
  const session = state.readSession(directory, sessionId);
  if (session.plan_reminded || session.skip) return null;
  state.updateSession(directory, sessionId, { plan_reminded: true });
  return state.context("PostToolUse", PLAN);
}

export function handle(payload, env, now = state.nowSeconds()) {
  const directory = state.dataDir(env);
  if (PLAN_TOOLS.has(payload.tool_name)) return planReminder(directory, payload);
  record(directory, payload);
  const warning = shellWarning(directory, payload);
  if (warning) return warning;
  for (const marker of state.listMarkers(directory)) {
    if (marker.session_id !== payload.session_id || !state.isActive(marker, now)) continue;
    const remaining = marker.lease_until - now;
    if (remaining >= WARN_SECONDS || marker.reminded_at) continue;
    state.writeMarker(directory, { ...marker, reminded_at: now });
    return state.context(
      "PostToolUse",
      `The board claim for task ${marker.task_id} expires in ${Math.floor(remaining / 60)} min. Renew it now: call ` +
        `update_board_task_claim with action "renew", lease 3600, epoch ${marker.epoch}, as "claude" ` +
        `(token is in the marker), then run: ${state.helperCommand(directory, env)} renew ${marker.task_id} ` +
        "--lease-until <now + 3600 as epoch seconds>.",
    );
  }
  return null;
}

state.runHook(import.meta.url, handle);
