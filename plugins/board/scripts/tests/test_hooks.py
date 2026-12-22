import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import board_state  # noqa: E402
import session_start  # noqa: E402
import post_tool_use  # noqa: E402
import stop  # noqa: E402
import session_end  # noqa: E402
from test_board_state import git, make_repo  # noqa: E402

NOW = 1_000_000.0


def marker(**overrides):
    base = {
        "task_id": "msg_1_1", "title": "Fix thing", "channel": "widgets/api", "repo": "acme/widgets",
        "session_id": "s1", "phase": "working", "lease_until": NOW + 3000, "epoch": 1, "claim_token": "t",
        "worktree_path": "", "branch": "main", "reminded_at": 0, "wrap_up_reminded": False,
    }
    base.update(overrides)
    return base


class HookCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.data = self.root / "data"
        self.repo = self.root / "widgets"
        self.repo.mkdir()
        make_repo(self.repo, "git@github.com:acme/widgets.git")
        self.env = {"CLAUDE_PLUGIN_DATA": str(self.data), "CLAUDE_PLUGIN_ROOT": "/plugin"}

    def tearDown(self):
        self.tmp.cleanup()

    def save(self, **overrides):
        data = marker(worktree_path=str(self.repo), head_at_claim=board_state.head_commit(self.repo), **overrides)
        board_state.write_marker(self.data, data)
        return data


