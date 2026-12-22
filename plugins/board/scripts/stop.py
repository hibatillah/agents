"""Stop hook: keep the agent on the board.

Two checks, each fires at most once so the session can always end:
- A claim is active and the task folder changed: post progress and settle with /board:done.
- No claim, but the tree changed since the session began: the work is untracked, so record it.
"""
import time

import board_state as state

WRAP_UP = (
    "Board task {task_id} \"{title}\" is still claimed and the folder has changed. Before you stop: post what was done "
    "or decided with reply_to_board_thread. If the task is finished, ask the user whether to run board:done; "
    "if not, say what is left."
)
UNTRACKED = (
    "Files changed in this session but no board task is claimed, so the work is not tracked. Before you stop: "
    "invoke board:add to record what was done as a task (confirm with the user), then settle it with board:done. "
    "If this was only an experiment the user does not want on the board, say so in one line and stop."
)


def handle(payload, env, now=None):
    now = time.time() if now is None else now
    if payload.get("stop_hook_active"):
        return None
    directory = state.data_dir(env)
    session_id = payload.get("session_id")
    mine = [m for m in state.list_markers(directory) if m.get("session_id") == session_id and state.is_active(m, now)]
    for marker in mine:
        if marker.get("wrap_up_reminded") or not state.worktree_changed(marker):
            continue
        marker["wrap_up_reminded"] = True
        state.write_marker(directory, marker)
        return {"decision": "block", "reason": WRAP_UP.format(task_id=marker.get("task_id"), title=marker.get("title"))}
    if mine or not session_id:
        return None
    session = state.read_session(directory, session_id)
    baseline = session.get("baseline")
    if session.get("untracked_reminded") or baseline is None:
        return None
    current = state.tree_fingerprint(payload.get("cwd") or ".")
    if current is None or current == baseline:
        return None
    state.update_session(directory, session_id, untracked_reminded=True)
    return {"decision": "block", "reason": UNTRACKED}


if __name__ == "__main__":
    state.run_hook(handle)
