import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

import { run } from "../board-marker.mjs";
import * as state from "../board-state.mjs";
import { makeRepo, tempDir } from "./helpers.mjs";

test("a corrupt or missing marker reads as null", (t) => {
  const root = tempDir(t);
  fs.writeFileSync(path.join(root, "bad.json"), "{not json");
  assert.equal(state.readMarker(path.join(root, "bad.json")), null);
  assert.equal(state.readMarker(path.join(root, "missing.json")), null);
});

test("a written marker is readable and listed, junk is skipped", (t) => {
  const root = tempDir(t);
  const marker = { task_id: "msg_1_0", lease_until: 100 };
  assert.deepEqual(state.readMarker(state.writeMarker(root, marker)), marker);
  fs.writeFileSync(path.join(root, "claims", "junk.json"), "{");
  assert.deepEqual(state.listMarkers(root), [marker]);
});

test("a claim is active until its lease ends", () => {
  assert.equal(state.isActive({ lease_until: 101 }, 100), true);
  assert.equal(state.isActive({ lease_until: 100 }, 100), false);
  assert.equal(state.isActive({}, 100), false);
});

test("the repo name comes from ssh and https remotes", (t) => {
  const root = tempDir(t);
  ["git@github.com:acme/widgets.git", "https://github.com/acme/widgets"].forEach((remote, index) => {
    const repo = makeRepo(path.join(root, `r${index}`), remote);
    assert.equal(state.repoName(repo), "acme/widgets");
    assert.equal(state.projectName(repo), "widgets");
  });
});

test("there is no repo name without git or a remote", (t) => {
  const root = tempDir(t);
  assert.equal(state.repoName(root), null);
  assert.equal(state.repoName(makeRepo(path.join(root, "r"))), null);
});

test("the cache is kept per repo", (t) => {
  const root = tempDir(t);
  state.writeCache(root, "acme/widgets", { counts: { ready: 2 } });
  assert.ok(fs.existsSync(path.join(root, "cache", "acme-widgets.json")));
  assert.equal(state.readCache(root, "acme/widgets").counts.ready, 2);
  assert.equal(state.readCache(root, "acme/other"), null);
});

test("the data directory must come from the environment", () => {
  assert.throws(() => state.dataDir({}), /CLAUDE_PLUGIN_DATA/);
  assert.equal(state.dataDir({ CLAUDE_PLUGIN_DATA: "/d" }), "/d");
});

test("the helper round-trips a marker", (t) => {
  const root = tempDir(t);
  const helper = (...args) => run(["--data-dir", root, ...args]);
  const marker = { task_id: "msg_9_0", title: "T", lease_until: 5000, session_id: "s1", other_tasks: [] };
  assert.equal(helper("write", "--json", JSON.stringify(marker)).phase, "claimed");
  helper("renew", "msg_9_0", "--lease-until", "9000", "--epoch", "2", "--token", "new");
  const shown = helper("show", "msg_9_0");
  assert.deepEqual([shown.lease_until, shown.reminded_at, shown.epoch, shown.claim_token], [9000, 0, 2, "new"]);
  helper("phase", "msg_9_0", "working");
  assert.equal(helper("show", "msg_9_0").phase, "working");
  assert.deepEqual(helper("delete", "msg_9_0"), { deleted: "msg_9_0" });
  assert.equal(helper("show", "msg_9_0"), null);
});

test("the helper saves the board summary with a time", (t) => {
  const root = tempDir(t);
  run(["--data-dir", root, "cache", "--repo", "acme/widgets", "--json", '{"counts":{"ready":1}}']);
  const cached = state.readCache(root, "acme/widgets");
  assert.equal(cached.counts.ready, 1);
  assert.ok(cached.fetched_at);
});

test("the helper refuses wrong input with a readable error", (t) => {
  const root = tempDir(t);
  const helper = (...args) => () => run(["--data-dir", root, ...args]);
  assert.throws(helper("write", "--json", '{"task_id":"msg_1_1"}'), /other_tasks/);
  assert.throws(helper("pause", "msg_1_1"), /--reason/);
  assert.throws(helper("nope"), /unknown command/);
  state.writeMarker(root, { task_id: "msg_1_1" });
  assert.throws(helper("phase", "msg_1_1", "started"), /claimed or working/);
  assert.throws(helper("renew", "msg_1_1", "--lease-until", "soon"), /must be a number/);
});

test("scripts run when started through a linked folder with spaces", (t) => {
  const root = tempDir(t);
  const scripts = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
  const link = path.join(root, "linked plugin");
  fs.symlinkSync(scripts, link, "junction");
  const result = spawnSync("node", [path.join(link, "board-marker.mjs"), "--data-dir", root, "show", "x"], { encoding: "utf8" });
  assert.equal(result.stdout.trim(), "null");
});
