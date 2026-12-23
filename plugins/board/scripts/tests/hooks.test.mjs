import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { describe, test } from "node:test";
import { fileURLToPath } from "node:url";

import { run } from "../board-marker.mjs";
import * as state from "../board-state.mjs";
import { handle as postToolUse } from "../../hooks/post-tool-use.mjs";
import { handle as preToolUse } from "../../hooks/pre-tool-use.mjs";
import { handle as sessionEnd } from "../../hooks/session-end.mjs";
import { handle as sessionStart } from "../../hooks/session-start.mjs";
import { handle as stopHook, MAX_BLOCKS } from "../../hooks/stop.mjs";
import { handle as userPromptSubmit } from "../../hooks/user-prompt-submit.mjs";
import { git, makeRepo, tempDir } from "./helpers.mjs";

const NOW = 1_000_000;
const contextOf = (output) => output?.hookSpecificOutput.additionalContext ?? null;

const marker = (fields = {}) => ({
  task_id: "msg_1_1", title: "Fix thing", channel: "widgets/api", repo: "acme/widgets", session_id: "s1",
  phase: "working", lease_until: NOW + 3000, epoch: 1, claim_token: "t", worktree_path: "", branch: "main",
  reminded_at: 0, ...fields,
});

/** A repo, a data folder, and one short function per hook, all for session s1. */
function setup(t) {
  const root = tempDir(t);
  const data = path.join(root, "data");
  const repo = makeRepo(path.join(root, "widgets"), "git@github.com:acme/widgets.git");
  const env = { CLAUDE_PLUGIN_DATA: data, CLAUDE_PLUGIN_ROOT: "/plugin" };
  const base = { session_id: "s1", cwd: repo };
  return {
    root, data, repo, env,
    file: (name, text = "n") => fs.writeFileSync(path.join(repo, name), text),
    save: (fields) => state.writeMarker(data, marker({ worktree_path: repo, ...fields })),
    session: (fields) => state.updateSession(data, "s1", fields),
    helper: (...args) => run(["--data-dir", data, ...args]),
    start: (fields) => contextOf(sessionStart({ ...base, ...fields }, env, NOW)),
    submit: (prompt = "hi") => contextOf(userPromptSubmit({ ...base, prompt }, env)),
    edit: (file_path = path.join(repo, "new", "f.txt")) =>
      preToolUse({ ...base, tool_name: "Write", tool_input: { file_path } }, env, NOW),
    tool: (tool_name = "Edit", tool_input = {}, now = NOW) =>
      contextOf(postToolUse({ ...base, tool_name, tool_input }, env, now)),
    stop: (fields) => stopHook({ ...base, ...fields }, env),
  };
}

describe("SessionStart", () => {
  test("is silent outside a git repo", (t) => {
    const s = setup(t);
    assert.equal(s.start({ cwd: s.root }), null);
  });

  test("shows the project and the cached summary, and requires board:next", (t) => {
    const s = setup(t);
    const counts = { ready: 2, held: 1, needs_you: 0, done: 4 };
    state.writeCache(s.data, "acme/widgets", { fetched_at: NOW - 7200, counts, ready: [{ title: "A", id: "msg_a" }] });
    const text = s.start();
    for (const part of ["widgets", "2 ready", "2h ago", "A (msg_a)", "REQUIRED FIRST ACTION"]) assert.ok(text.includes(part), part);
    assert.ok(text.length < 2000);
  });

  test("continues a held task instead", (t) => {
    const s = setup(t);
    s.save();
    const text = s.start();
    assert.doesNotMatch(text, /REQUIRED FIRST ACTION/);
    assert.match(text, /board:done/);
    assert.match(text, /msg_1_1/);
  });

  test("ignores claims of other repos", (t) => {
    const s = setup(t);
    s.save({ repo: "acme/other", task_id: "msg_x" });
    assert.doesNotMatch(s.start({ session_id: "s2" }), /msg_x/);
  });

  test("offers to re-claim an expired task", (t) => {
    const s = setup(t);
    s.save({ lease_until: NOW - 10 });
    assert.match(s.start(), /expired.*re-claim/s);
  });

  test("asks which claim to resume when none is this session's", (t) => {
    const s = setup(t);
    s.save({ session_id: "old" });
    s.save({ session_id: "other", task_id: "msg_2_1" });
    assert.match(s.start(), /which one/);
  });

  test("reports unmerged task branches with their trailers", (t) => {
    const s = setup(t);
    const parent = git(s.repo, "branch", "--show-current");
    const worktree = path.join(s.root, "widgets-fix");
    git(s.repo, "worktree", "add", worktree, "-b", "task/fix", parent);
    git(s.repo, "config", "branch.task/fix.parent", parent);
    git(worktree, "commit", "-q", "--allow-empty", "-m", "fix\n\nTask: msg_7_1");
    assert.match(s.start(), /task\/fix has 1 commit\(s\).*msg_7_1/);
  });

  test("still requires board:next in a repo without a remote", (t) => {
    const s = setup(t);
    assert.match(s.start({ cwd: makeRepo(path.join(s.root, "fresh")) }), /no origin remote.*board:next/s);
  });

  test("after board:next ran, says that board work starts with a claim", (t) => {
    const s = setup(t);
    s.session({ ran_next: true });
    assert.doesNotMatch(s.start(), /REQUIRED FIRST ACTION/);
    assert.match(s.start({ source: "compact" }), /claim_board_task/);
  });
});

