import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

export const git = (cwd, ...args) => execFileSync("git", ["-C", cwd, ...args], { encoding: "utf8", stdio: "pipe" }).trim();

/** A temporary folder that is removed when the test ends. */
export function tempDir(t) {
  const root = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), "board-")));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  return root;
}

export function makeRepo(root, remote) {
  fs.mkdirSync(root, { recursive: true });
  git(root, "init", "-q");
  git(root, "config", "user.email", "t@example.com");
  git(root, "config", "user.name", "t");
  fs.writeFileSync(path.join(root, "a.txt"), "a");
  git(root, "add", ".");
  git(root, "commit", "-q", "-m", "init");
  if (remote) git(root, "remote", "add", "origin", remote);
  return root;
}
