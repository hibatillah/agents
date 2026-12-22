"""UserPromptSubmit hook: start a new turn, point at board:next until it has run, and catch newly asked work."""
import re

import board_state as state

REMINDER = (
    "The board has not been read in this session yet. Invoke the board:next skill with the Skill tool now, before you "
    "answer this message or use any other tool."
)

NEW_WORK = (
    "A board task is claimed. If this message asks for work beyond that task, create a board task for every such item "
    "with the board:add skill before you continue."
)


def _context(text):
    return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": text}}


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
        skip="session" if session.get("skip") == "session" else None, plan_reminded=False,
    )
    if typed or session.get("skip") == "session":
        return None
    if state.session_claim(directory, session_id):
        return _context(NEW_WORK)
    return None if ran_next else _context(REMINDER)


if __name__ == "__main__":
    state.run_hook(handle)
