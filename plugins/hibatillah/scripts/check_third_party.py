"""Check third-party-sources.json against each folder in external_skills/ (LICENSE, SOURCE.md, SKILL.md), and the reverse."""
import json
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent

# Text that must appear in a LICENSE file for each declared license (CC-BY-4.0 skills ship an MIT file plus a CC-BY note).
LICENSE_MARKERS = {
    "MIT": ["Permission is hereby granted"],
    "Apache-2.0": ["Apache License", "Version 2.0"],
    "CC-BY-4.0": ["Creative Commons Attribution 4.0"],
}


def check(plugin_root=PLUGIN_ROOT):
    entries = json.loads((plugin_root / "third-party-sources.json").read_text(encoding="utf-8"))
    skills_dir = plugin_root / "external_skills"
    problems = [f"entry missing a name: {entry}" for entry in entries if not entry.get("name")]
    names = [entry["name"] for entry in entries if entry.get("name")]
    problems += [f"duplicate name: {name}" for name in sorted(set(names)) if names.count(name) > 1]

    folders = {path.name for path in skills_dir.iterdir() if path.is_dir()}
    problems += [f"no external_skills folder for: {name}" for name in names if name not in folders]
    problems += [f"folder without a JSON entry: {folder}" for folder in sorted(folders - set(names))]

    for entry in entries:
        name = entry.get("name")
        folder = skills_dir / (name or "")
        if not name or not folder.is_dir():
            continue
        for required in ("SKILL.md", "LICENSE", "SOURCE.md"):
            if not (folder / required).is_file():
                problems.append(f"{name}: missing {required}")
        license_name = entry.get("license", "")
        license_path, source_path = folder / "LICENSE", folder / "SOURCE.md"
        if license_path.is_file():
            license_text = license_path.read_text(encoding="utf-8")
            markers = LICENSE_MARKERS.get(license_name)
            if markers is None:
                problems.append(f"{name}: unknown license in JSON: {license_name!r}")
            elif not any(marker in license_text for marker in markers):
                problems.append(f"{name}: LICENSE text does not look like {license_name}")
        if source_path.is_file():
            source_text = source_path.read_text(encoding="utf-8")
            if f"License: {license_name}" not in source_text:
                problems.append(f"{name}: SOURCE.md does not state License: {license_name}")
            if entry.get("info") and entry["info"] not in source_text:
                problems.append(f"{name}: SOURCE.md does not mention {entry['info']}")
    return problems


if __name__ == "__main__":
    found = check()
    for problem in found:
        print(problem)
    print("third-party sources in sync" if not found else f"{len(found)} problem(s)")
    sys.exit(1 if found else 0)
