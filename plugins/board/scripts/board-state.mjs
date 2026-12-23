/**
 * Shared local state for the board plugin: claim markers, per-repo cache, git helpers.
 *
 * Node built-ins only. Functions return safe defaults on error so hooks stay silent. Times are epoch seconds.
 */
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const nowSeconds = () => Date.now() / 1000;

export function dataDir(env = process.env) {
  if (!env.CLAUDE_PLUGIN_DATA) throw new Error("CLAUDE_PLUGIN_DATA is not set");
  return env.CLAUDE_PLUGIN_DATA;
}

function atomicWrite(file, data) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const temp = `${file}.${process.pid}.tmp`;
  fs.writeFileSync(temp, JSON.stringify(data, null, 2), "utf8");
  fs.renameSync(temp, file);
}

/** The JSON object in a file, or null when it is missing, corrupt or not an object. */
function readObject(file) {
  try {
    const data = JSON.parse(fs.readFileSync(file, "utf8"));
    return data && typeof data === "object" && !Array.isArray(data) ? data : null;
  } catch {
    return null;
  }
}

export const readMarker = readObject;

export const markerPath = (directory, taskId) => path.join(directory, "claims", `${taskId}.json`);

export function writeMarker(directory, marker) {
  const file = markerPath(directory, marker.task_id);
  atomicWrite(file, marker);
  return file;
}

export function listMarkers(directory) {
  const folder = path.join(directory, "claims");
  let names;
  try {
    names = fs.readdirSync(folder);
  } catch {
    return [];
  }
  return names
    .filter((name) => name.endsWith(".json"))
    .sort()
    .map((name) => readMarker(path.join(folder, name)))
    .filter(Boolean);
}

/** A claim is active while its lease is in the future and it was not released. */
export function isActive(marker, now = nowSeconds()) {
  return !marker.released_at && Number(marker.lease_until || 0) > now;
}

/** Trimmed stdout of a git command, or null when it fails. */
export function git(cwd, ...args) {
  const result = spawnSync("git", ["-C", String(cwd), ...args], {
    encoding: "utf8",
    timeout: 5000,
    maxBuffer: 64 * 1024 * 1024,
    windowsHide: true,
  });
  return result.status === 0 ? result.stdout.trim() : null;
}

/** 'owner/name' from the origin remote, or null. */
export function repoName(cwd) {
  const match = git(cwd, "remote", "get-url", "origin")?.match(/[:/]([^/:]+)\/([^/]+?)(?:\.git)?\/?$/);
  return match ? `${match[1]}/${match[2]}` : null;
}

export const projectName = (cwd) => repoName(cwd)?.split("/")[1] ?? null;

export const headCommit = (cwd) => git(cwd, "rev-parse", "HEAD");

export const gitToplevel = (cwd) => git(cwd, "rev-parse", "--show-toplevel");

/** Cheap identity of the working tree: HEAD plus the porcelain status. Null outside a repo. */
export function treeFingerprint(cwd) {
  const head = headCommit(cwd);
  return head === null ? null : `${head}\n${git(cwd, "status", "--porcelain") ?? ""}`;
}

function sessionPath(directory, sessionId) {
  const safe = String(sessionId || "unknown").replace(/[^A-Za-z0-9_.-]/g, "_");
  return path.join(directory, "sessions", `${safe}.json`);
}

export const readSession = (directory, sessionId) => readObject(sessionPath(directory, sessionId)) ?? {};

/**
 * Merge fields into the per-session state file.
 *
 * Fields: baseline (tree at start), ran_next, worked (tool use since the last pause), settling (board:done ran
 * this turn), stop_blocks and plan_reminded (this turn), warned (last edit warning), skip and skip_reason.
 */
export function updateSession(directory, sessionId, fields) {
  const data = { ...readSession(directory, sessionId), ...fields };
  atomicWrite(sessionPath(directory, sessionId), data);
  return data;
}

/** This session's unsettled claim, expired or not, or null. Settling deletes the marker. */
export function sessionClaim(directory, sessionId) {
  if (!sessionId) return null;
  const lease = (marker) => Number(marker.lease_until || 0);
  return listMarkers(directory)
    .filter((marker) => marker.session_id === sessionId && !marker.released_at)
    .reduce((best, marker) => (best === null || lease(marker) > lease(best) ? marker : best), null);
}

export const helperCommand = (directory, env) =>
  `node "${env.CLAUDE_PLUGIN_ROOT}/scripts/board-marker.mjs" --data-dir "${directory}"`;

const cachePath = (directory, repo) => path.join(directory, "cache", `${repo.replaceAll("/", "-")}.json`);

export const readCache = (directory, repo) => readObject(cachePath(directory, repo));

export const writeCache = (directory, repo, cache) => atomicWrite(cachePath(directory, repo), cache);

/** What to do when work is about to run, or has run, without a claim. Shared so every hook says the same. */
export const CLAIM_FIRST =
  "claim it with claim_board_task, save the claim with the board helper (write, then phase working), do the work, then run " +
  "board:done. For several tasks repeat this for each one, in order: claim, work, board:done, next. The board:next skill " +
  "has the exact steps; invoke it again if they are not in front of you.";

/** Warning for changes made without a claim, from the edit tools or the shell. */
export const UNTRACKED =
  "Warning: files are changing but no board task is claimed. The work is allowed. If it belongs to a task on the board, " +
  `do this now, before the next change: ${CLAIM_FIRST} If it belongs to none, carry on, tell the user in one line that it ` +
  "is not tracked, and offer board:add.";

/** Hook output that adds text to the agent's context. */
export const context = (hookEventName, additionalContext) => ({
  hookSpecificOutput: { hookEventName, additionalContext },
});

/** True when the module was started directly. Compares real paths, since a plugin folder can be a link. */
export function isMain(moduleUrl) {
  try {
    return fs.realpathSync.native(process.argv[1]) === fs.realpathSync.native(fileURLToPath(moduleUrl));
  } catch {
    return false;
  }
}

/** Read the hook payload from stdin and print handle(payload, env) as JSON. A hook never fails the session. */
export function runHook(moduleUrl, handle) {
  if (!isMain(moduleUrl)) return;
  try {
    const output = handle(JSON.parse(fs.readFileSync(0, "utf8") || "{}"), process.env);
    if (output) process.stdout.write(`${JSON.stringify(output)}\n`);
  } catch {
    // Stay silent: a broken hook must not get in the user's way.
  }
}
