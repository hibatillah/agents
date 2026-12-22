"""PostToolUse hook: record which board skills ran and that work happened, and remind once per lease to renew."""
import time

import board_state as state

WARN_SECONDS = 15 * 60


def _record(directory, payload):
    """Keep the facts the Stop hook needs: board skills used, and tool use on a task that is under way."""
    session_id = payload.get("session_id")
    if not session_id:
        return
    tool_input = payload.get("tool_input") or {}
    if payload.get("tool_name") == "Skill":
        field = {"board:next": "ran_next", "board:done": "settling"}.get(tool_input.get("skill"))
        if field:
            state.update_session(directory, session_id, **{field: True})
        return
    if "board_marker.py" in str(tool_input.get("command", "")):
        return
    claim = state.session_claim(directory, session_id)
    if claim and claim.get("phase") == "working" and not state.read_session(directory, session_id).get("worked"):
        state.update_session(directory, session_id, worked=True)


def handle(payload, env, now=None):
    now = time.time() if now is None else now
    directory = state.data_dir(env)
    _record(directory, payload)
    for marker in state.list_markers(directory):
        if marker.get("session_id") != payload.get("session_id") or not state.is_active(marker, now):
            continue
        remaining = marker["lease_until"] - now
        if remaining >= WARN_SECONDS or marker.get("reminded_at"):
            continue
        marker["reminded_at"] = now
        state.write_marker(directory, marker)
        helper = state.helper_command(directory, env)
        text = (
            f"The board claim for task {marker['task_id']} expires in {int(remaining // 60)} min. Renew it now: call "
            f"update_board_task_claim with action \"renew\", lease 3600, epoch {marker.get('epoch')}, as \"claude\" "
            f"(token is in the marker), then run: {helper} renew {marker['task_id']} --lease-until <now + 3600 as epoch seconds>."
        )
        return {"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": text}}
    return None


if __name__ == "__main__":
    state.run_hook(handle)
