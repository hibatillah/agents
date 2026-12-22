"""SessionStart hook: tell the agent which board project this is and what is held or unmerged."""
import time

import board_state as state


PROTOCOL_UNCLAIMED = (
    "BOARD TRACKING IS REQUIRED in this repo, and nothing in CLAUDE.md repeats it. This folder has no active claim. "
    "When the user asks for work that will change files (feature, fix, refactor, docs, config), do this BEFORE the first edit: "
    "invoke the board:next skill to match the request to a ready task and claim it, or board:add if no task fits, then claim. "
    "Pure questions, reading and explaining need no task. Do not start editing and track later."
)
PROTOCOL_CLAIMED = (
    "BOARD TRACKING IS REQUIRED in this repo. A task is claimed here, so keep tracking it: post progress with "
    "reply_to_board_thread at each milestone (decision made, blocker hit, chunk finished), put Task: <id> on every commit, "
    "renew the lease when told, and invoke the board:done skill when the work is finished, before ending the session. "
    "Work that is not part of this task becomes a new task via board:add, not extra scope."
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
        return None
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

    toplevel = state.git_toplevel(cwd)
    if session_id and "baseline" not in state.read_session(directory, session_id):
        state.update_session(directory, session_id, baseline=state.tree_fingerprint(cwd))
    claimed = any(state.is_active(m, now) and state.same_path(m.get("worktree_path"), toplevel) for m in markers)
    lines.append(PROTOCOL_CLAIMED if claimed else PROTOCOL_UNCLAIMED)
    return {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "\n".join(lines)}}


if __name__ == "__main__":
    state.run_hook(handle)
