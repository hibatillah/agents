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
import pre_tool_use  # noqa: E402
import stop  # noqa: E402
import user_prompt_submit  # noqa: E402
import board_marker  # noqa: E402
import session_end  # noqa: E402
from test_board_state import git, make_repo  # noqa: E402

NOW = 1_000_000.0


def marker(**overrides):
    base = {
        "task_id": "msg_1_1", "title": "Fix thing", "channel": "widgets/api", "repo": "acme/widgets",
        "session_id": "s1", "phase": "working", "lease_until": NOW + 3000, "epoch": 1, "claim_token": "t",
        "worktree_path": "", "branch": "main", "reminded_at": 0,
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
        self.assertIn("REQUIRED FIRST ACTION", text)

    def test_no_nudge_with_active_marker_in_folder(self):
        self.save()
        text = self.run_hook()["hookSpecificOutput"]["additionalContext"]
        self.assertNotIn("REQUIRED FIRST ACTION", text)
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


    def test_git_repo_without_remote_still_starts_with_next(self):
        fresh = self.root / "fresh"
        fresh.mkdir()
        make_repo(fresh)
        text = self.run_hook(fresh)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("no origin remote", text)
        self.assertIn("board:next", text)

    def test_not_repeated_after_next_ran(self):
        board_state.update_session(self.data, "s1", ran_next=True)
        self.assertNotIn("REQUIRED FIRST ACTION", self.run_hook()["hookSpecificOutput"]["additionalContext"])


class UserPromptTests(HookCase):
    def submit(self, prompt="hi"):
        return user_prompt_submit.handle({"session_id": "s1", "cwd": str(self.repo), "prompt": prompt}, self.env)

    def test_reminds_until_next_ran(self):
        self.assertIsNotNone(self.submit())
        self.assertIsNotNone(self.submit())
        post_tool_use.handle({"session_id": "s1", "tool_name": "Skill", "tool_input": {"skill": "board:next"}}, self.env, NOW)
        self.assertIsNone(self.submit())

    def test_typed_command_counts(self):
        self.assertIsNone(self.submit("/board:next"))
        self.assertIsNone(self.submit())

    def test_turn_skip_expires_but_session_skip_stays(self):
        board_state.update_session(self.data, "s1", ran_next=True, skip="turn")
        self.submit()
        self.assertIsNone(board_state.read_session(self.data, "s1")["skip"])
        board_state.update_session(self.data, "s1", skip="session")
        self.submit()
        self.assertEqual(board_state.read_session(self.data, "s1")["skip"], "session")


    def test_claimed_task_points_new_work_at_the_board(self):
        self.save()
        self.assertIn("board:add", self.submit("also do B and C")["hookSpecificOutput"]["additionalContext"])


class PreToolUseTests(HookCase):
    def edit(self, path=None):
        payload = {"session_id": "s1", "cwd": str(self.repo), "tool_name": "Write", "tool_input": {"file_path": str(path or self.repo / "new" / "f.txt")}}
        out = pre_tool_use.handle(payload, self.env, NOW)
        return out and out["hookSpecificOutput"]["permissionDecisionReason"]

    def test_denied_without_claim(self):
        self.assertIn("board:next", self.edit())

    def test_other_sessions_claim_does_not_count(self):
        self.save(session_id="other")
        self.assertIn("No board task", self.edit())

    def test_needs_approval_and_live_lease(self):
        self.save(phase="claimed")
        self.assertIn("not approved", self.edit())
        self.save(lease_until=NOW - 1)
        self.assertIn("expired", self.edit())
        self.save()
        self.assertIsNone(self.edit())

    def test_outside_repo_and_ignored_files_allowed(self):
        self.assertIsNone(self.edit(self.root / "notes.md"))
        (self.repo / ".gitignore").write_text("tmp/\n")
        self.assertIsNone(self.edit(self.repo / "tmp" / "x.txt"))

    def test_skip_allows_edit(self):
        board_marker.run(["--data-dir", str(self.data), "skip", "--session-id", "s1", "--reason", "typo"])
        self.assertIsNone(self.edit())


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


    def test_plan_reminder_once_per_turn(self):
        payload = {"session_id": "s1", "cwd": str(self.repo), "tool_name": "TaskCreate"}
        self.assertIn("board:add", post_tool_use.handle(payload, self.env, NOW)["hookSpecificOutput"]["additionalContext"])
        self.assertIsNone(post_tool_use.handle(payload, self.env, NOW))
        user_prompt_submit.handle({"session_id": "s1", "cwd": str(self.repo), "prompt": "x"}, self.env)
        self.assertIsNotNone(post_tool_use.handle(payload, self.env, NOW))

    def test_marker_needs_other_tasks(self):
        with self.assertRaisesRegex(ValueError, "other_tasks"):
            board_marker.run(["--data-dir", str(self.data), "write", "--json", '{"task_id": "msg_1_1"}'])


class StopTests(HookCase):
    def tool(self, name="Edit", **tool_input):
        post_tool_use.handle({"session_id": "s1", "tool_name": name, "tool_input": tool_input}, self.env, NOW)

    def stop(self, **extra):
        return stop.handle({"session_id": "s1", "cwd": str(self.repo), **extra}, self.env)

    def helper(self, *args):
        board_marker.run(["--data-dir", str(self.data), *args])

    def start(self):
        session_start.handle({"cwd": str(self.repo), "session_id": "s1"}, self.env, NOW)

    def test_worked_task_blocks_until_limit(self):
        self.save()
        self.tool()
        for _ in range(stop.MAX_BLOCKS):
            out = self.stop(stop_hook_active=True)
            self.assertEqual(out["decision"], "block")
            self.assertIn("board:done", out["reason"])
        self.assertNotIn("decision", self.stop())

    def test_done_lets_the_turn_end_until_next_prompt(self):
        self.save()
        self.tool()
        self.tool("Skill", skill="board:done")
        self.tool("Bash", command="git log")
        self.assertIsNone(self.stop())
        user_prompt_submit.handle({"session_id": "s1", "cwd": str(self.repo), "prompt": "also fix B"}, self.env)
        self.assertEqual(self.stop()["decision"], "block")

    def test_pause_lets_the_turn_end_until_more_work(self):
        self.save()
        self.tool()
        self.helper("pause", "msg_1_1", "--reason", "waiting for an answer")
        self.tool("Bash", command="python3 board_marker.py pause msg_1_1")
        self.assertIsNone(self.stop())
        self.tool()
        self.assertEqual(self.stop()["decision"], "block")

    def test_silent_before_approval_and_without_work(self):
        self.save(phase="claimed")
        self.tool("Bash", command="ls")
        self.assertIsNone(self.stop())
        self.save()
        self.assertIsNone(self.stop())

    def test_expired_claim_still_must_settle(self):
        self.save(lease_until=NOW - 1)
        self.tool()
        self.assertEqual(self.stop()["decision"], "block")

    def test_silent_while_background_work_runs(self):
        self.save()
        self.tool()
        self.assertIsNone(self.stop(background_tasks=[{"id": "x"}]))

    def test_settled_task_is_not_reported_as_untracked(self):
        self.start()
        self.save()
        (self.repo / "new.txt").write_text("n")
        self.helper("delete", "msg_1_1")
        self.assertIsNone(self.stop())

    def test_untracked_change_reported_once(self):
        (self.repo / "dirty.txt").write_text("d")
        self.start()
        self.assertIsNone(self.stop())
        (self.repo / "new.txt").write_text("n")
        self.assertIn("board:add", self.stop()["reason"])
        self.assertIsNone(self.stop())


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
