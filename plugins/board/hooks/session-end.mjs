/** SessionEnd hook: release this session's active claims when the Vercel CLI is there. Markers are kept. */
import { spawnSync } from "node:child_process";

import * as state from "../scripts/board-state.mjs";

/** Without the CLI this returns false and the claim lapses when its lease ends. */
function releaseWithCli(taskId) {
  if (!/^[\w.-]+$/.test(taskId)) return false; // it goes into a shell command on Windows
  const args = ["board", "tasks", "release", taskId, "--as", "claude", "--json"];
  const options = { stdio: "ignore", timeout: 25000, windowsHide: true };
  // npm installs the CLI as vercel.cmd on Windows, which only a shell can start.
  const result =
    process.platform === "win32"
      ? spawnSync(["vercel", ...args].join(" "), { ...options, shell: true })
      : spawnSync("vercel", args, options);
  return result.status === 0;
}

export function handle(payload, env, now = state.nowSeconds(), release = releaseWithCli) {
  if (payload.reason === "clear") return null;
  const directory = state.dataDir(env);
  for (const marker of state.listMarkers(directory)) {
    if (marker.session_id !== payload.session_id || !state.isActive(marker, now)) continue;
    let released = false;
    try {
      released = release(marker.task_id);
    } catch {
      continue;
    }
    if (released) state.writeMarker(directory, { ...marker, released_at: now });
  }
  return null;
}

state.runHook(import.meta.url, handle);