describe("UserPromptSubmit", () => {
  test("reminds until board:next has run", (t) => {
    const s = setup(t);
    assert.match(s.submit(), /has not been read/);
    assert.match(s.submit(), /has not been read/);
    s.tool("Skill", { skill: "board:next" });
    assert.match(s.submit("yes, do all of them"), /claiming is the first step/);
  });

  test("a typed command counts", (t) => {
    const s = setup(t);
    assert.equal(s.submit("/board:next"), null);
    assert.doesNotMatch(s.submit(), /has not been read/);
  });

  test("skip silences it", (t) => {
    const s = setup(t);
    s.session({ skip: true });
    assert.equal(s.submit(), null);
  });

  test("sends new work to the board while a task is claimed", (t) => {
    const s = setup(t);
    s.save();
    assert.match(s.submit("also do B and C"), /board:add/);
  });
});

describe("PreToolUse", () => {
  test("warns once without a claim and never decides a permission", (t) => {
    const s = setup(t);
    const output = s.edit();
    assert.deepEqual(Object.keys(output), ["hookSpecificOutput"]);
    assert.deepEqual(Object.keys(output.hookSpecificOutput), ["hookEventName", "additionalContext"]);
    assert.match(contextOf(output), /work is allowed/);
    assert.equal(s.edit(), null);
  });

  test("another session's claim does not count", (t) => {
    const s = setup(t);
    s.save({ session_id: "other" });
    assert.match(contextOf(s.edit()), /no board task is claimed/);
  });

  test("warns about an unapproved or expired claim only", (t) => {
    const s = setup(t);
    s.save({ phase: "claimed" });
    assert.match(contextOf(s.edit()), /not marked as started/);
    s.save({ lease_until: NOW - 1 });
    assert.match(contextOf(s.edit()), /expired/);
    s.save();
    assert.equal(s.edit(), null);
  });

  test("ignores files outside the repo and git-ignored files", (t) => {
    const s = setup(t);
    assert.equal(s.edit(path.join(s.root, "notes.md")), null);
    s.file(".gitignore", "tmp/\n");
    assert.equal(s.edit(path.join(s.repo, "tmp", "x.txt")), null);
  });

  test("skip silences it", (t) => {
    const s = setup(t);
    s.helper("skip", "--session-id", "s1", "--reason", "typo");
    assert.equal(s.edit(), null);
  });
});

describe("PostToolUse", () => {
  test("reminds to renew once per lease", (t) => {
    const s = setup(t);
    s.save({ lease_until: NOW + 600 });
    assert.match(s.tool(), /expires in 10 min.*renew/s);
    assert.equal(s.tool("Edit", {}, NOW + 10), null);
    s.helper("renew", "msg_1_1", "--lease-until", String(NOW + 4200));
    assert.equal(s.tool("Edit", {}, NOW + 20), null);
    assert.ok(s.tool("Edit", {}, NOW + 3700));
  });

  test("ignores another session's lease", (t) => {
    const s = setup(t);
    s.save({ lease_until: NOW + 600, session_id: "other" });
    assert.equal(s.tool(), null);
  });

  test("warns once when a shell command changed files without a claim", (t) => {
    for (const shell of ["Bash", "PowerShell"]) {
      const s = setup(t);
      s.start();
      assert.equal(s.tool(shell, { command: "ls" }), null);
      s.file("new.txt");
      assert.match(s.tool(shell, { command: "sed" }), /no board task is claimed/);
      assert.equal(s.tool(shell, { command: "sed" }), null);
    }
  });

  test("does not warn about shell changes with a claim or when skipped", (t) => {
    const s = setup(t);
    s.start();
    s.file("new.txt");
    s.session({ skip: true });
    assert.equal(s.tool("Bash", { command: "sed" }), null);
    s.session({ skip: null });
    s.save();
    assert.equal(s.tool("Bash", { command: "sed" }), null);
  });

  test("sends a to-do list to the board once per turn", (t) => {
    const s = setup(t);
    assert.match(s.tool("TaskCreate"), /board:add/);
    assert.equal(s.tool("TaskCreate"), null);
    s.submit();
    assert.ok(s.tool("TaskCreate"));
  });
});

