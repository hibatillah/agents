"""PostToolUse hook: remind the agent once per lease to renew a claim that is nearly up."""
import time

import board_state as state

WARN_SECONDS = 15 * 60


def handle(payload, env, now=None):
    now = time.time() if now is None else now
    directory = state.data_dir(env)
    for marker in state.list_markers(directory):
        if marker.get("session_id") != payload.get("session_id") or not state.is_active(marker, now):
            continue
        remaining = marker["lease_until"] - now
        if remaining >= WARN_SECONDS or marker.get("reminded_at"):
            continue
        marker["reminded_at"] = now
        state.write_marker(directory, marker)
        helper = f'python3 "{env.get("CLAUDE_PLUGIN_ROOT")}/scripts/board_marker.py" --data-dir "{directory}"'
        text = (
            f"The board claim for task {marker['task_id']} expires in {int(remaining // 60)} min. Renew it now: call "
            f"update_board_task_claim with action \"renew\", lease 3600, epoch {marker.get('epoch')}, as \"claude\" "
            f"(token is in the marker), then run: {helper} renew {marker['task_id']} --lease-until <now + 3600 as epoch seconds>."
        )
        return {"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": text}}
    return None


if __name__ == "__main__":
    state.run_hook(handle)
