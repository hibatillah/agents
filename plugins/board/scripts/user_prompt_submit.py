"""UserPromptSubmit hook: start a new turn, and point at board:next until it has run in this session."""
import re

import board_state as state

REMINDER = (
    "The board has not been read in this session yet. Invoke the board:next skill with the Skill tool now, before you "
    "answer this message or use any other tool."
)


def handle(payload, env):
    session_id = payload.get("session_id")
    if not session_id or not state.git_toplevel(payload.get("cwd") or "."):
        return None
    directory = state.data_dir(env)
    session = state.read_session(directory, session_id)
    typed = set(re.findall(r"^\s*/board:(\w+)", payload.get("prompt") or "", re.MULTILINE))
    ran_next = bool(session.get("ran_next") or "next" in typed)
    state.update_session(
        directory, session_id, ran_next=ran_next, settling="done" in typed, stop_blocks=0,
        skip="session" if session.get("skip") == "session" else None,
    )
    if ran_next or typed or session.get("skip") == "session" or state.session_claim(directory, session_id):
        return None
    return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": REMINDER}}


if __name__ == "__main__":
    state.run_hook(handle)
