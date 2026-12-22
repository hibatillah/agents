"""Command line helper the board skills call so the agent never edits marker JSON by hand.

Usage: board_marker.py [--data-dir DIR] write|renew|phase|pause|skip|show|delete|cache ...
Prints one JSON line.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import board_state


def run(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir")
    commands = parser.add_subparsers(dest="command", required=True)
    write = commands.add_parser("write")
    write.add_argument("--json", required=True)
    renew = commands.add_parser("renew")
    renew.add_argument("task_id")
    renew.add_argument("--lease-until", type=float, required=True)
    renew.add_argument("--epoch", type=int)
    renew.add_argument("--token")
    phase = commands.add_parser("phase")
    phase.add_argument("task_id")
    phase.add_argument("value", choices=["claimed", "working"])
    pause = commands.add_parser("pause", help="end the turn with the task unfinished")
    pause.add_argument("task_id")
    pause.add_argument("--reason", required=True)
    skip = commands.add_parser("skip", help="allow edits without a claim, for this turn unless --whole-session")
    skip.add_argument("--session-id", required=True)
    skip.add_argument("--reason", required=True)
    skip.add_argument("--whole-session", action="store_true")
    show = commands.add_parser("show")
    show.add_argument("task_id")
    delete = commands.add_parser("delete")
    delete.add_argument("task_id")
    cache = commands.add_parser("cache")
    cache.add_argument("--repo", required=True)
    cache.add_argument("--json", required=True)
    args = parser.parse_args(argv)

    directory = Path(args.data_dir) if args.data_dir else board_state.data_dir()
    now = time.time()

    if args.command == "write":
        marker = json.loads(args.json)
        if not isinstance(marker.get("other_tasks"), list):
            raise ValueError(
                "other_tasks is missing. First create a board task (board:add) for every other piece of work you know "
                "about from this conversation, then pass their ids here, or [] when this task is the only one."
            )
        marker.setdefault("claimed_at", now)
        marker.setdefault("phase", "claimed")
        marker.setdefault("reminded_at", 0)
        if "head_at_claim" not in marker and marker.get("worktree_path"):
            marker["head_at_claim"] = board_state.head_commit(marker["worktree_path"])
        board_state.write_marker(directory, marker)
        if marker.get("session_id"):
            board_state.update_session(
                directory, marker["session_id"], ran_next=True, worked=False, settling=False, skip=None,
            )
        return json.dumps(marker)
    if args.command == "skip":
        scope = "session" if args.whole_session else "turn"
        board_state.update_session(directory, args.session_id, skip=scope, skip_reason=args.reason)
        return json.dumps({"skip": scope, "reason": args.reason})

    path = board_state.marker_path(directory, getattr(args, "task_id", "") or "x")
    if args.command == "show":
        return json.dumps(board_state.read_marker(path))
    if args.command == "delete":
        marker = board_state.read_marker(path)
        path.unlink(missing_ok=True)
        if marker and marker.get("session_id") and marker.get("worktree_path"):
            # Work after settling starts a fresh untracked-work baseline.
            board_state.update_session(
                directory, marker["session_id"],
                baseline=board_state.tree_fingerprint(marker["worktree_path"]), worked=False, settling=False,
            )
        return json.dumps({"deleted": args.task_id})
    if args.command in ("renew", "phase", "pause"):
        marker = board_state.read_marker(path)
        if marker is None:
            return json.dumps({"error": "no marker", "task_id": args.task_id})
        if args.command == "renew":
            marker["lease_until"] = args.lease_until
            marker["reminded_at"] = 0
            if args.epoch is not None:
                marker["epoch"] = args.epoch
            if args.token:
                marker["claim_token"] = args.token
        elif args.command == "pause":
            marker["paused_reason"] = args.reason
            if marker.get("session_id"):
                board_state.update_session(directory, marker["session_id"], worked=False)
        else:
            marker["phase"] = args.value
        board_state.write_marker(directory, marker)
        return json.dumps(marker)
    if args.command == "cache":
        data = json.loads(args.json)
        data["fetched_at"] = now
        board_state.write_cache(directory, args.repo, data)
        return json.dumps(data)


if __name__ == "__main__":
    try:
        print(run(sys.argv[1:]))
    except Exception as error:  # surface a readable error to the calling agent
        print(json.dumps({"error": str(error)}))
        sys.exit(1)