class SessionStartTests(HookCase):
    def run_hook(self, cwd=None, session_id="s1"):
        payload = {"cwd": str(cwd or self.repo), "session_id": session_id, "source": "startup"}
        return session_start.handle(payload, self.env, NOW)

    def test_nothing_outside_git_repo(self):
        plain = self.root / "plain"
        plain.mkdir()
        self.assertIsNone(self.run_hook(plain))

    def test_project_cache_and_nudge(self):
        board_state.write_cache(self.data, "acme/widgets", {"fetched_at": NOW - 7200, "counts": {"ready": 2, "held": 1, "needs_you": 0, "done": 4}, "ready": [{"title": "A", "id": "msg_a"}]})
        text = self.run_hook()["hookSpecificOutput"]["additionalContext"]
        self.assertIn("widgets", text)
        self.assertIn("2 ready", text)
        self.assertIn("2h ago", text)
        self.assertIn("board:next", text)
        self.assertIn("BEFORE the first edit", text)

    def test_no_nudge_with_active_marker_in_folder(self):
        self.save()
        text = self.run_hook()["hookSpecificOutput"]["additionalContext"]
        self.assertNotIn("BEFORE the first edit", text)
        self.assertIn("board:done", text)
        self.assertIn("msg_1_1", text)

    def test_other_repo_marker_ignored(self):
        board_state.write_marker(self.data, marker(repo="acme/other", task_id="msg_x"))
        text = self.run_hook()["hookSpecificOutput"]["additionalContext"]
        self.assertNotIn("msg_x", text)

    def test_expired_claim_offers_reclaim(self):
        self.save(lease_until=NOW - 10)
        text = self.run_hook()["hookSpecificOutput"]["additionalContext"]
        self.assertIn("expired", text)
        self.assertIn("re-claim", text)

    def test_unsure_session_lists_and_asks(self):
        self.save(session_id="old-session")
        board_state.write_marker(self.data, marker(task_id="msg_2_1", session_id="other", worktree_path=str(self.repo)))
        text = self.run_hook(session_id="new").get("hookSpecificOutput", {}).get("additionalContext", "")
        self.assertIn("which one", text)

    def test_unmerged_task_branch_reports_trailers(self):
        base = subprocess.run(["git", "-C", str(self.repo), "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
        wt = self.root / "widgets-fix"
        git(self.repo, "worktree", "add", str(wt), "-b", "task/fix", base)
        git(self.repo, "config", "branch.task/fix.parent", base)
        (wt / "f.txt").write_text("x")
        git(wt, "add", ".")
        git(wt, "commit", "-q", "-m", "fix\n\nTask: msg_7_1")
        text = self.run_hook()["hookSpecificOutput"]["additionalContext"]
        self.assertIn("task/fix", text)
        self.assertIn("msg_7_1", text)

    def test_no_skill_body_in_output(self):
        text = self.run_hook()["hookSpecificOutput"]["additionalContext"]
        self.assertLess(len(text), 2000)


class PostToolUseTests(HookCase):
    def test_reminds_under_15_minutes_once(self):
        self.save(lease_until=NOW + 600)
        payload = {"session_id": "s1", "tool_name": "Edit"}
        first = post_tool_use.handle(payload, self.env, NOW)
        self.assertIn("renew", first["hookSpecificOutput"]["additionalContext"])
        self.assertIsNone(post_tool_use.handle(payload, self.env, NOW + 10))

    def test_silent_when_lease_long(self):
        self.save(lease_until=NOW + 3000)
        self.assertIsNone(post_tool_use.handle({"session_id": "s1"}, self.env, NOW))

    def test_ignores_other_sessions_marker(self):
        self.save(lease_until=NOW + 600)
        self.assertIsNone(post_tool_use.handle({"session_id": "other"}, self.env, NOW))

    def test_reminds_again_after_renew(self):
        self.save(lease_until=NOW + 600)
        post_tool_use.handle({"session_id": "s1"}, self.env, NOW)
        board_state.write_marker(self.data, {**board_state.read_marker(board_state.marker_path(self.data, "msg_1_1")), "lease_until": NOW + 4200, "reminded_at": 0})
        self.assertIsNotNone(post_tool_use.handle({"session_id": "s1"}, self.env, NOW + 3700))


class StopTests(HookCase):
    def test_blocks_once_when_worktree_changed(self):
        self.save()
        (self.repo / "new.txt").write_text("n")
        out = stop.handle({"session_id": "s1", "stop_hook_active": False}, self.env, NOW)
        self.assertEqual(out["decision"], "block")
        self.assertIn("board:done", out["reason"])
        self.assertIsNone(stop.handle({"session_id": "s1", "stop_hook_active": False}, self.env, NOW))

    def test_blocks_untracked_work_once(self):
        self.run_start()
        (self.repo / "new.txt").write_text("n")
        out = stop.handle({"session_id": "s1", "cwd": str(self.repo)}, self.env, NOW)
        self.assertEqual(out["decision"], "block")
        self.assertIn("board:add", out["reason"])
        self.assertIsNone(stop.handle({"session_id": "s1", "cwd": str(self.repo)}, self.env, NOW))

    def test_untracked_ignores_preexisting_changes(self):
        (self.repo / "dirty.txt").write_text("d")
        self.run_start()
        self.assertIsNone(stop.handle({"session_id": "s1", "cwd": str(self.repo)}, self.env, NOW))

    def test_untracked_silent_without_baseline(self):
        (self.repo / "new.txt").write_text("n")
        self.assertIsNone(stop.handle({"session_id": "s1", "cwd": str(self.repo)}, self.env, NOW))

    def run_start(self):
        session_start.handle({"cwd": str(self.repo), "session_id": "s1"}, self.env, NOW)

    def test_no_block_when_clean(self):
        self.save()
        self.assertIsNone(stop.handle({"session_id": "s1"}, self.env, NOW))

    def test_no_block_when_stop_hook_active(self):
        self.save()
        (self.repo / "new.txt").write_text("n")
        self.assertIsNone(stop.handle({"session_id": "s1", "stop_hook_active": True}, self.env, NOW))

    def test_no_block_without_active_marker(self):
        self.save(lease_until=NOW - 1)
        (self.repo / "new.txt").write_text("n")
        self.assertIsNone(stop.handle({"session_id": "s1"}, self.env, NOW))


class SessionEndTests(HookCase):
    def test_skips_on_clear(self):
        self.save()
        calls = []
        session_end.handle({"session_id": "s1", "reason": "clear"}, self.env, NOW, release=calls.append)
        self.assertEqual(calls, [])

    def test_releases_only_this_sessions_active_claims_and_keeps_markers(self):
        self.save()
        board_state.write_marker(self.data, marker(task_id="msg_2_1", session_id="other"))
        board_state.write_marker(self.data, marker(task_id="msg_3_1", lease_until=NOW - 5))
        calls = []
        session_end.handle({"session_id": "s1", "reason": "other"}, self.env, NOW, release=lambda tid: calls.append(tid) or True)
        self.assertEqual(calls, ["msg_1_1"])
        kept = board_state.read_marker(board_state.marker_path(self.data, "msg_1_1"))
        self.assertTrue(kept["released_at"])

    def test_release_failure_is_silent_and_keeps_active_marker(self):
        self.save()
        def boom(task_id):
            raise OSError("no cli")
        session_end.handle({"session_id": "s1", "reason": "other"}, self.env, NOW, release=boom)
        self.assertFalse(board_state.read_marker(board_state.marker_path(self.data, "msg_1_1")).get("released_at"))


if __name__ == "__main__":
    unittest.main()