describe("Stop", () => {
  test("blocks a worked task up to the limit, then lets go with a notice", (t) => {
    const s = setup(t);
    s.save();
    s.tool();
    for (let i = 0; i < MAX_BLOCKS; i++) {
      const output = s.stop({ stop_hook_active: true });
      assert.equal(output.decision, "block");
      assert.match(output.reason, /board:done/);
    }
    assert.deepEqual(Object.keys(s.stop()), ["systemMessage"]);
  });

  test("board:done lets the turn end, until the next prompt", (t) => {
    const s = setup(t);
    s.save();
    s.tool();
    s.tool("Skill", { skill: "board:done" });
    s.tool("Bash", { command: "git log" });
    assert.equal(s.stop(), null);
    s.submit("also fix B");
    assert.equal(s.stop().decision, "block");
  });

  test("a pause lets the turn end, until more work", (t) => {
    const s = setup(t);
    s.save();
    s.tool();
    s.helper("pause", "msg_1_1", "--reason", "waiting for an answer");
    s.tool("Bash", { command: `${state.helperCommand(s.data, s.env)} pause msg_1_1` });
    assert.equal(s.stop(), null);
    s.tool();
    assert.equal(s.stop().decision, "block");
  });

  test("is silent before approval and without work", (t) => {
    const s = setup(t);
    s.save({ phase: "claimed" });
    s.tool("Bash", { command: "ls" });
    assert.equal(s.stop(), null);
    s.save();
    assert.equal(s.stop(), null);
  });

  test("an expired claim must still be settled", (t) => {
    const s = setup(t);
    s.save({ lease_until: NOW - 1 });
    s.tool();
    assert.equal(s.stop().decision, "block");
  });

  test("waits for background work", (t) => {
    const s = setup(t);
    s.save();
    s.tool();
    assert.equal(s.stop({ background_tasks: [{ id: "x" }] }), null);
    assert.equal(s.stop({ background_tasks: [] }).decision, "block");
  });

  test("a settled task is not reported as untracked", (t) => {
    const s = setup(t);
    s.start();
    s.save();
    s.file("new.txt");
    s.helper("delete", "msg_1_1");
    assert.equal(s.stop(), null);
  });

  test("shows one notice for untracked changes and never blocks", (t) => {
    const s = setup(t);
    s.file("dirty.txt");
    s.start();
    assert.equal(s.stop(), null);
    s.file("new.txt");
    assert.deepEqual(Object.keys(s.stop()), ["systemMessage"]);
    s.file("new2.txt");
    assert.equal(s.stop(), null);
  });
});

describe("Stop with ready tasks and no claim", () => {
  const ready = (s) => state.writeCache(s.data, "acme/widgets", { ready: [{ title: "A", id: "msg_a" }] });

  test("asks once per change to settle the board, also after a warning", (t) => {
    const s = setup(t);
    ready(s);
    s.start();
    assert.equal(s.stop(), null);
    s.edit();
    s.file("new.txt");
    const output = s.stop();
    assert.equal(output.decision, "block");
    assert.match(output.reason, /A \(msg_a\)/);
    assert.equal(s.stop({ stop_hook_active: true }), null);
  });

  test("skip silences it", (t) => {
    const s = setup(t);
    ready(s);
    s.start();
    s.session({ skip: true });
    s.file("new.txt");
    assert.equal(s.stop(), null);
  });
});

describe("SessionEnd", () => {
  const end = (s, release, reason = "other") => sessionEnd({ session_id: "s1", reason }, s.env, NOW, release);

  test("keeps claims on /clear", (t) => {
    const s = setup(t);
    s.save();
    end(s, () => assert.fail("released"), "clear");
  });

  test("releases only this session's active claims and keeps the markers", (t) => {
    const s = setup(t);
    s.save();
    s.save({ task_id: "msg_2_1", session_id: "other" });
    s.save({ task_id: "msg_3_1", lease_until: NOW - 5 });
    const calls = [];
    end(s, (id) => calls.push(id));
    assert.deepEqual(calls, ["msg_1_1"]);
    assert.ok(s.helper("show", "msg_1_1").released_at);
  });

  test("a failed release leaves the claim to lapse", (t) => {
    const s = setup(t);
    s.save();
    end(s, () => {
      throw new Error("no cli");
    });
    end(s, () => false);
    assert.equal(s.helper("show", "msg_1_1").released_at, undefined);
  });
});

test("every hook in hooks.json starts, answers in JSON or not at all, and survives bad input", (t) => {
  const s = setup(t);
  const plugin = path.dirname(path.dirname(path.dirname(fileURLToPath(import.meta.url))));
  const { hooks } = JSON.parse(fs.readFileSync(path.join(plugin, "hooks", "hooks.json"), "utf8"));
  const env = { ...process.env, ...s.env, CLAUDE_PLUGIN_ROOT: plugin };
  const payload = JSON.stringify({ session_id: "s1", cwd: s.repo, prompt: "perbaiki é 文", reason: "clear", tool_input: {} });
  for (const [event, groups] of Object.entries(hooks)) {
    const script = groups[0].hooks[0].command.match(/hooks\/([\w-]+\.mjs)/)[1];
    for (const input of [payload, "not json", ""]) {
      const result = spawnSync("node", [path.join(plugin, "hooks", script)], { input, env, encoding: "utf8" });
      assert.equal(result.status, 0, event);
      assert.equal(result.stderr, "", event);
      if (result.stdout) JSON.parse(result.stdout);
      if (input === payload && event === "SessionStart") assert.match(result.stdout, /REQUIRED FIRST ACTION/);
    }
  }
});
