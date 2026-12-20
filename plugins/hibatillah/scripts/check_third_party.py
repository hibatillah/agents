"""Check that every entry in third-party-sources.json has a section in THIRD_PARTY_NOTICES.md, and the reverse."""
import json
import re
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent


def check(plugin_root=PLUGIN_ROOT):
    entries = json.loads((plugin_root / "third-party-sources.json").read_text(encoding="utf-8"))
    notices = (plugin_root / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
    headings = set(re.findall(r"^## (.+?)\s*$", notices, flags=re.MULTILINE))
    names = [entry["name"] for entry in entries]
    problems = [f"no section in THIRD_PARTY_NOTICES.md for: {name}" for name in names if name not in headings]
    problems += [f"section without a JSON entry: {heading}" for heading in sorted(headings - set(names))]
    problems += [f"entry missing a name: {entry}" for entry in entries if not entry.get("name")]
    problems += [f"duplicate name: {name}" for name in set(names) if names.count(name) > 1]
    return problems


if __name__ == "__main__":
    found = check()
    for problem in found:
        print(problem)
    print("third-party notices in sync" if not found else f"{len(found)} problem(s)")
    sys.exit(1 if found else 0)
