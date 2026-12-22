"""SessionStart hook: tell the agent which board project this is and what is held or unmerged."""
import time

import board_state as state


START = (
    "REQUIRED FIRST ACTION: when the user's first message arrives, whatever it says, invoke the board:next skill with "
    "the Skill tool before you answer or use any other tool. It reads the board and picks the case: tasks exist (show "
    "the list and propose one), no tasks (ask what to work on), or project not on the board (ask to add it and which "
    "tasks go in). When the user describes several pieces of work, put all of them on the board before claiming the first. If the message is only a question, answer it too, in the same reply. "
    "File edits are blocked until this session holds a claimed, approved task."
)
CONTINUE = (
    "This session holds a board task. Keep it tracked: post progress with reply_to_board_thread at each milestone, end "
    "every commit with Task: <id>, and invoke the board:done skill as soon as the work is finished. You cannot end a "
    "turn after working on it without either board:done or the helper's pause command. Any other work you "
    "know about or are asked for goes on the board with board:add right away, all of it at once, not after this task."
)


def _age(seconds):
    minutes = int(max(seconds, 0) // 60)
    if minutes < 60:
        return f"{minutes} min"
    hours = minutes // 60
    return f"{hours}h" if hours < 48 else f"{hours // 24}d"


def _summary(cache, now):
    counts = cache.get("counts", {})
    line = (
        f"Board summary ({_age(now - cache.get('fetched_at', now))} ago): {counts.get('ready', 0)} ready, "
        f"{counts.get('held', 0)} held, {counts.get('needs_you', 0)} need the user, {counts.get('done', 0)} done."
    )
    ready = cache.get("ready", [])[:5]
    if ready:
        line += " Ready: " + "; ".join(f"{item.get('title')} ({item.get('id')})" for item in ready) + "."
    return line


def _unmerged(cwd):
    lines = []
    listing = state._git(cwd, "worktree", "list", "--porcelain") or ""
    for block in listing.split("\n\n"):
        branch = next((row.split("refs/heads/", 1)[1] for row in block.splitlines() if row.startswith("branch refs/heads/task/")), None)
        if not branch:
            continue
        parent = state._git(cwd, "config", f"branch.{branch}.parent")
        if not parent:
            continue
        log = state._git(cwd, "log", f"{parent}..{branch}", "--format=%B") or ""
        ids = sorted({row.split("Task:", 1)[1].strip() for row in log.splitlines() if row.startswith("Task:")})
        count = len(state._git(cwd, "rev-list", f"{parent}..{branch}").split()) if ids or log else 0
        if count:
            lines.append(f"Unmerged: {branch} has {count} commit(s) not in {parent}" + (f" (Task: {', '.join(ids)})" if ids else "") + ".")
    return lines


def handle(payload, env, now=None):
    now = time.time() if now is None else now
    cwd = payload.get("cwd") or "."
    repo = state.repo_name(cwd)
    if not repo:
        if not state.git_toplevel(cwd):
            return None
        return _context(["This git repository has no origin remote, so it has no board project yet.", START])
    lines = [f"Board project: {state.project_name(cwd)} (repo {repo})."]
    directory = state.data_dir(env)
    cache = state.read_cache(directory, repo)
    if cache:
        lines.append(_summary(cache, now))

    session_id = payload.get("session_id")
    markers = [m for m in state.list_markers(directory) if m.get("repo") == repo]
    for held in markers:
        status = "active" if state.is_active(held, now) else ("released" if held.get("released_at") else "expired")
        mine = " (this session)" if held.get("session_id") == session_id else ""
        resume = "" if status == "active" else " To resume, re-claim it first."
        lines.append(
            f"Held claim{mine}: {held.get('task_id')} \"{held.get('title')}\" [{status}, phase {held.get('phase')}], "
            f"work folder {held.get('worktree_path')}, branch {held.get('branch')}.{resume}"
        )
    if markers and not any(m.get("session_id") == session_id for m in markers):
        lines.append("None of these is clearly this session's. List them and ask the user which one to resume, if any.")
    elif markers:
        lines.append("Offer to resume the held task in its work folder.")
    lines.extend(_unmerged(cwd))

    session = state.read_session(directory, session_id)
    if session_id and "baseline" not in session:
        state.update_session(directory, session_id, baseline=state.tree_fingerprint(cwd))
    if state.session_claim(directory, session_id):
        lines.append(CONTINUE)
    elif not session.get("ran_next"):
        lines.append(START)
    return _context(lines)


def _context(lines):
    return {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "\n".join(lines)}}


if __name__ == "__main__":
    state.run_hook(handle)
