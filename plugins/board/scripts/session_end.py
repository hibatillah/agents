"""SessionEnd hook: release this session's active claims with the Vercel CLI. Markers are kept."""
import shutil
import subprocess
import time

import board_state as state


def release_with_cli(task_id):
    executable = shutil.which("vercel")
    if not executable:
        return False
    result = subprocess.run(
        [executable, "board", "tasks", "release", task_id, "--as", "claude", "--json"],
        capture_output=True, text=True, timeout=25,
    )
    return result.returncode == 0


def handle(payload, env, now=None, release=release_with_cli):
    now = time.time() if now is None else now
    if payload.get("reason") == "clear":
        return None
    directory = state.data_dir(env)
    for marker in state.list_markers(directory):
        if marker.get("session_id") != payload.get("session_id") or not state.is_active(marker, now):
            continue
        try:
            released = release(marker["task_id"])
        except Exception:
            continue
        if released:
            marker["released_at"] = now
            state.write_marker(directory, marker)
    return None


if __name__ == "__main__":
    state.run_hook(handle)
