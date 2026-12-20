"""Stop hook: once per task, suggest wrapping up when the task folder has changed since the claim."""
import time

import board_state as state


def handle(payload, env, now=None):
    now = time.time() if now is None else now
    if payload.get("stop_hook_active"):
        return None
    directory = state.data_dir(env)
    for marker in state.list_markers(directory):
        if marker.get("session_id") != payload.get("session_id") or not state.is_active(marker, now):
            continue
        if marker.get("wrap_up_reminded") or not state.worktree_changed(marker):
            continue
        marker["wrap_up_reminded"] = True
        state.write_marker(directory, marker)
        return {"decision": "block", "reason": "If this task looks finished, ask the user whether to run /board:done; otherwise carry on."}
    return None


if __name__ == "__main__":
    state.run_hook(handle)
