"""PreToolUse hook: refuse file edits in the project until this session holds a claimed, approved task."""
import time
from pathlib import Path

import board_state as state


def _in_project(target, repo):
    """True when the file belongs to the same repo (any worktree of it) and is not ignored by git."""
    folder = target.parent
    while not folder.is_dir() and folder != folder.parent:
        folder = folder.parent
    if state.repo_name(folder) != repo:
        return False
    return not state._git(folder, "check-ignore", str(target))


def handle(payload, env, now=None):
    now = time.time() if now is None else now
    session_id = payload.get("session_id")
    cwd = payload.get("cwd") or "."
    repo = state.repo_name(cwd)
    if not session_id or not repo:
        return None
    directory = state.data_dir(env)
    if state.read_session(directory, session_id).get("skip"):
        return None
    tool_input = payload.get("tool_input") or {}
    name = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not name or not _in_project(Path(cwd, name), repo):
        return None

    helper = state.helper_command(directory, env)
    claim = state.session_claim(directory, session_id)
    if claim is None:
        reason = (
            "No board task is claimed in this session, so this edit is blocked. Invoke the board:next skill to claim the "
            "matching task (it uses board:add when none fits), then retry. Only for an edit too small to be its own commit, "
            f"or when the board cannot be reached, allow edits for this turn and tell the user: {helper} skip "
            f'--session-id {session_id} --reason "<why>". Add --whole-session only if the user says not to track this session.'
        )
    elif not state.is_active(claim, now):
        reason = (
            f"The claim on board task {claim['task_id']} has expired, so this edit is blocked. Claim it again with "
            f"claim_board_task, then run: {helper} renew {claim['task_id']} --lease-until <now + 3600 as epoch seconds> "
            "--epoch <new> --token <new>, and retry."
        )
    elif claim.get("phase") != "working":
        reason = (
            f"Board task {claim['task_id']} is claimed but not approved, so this edit is blocked. Once the user has given a "
            f"go-ahead, run: {helper} phase {claim['task_id']} working, then retry. Otherwise ask for it now."
        )
    else:
        return None
    return {"hookSpecificOutput": {
        "hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason,
    }}


if __name__ == "__main__":
    state.run_hook(handle)
