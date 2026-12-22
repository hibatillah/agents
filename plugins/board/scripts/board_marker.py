"""Command line helper the board skills call so the agent never edits marker JSON by hand.

Usage: board_marker.py [--data-dir DIR] write|renew|phase|show|delete|cache ...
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
        marker.setdefault("claimed_at", now)
        marker.setdefault("phase", "claimed")
        marker.setdefault("reminded_at", 0)
        marker.setdefault("wrap_up_reminded", False)
        if "head_at_claim" not in marker and marker.get("worktree_path"):
            marker["head_at_claim"] = board_state.head_commit(marker["worktree_path"])
        board_state.write_marker(directory, marker)
        return json.dumps(marker)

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
                baseline=board_state.tree_fingerprint(marker["worktree_path"]), untracked_reminded=False,
            )
        return json.dumps({"deleted": args.task_id})
    if args.command in ("renew", "phase"):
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
