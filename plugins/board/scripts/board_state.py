"""Shared local state for the board plugin: claim markers, per-repo cache, git helpers.

Standard library only. Public functions return safe defaults on error so hooks stay silent.
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path


def data_dir(env=None):
    env = os.environ if env is None else env
    value = env.get("CLAUDE_PLUGIN_DATA")
    if not value:
        raise RuntimeError("CLAUDE_PLUGIN_DATA is not set")
    return Path(value)


def _atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    temp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    os.replace(temp, path)


def _read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def read_marker(path):
    data = _read_json(path)
    return data if isinstance(data, dict) else None


def marker_path(directory, task_id):
    return Path(directory) / "claims" / f"{task_id}.json"


def write_marker(directory, marker):
    path = marker_path(directory, marker["task_id"])
    _atomic_write(path, marker)
    return path


def list_markers(directory):
    markers = []
    for path in sorted((Path(directory) / "claims").glob("*.json")):
        marker = read_marker(path)
        if marker is not None:
            markers.append(marker)
    return markers


def is_active(marker, now=None):
    """A claim is active while its lease is in the future and it was not released."""
    now = time.time() if now is None else now
    if marker.get("released_at"):
        return False
    return float(marker.get("lease_until") or 0) > now


def _git(cwd, *args):
    try:
        result = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def repo_name(cwd):
    """Return 'owner/name' from the origin remote, or None."""
    url = _git(cwd, "remote", "get-url", "origin")
    if not url:
        return None
    match = re.search(r"[:/]([^/:]+)/([^/]+?)(?:\.git)?/?$", url)
    return f"{match.group(1)}/{match.group(2)}" if match else None


def project_name(cwd):
    repo = repo_name(cwd)
    return repo.split("/", 1)[1] if repo else None


def head_commit(cwd):
    return _git(cwd, "rev-parse", "HEAD")


def _session_path(directory, session_id):
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", str(session_id or "unknown"))
    return Path(directory) / "sessions" / f"{safe}.json"


def read_session(directory, session_id):
    data = _read_json(_session_path(directory, session_id))
    return data if isinstance(data, dict) else {}


def update_session(directory, session_id, **fields):
    """Merge fields into the per-session state file.

    Fields: baseline (tree at start), ran_next, worked (tool use since the last pause), settling (board:done ran
    this turn), stop_blocks and plan_reminded (this turn), skip ("turn" or "session") and skip_reason.
    """
    data = read_session(directory, session_id)
    data.update(fields)
    _atomic_write(_session_path(directory, session_id), data)
    return data


def session_claim(directory, session_id):
    """This session's unsettled claim, expired or not, or None. Settling deletes the marker."""
    if not session_id:
        return None
    mine = [m for m in list_markers(directory) if m.get("session_id") == session_id and not m.get("released_at")]
    return max(mine, key=lambda m: float(m.get("lease_until") or 0)) if mine else None


def helper_command(directory, env):
    return f'python3 "{env.get("CLAUDE_PLUGIN_ROOT")}/scripts/board_marker.py" --data-dir "{directory}"'


def tree_fingerprint(cwd):
    """Cheap identity of the working tree: HEAD plus the porcelain status. None outside a repo."""
    head = head_commit(cwd)
    if head is None:
        return None
    return f"{head}\n{_git(cwd, 'status', '--porcelain') or ''}"


def cache_path(directory, repo):
    return Path(directory) / "cache" / (repo.replace("/", "-") + ".json")


def read_cache(directory, repo):
    data = _read_json(cache_path(directory, repo))
    return data if isinstance(data, dict) else None


def write_cache(directory, repo, cache):
    _atomic_write(cache_path(directory, repo), cache)


def git_toplevel(cwd):
    return _git(cwd, "rev-parse", "--show-toplevel")


def same_path(first, second):
    if not first or not second:
        return False
    normalize = lambda value: os.path.normcase(os.path.realpath(str(value)))
    return normalize(first) == normalize(second)


def run_hook(handler):
    """Read the hook payload from stdin, print handler(payload, env) as JSON, never fail."""
    try:
        payload = json.loads(sys.stdin.read() or "{}")
        output = handler(payload, os.environ)
        if output:
            print(json.dumps(output))
    except Exception:
        pass
    sys.exit(0)
