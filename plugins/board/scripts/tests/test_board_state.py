import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import board_state  # noqa: E402
import board_marker  # noqa: E402


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


def make_repo(root, remote=None):
    git(root, "init", "-q")
    git(root, "config", "user.email", "t@example.com")
    git(root, "config", "user.name", "t")
    (Path(root) / "a.txt").write_text("a")
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "init")
    if remote:
        git(root, "remote", "add", "origin", remote)


class StateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_corrupt_marker_returns_none(self):
        bad = self.root / "bad.json"
        bad.write_text("{not json")
        self.assertIsNone(board_state.read_marker(bad))
        self.assertIsNone(board_state.read_marker(self.root / "missing.json"))

    def test_write_marker_is_readable_and_listed(self):
        marker = {"task_id": "msg_1_0", "lease_until": 100}
        path = board_state.write_marker(self.root, marker)
        self.assertEqual(board_state.read_marker(path), marker)
        (self.root / "claims" / "junk.json").write_text("{")
        self.assertEqual(board_state.list_markers(self.root), [marker])

    def test_is_active_boundary(self):
        self.assertTrue(board_state.is_active({"lease_until": 101}, 100))
        self.assertFalse(board_state.is_active({"lease_until": 100}, 100))
        self.assertFalse(board_state.is_active({}, 100))

    def test_repo_from_ssh_and_https_remote(self):
        for remote in ("git@github.com:acme/widgets.git", "https://github.com/acme/widgets"):
            repo = self.root / remote.replace("/", "_").replace(":", "_")
            repo.mkdir()
            make_repo(repo, remote)
            self.assertEqual(board_state.repo_name(repo), "acme/widgets")
            self.assertEqual(board_state.project_name(repo), "widgets")

    def test_repo_none_without_remote_or_git(self):
        plain = self.root / "plain"
        plain.mkdir()
        self.assertIsNone(board_state.repo_name(plain))
        repo = self.root / "norem"
        repo.mkdir()
        make_repo(repo)
        self.assertIsNone(board_state.repo_name(repo))

    def test_worktree_changed_on_dirty_and_new_commit(self):
        repo = self.root / "r"
        repo.mkdir()
        make_repo(repo)
        head = board_state.head_commit(repo)
        marker = {"worktree_path": str(repo), "head_at_claim": head}
        self.assertFalse(board_state.worktree_changed(marker))
        (repo / "b.txt").write_text("b")
        self.assertTrue(board_state.worktree_changed(marker))
        git(repo, "add", ".")
        git(repo, "commit", "-q", "-m", "b")
        self.assertTrue(board_state.worktree_changed(marker))

    def test_worktree_changed_false_when_path_missing(self):
        self.assertFalse(board_state.worktree_changed({"worktree_path": str(self.root / "gone"), "head_at_claim": "x"}))

    def test_cache_roundtrip_uses_repo_file_name(self):
        board_state.write_cache(self.root, "acme/widgets", {"counts": {"ready": 2}})
        self.assertTrue((self.root / "cache" / "acme-widgets.json").exists())
        self.assertEqual(board_state.read_cache(self.root, "acme/widgets")["counts"]["ready"], 2)
        self.assertIsNone(board_state.read_cache(self.root, "acme/other"))

    def test_data_dir_requires_env(self):
        with self.assertRaises(RuntimeError):
            board_state.data_dir({})
        self.assertEqual(board_state.data_dir({"CLAUDE_PLUGIN_DATA": str(self.root)}), self.root)


class MarkerCliTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = lambda *a: json.loads(board_marker.run(["--data-dir", tmp, *a]))
            made = run("write", "--json", json.dumps({"task_id": "msg_9_0", "title": "T", "lease_until": 5000, "session_id": "s1"}))
            self.assertEqual(made["phase"], "claimed")
            self.assertFalse(made["wrap_up_reminded"])
            run("renew", "msg_9_0", "--lease-until", "9000")
            shown = run("show", "msg_9_0")
            self.assertEqual(shown["lease_until"], 9000)
            self.assertEqual(shown["reminded_at"], 0)
            run("phase", "msg_9_0", "working")
            self.assertEqual(run("show", "msg_9_0")["phase"], "working")
            self.assertEqual(run("delete", "msg_9_0"), {"deleted": "msg_9_0"})
            self.assertEqual(run("show", "msg_9_0"), None)

    def test_cache_command_writes_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            board_marker.run(["--data-dir", tmp, "cache", "--repo", "acme/widgets", "--json", json.dumps({"counts": {"ready": 1}})])
            cached = board_state.read_cache(Path(tmp), "acme/widgets")
            self.assertEqual(cached["counts"]["ready"], 1)
            self.assertIn("fetched_at", cached)


if __name__ == "__main__":
    unittest.main()
