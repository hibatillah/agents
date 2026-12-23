/**
 * Command line helper the board skills call so the agent never edits marker JSON by hand.
 *
 * Usage: board-marker.mjs [--data-dir DIR] write|renew|phase|pause|skip|show|delete|cache ...
 * Prints one JSON line.
 */
import fs from "node:fs";
import { parseArgs } from "node:util";

import * as state from "./board-state.mjs";

const text = { type: "string" };
// Per command: positional names, required options, optional options.
const COMMANDS = {
  write: [[], ["json"], []],
  renew: [["task_id"], ["lease-until"], ["epoch", "token"]],
  phase: [["task_id", "value"], [], []],
  pause: [["task_id"], ["reason"], []],
  skip: [[], ["session-id", "reason"], []],
  show: [["task_id"], [], []],
  delete: [["task_id"], [], []],
  cache: [[], ["repo", "json"], []],
};

function parse(argv) {
  const names = new Set(Object.values(COMMANDS).flatMap(([, required, optional]) => [...required, ...optional]));
  const options = Object.fromEntries(["data-dir", ...names].map((name) => [name, text]));
  const { values, positionals } = parseArgs({ args: argv, options, allowPositionals: true });
  const [command, ...rest] = positionals;
  if (!Object.hasOwn(COMMANDS, command ?? "")) {
    throw new Error(`unknown command ${command ?? "(none)"}; use one of ${Object.keys(COMMANDS).join(", ")}`);
  }
  const [fields, required, optional] = COMMANDS[command];
  if (rest.length !== fields.length) throw new Error(`${command} takes: ${fields.join(" ") || "no positional arguments"}`);
  const missing = required.filter((name) => values[name] === undefined);
  if (missing.length) throw new Error(`${command} needs ${missing.map((name) => `--${name}`).join(", ")}`);
  const extra = Object.keys(values).filter((name) => !["data-dir", ...required, ...optional].includes(name));
  if (extra.length) throw new Error(`${command} does not take ${extra.map((name) => `--${name}`).join(", ")}`);
  return { command, values, ...Object.fromEntries(fields.map((name, index) => [name, rest[index]])) };
}

function number(value, name) {
  const parsed = Number(value);
  if (value.trim() === "" || !Number.isFinite(parsed)) throw new Error(`--${name} must be a number, got ${value}`);
  return parsed;
}

function write(directory, marker, now) {
  if (!Array.isArray(marker.other_tasks)) {
    throw new Error(
      "other_tasks is missing. First create a board task (board:add) for every other big enough piece of work you know " +
        "about from this conversation, then pass their ids here, or [] when this task is the only one.",
    );
  }
  const made = { claimed_at: now, phase: "claimed", reminded_at: 0, ...marker };
  if (!("head_at_claim" in made) && made.worktree_path) made.head_at_claim = state.headCommit(made.worktree_path);
  state.writeMarker(directory, made);
  if (made.session_id) {
    const fields = { ran_next: true, worked: false, settling: false, skip: null, warned: null };
    state.updateSession(directory, made.session_id, fields);
  }
  return made;
}

function remove(directory, taskId) {
  const file = state.markerPath(directory, taskId);
  const marker = state.readMarker(file);
  fs.rmSync(file, { force: true });
  if (marker?.session_id && marker.worktree_path) {
    // Work after settling starts a fresh untracked-work baseline.
    const baseline = state.treeFingerprint(marker.worktree_path);
    state.updateSession(directory, marker.session_id, { baseline, worked: false, settling: false, warned: null });
  }
  const next = "No task is claimed now. If the user approved more tasks, claim the next one before you work on it.";
  return { deleted: taskId, next };
}

function change(directory, { command, values, task_id: taskId, value }) {
  const marker = state.readMarker(state.markerPath(directory, taskId));
  if (!marker) return { error: "no marker", task_id: taskId };
  if (command === "renew") {
    marker.lease_until = number(values["lease-until"], "lease-until");
    marker.reminded_at = 0;
    if (values.epoch !== undefined) marker.epoch = number(values.epoch, "epoch");
    if (values.token) marker.claim_token = values.token;
  } else if (command === "pause") {
    marker.paused_reason = values.reason;
    if (marker.session_id) state.updateSession(directory, marker.session_id, { worked: false });
  } else {
    if (!["claimed", "working"].includes(value)) throw new Error(`phase must be claimed or working, got ${value}`);
    marker.phase = value;
  }
  state.writeMarker(directory, marker);
  return marker;
}

/** Run one command and return its result as an object. */
export function run(argv) {
  const parsed = parse(argv);
  const { command, values } = parsed;
  const directory = values["data-dir"] || state.dataDir();
  const now = state.nowSeconds();
  switch (command) {
    case "write":
      return write(directory, JSON.parse(values.json), now);
    case "skip":
      state.updateSession(directory, values["session-id"], { skip: true, skip_reason: values.reason });
      return { skip: true, reason: values.reason };
    case "show":
      return state.readMarker(state.markerPath(directory, parsed.task_id));
    case "delete":
      return remove(directory, parsed.task_id);
    case "cache": {
      const data = { ...JSON.parse(values.json), fetched_at: now };
      state.writeCache(directory, values.repo, data);
      return data;
    }
    default:
      return change(directory, parsed);
  }
}

if (state.isMain(import.meta.url)) {
  try {
    console.log(JSON.stringify(run(process.argv.slice(2))));
  } catch (error) {
    // Surface a readable error to the calling agent.
    console.log(JSON.stringify({ error: error.message }));
    process.exitCode = 1;
  }
}
