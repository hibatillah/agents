"""Stop hook: a turn that worked on a claimed task ends with board:done or an explicit pause.

Without a claim, changes made in the session are reported once so the work can be recorded.
"""
import board_state as state

MAX_BLOCKS = 3  # per turn, so a broken board can never trap the session


def _claimed(directory, session_id, session, claim, env):
    if claim.get("phase") != "working" or not session.get("worked") or session.get("settling"):
        return None
    blocks = int(session.get("stop_blocks") or 0)
    if blocks >= MAX_BLOCKS:
        return {"systemMessage": f"Board task {claim['task_id']} was left open: the agent ran neither board:done nor pause."}
    state.update_session(directory, session_id, stop_blocks=blocks + 1)
    return {"decision": "block", "reason": (
        f"You worked on board task {claim['task_id']} \"{claim.get('title')}\" this turn and it is not settled. Do one now. "
        "Work finished, or finished pending the user's review: invoke the board:done skill with the Skill tool; do not ask "
        "whether to run it. Work not finished: post progress with reply_to_board_thread, then run: "
        f"{state.helper_command(directory, env)} pause {claim['task_id']} --reason \"<what is left or what you wait for>\"."
    )}


def _untracked(directory, session_id, session, payload):
    baseline = session.get("baseline")
    current = state.tree_fingerprint(payload.get("cwd") or ".")
    if baseline is None or current is None or current == baseline:
        return None
    state.update_session(directory, session_id, baseline=current)
    if session.get("skip") or payload.get("stop_hook_active"):
        return None
    return {"decision": "block", "reason": (
        "Files changed in this session but no board task is claimed, so the work is not tracked. Tell the user, and offer "
        "to record it with the board:add skill. If they already said not to track it, just stop."
    )}


def handle(payload, env):
    session_id = payload.get("session_id")
    if not session_id or payload.get("background_tasks"):
        return None  # waiting on background work, not finished
    directory = state.data_dir(env)
    session = state.read_session(directory, session_id)
    claim = state.session_claim(directory, session_id)
    if claim:
        return _claimed(directory, session_id, session, claim, env)
    return _untracked(directory, session_id, session, payload)


if __name__ == "__main__":
    state.run_hook(handle)
