#!/usr/bin/env python3
"""Read-only checks of CI Health files, host links and supplied Codex exports."""

import argparse
import hashlib
import json
from pathlib import Path
import re

import release


def read_object(path):
    if path is None:
        return {}
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return value if isinstance(value, dict) else {}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prior_hashes(record, primary, current):
    hashes = record.get("skill_files")
    if not isinstance(hashes, dict):
        return None
    expected = {}
    for name, value in hashes.items():
        parts = name.split("/")
        if (len(parts) < 3 or parts[0] != "skills" or parts[1] not in release.SKILLS
                or any(p in ("", ".", "..") for p in parts) or "\\" in name or "\x00" in name
                or not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value)):
            return None
        expected[name.removeprefix("skills/")] = value
    if any(f"{skill}/SKILL.md" not in expected for skill in release.SKILLS):
        return None
    # A new member cannot overwrite an existing file of unknown ownership.
    if primary and current and any((primary / name).exists() or (primary / name).is_symlink()
                                   for name in current.keys() - expected.keys()):
        return None
    return expected


def check_files(root, expected):
    if not root or not expected:
        return "unknown"
    try:
        for name, wanted in expected.items():
            path = release.regular(root, name)
            if digest(path) != wanted:
                return f"modified {name}"
            if path.suffix == ".md":
                release.local_links(root, path, set(expected))
    except (OSError, ValueError, RuntimeError):
        return f"missing or unsafe file or broken reference in {name}"
    return "pass"


def home_path(home, value):
    if not isinstance(value, str) or not value or "\x00" in value:
        return None
    path = Path(value)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        return None
    return home / path


def check_link(link, primary):
    if not link or not primary:
        return "unknown"
    try:
        for name in release.SKILLS:
            target = (link / name).resolve(strict=True)
            if not target.is_dir() or target != (primary / name).resolve(strict=True):
                return f"wrong target for {name}"
    except (OSError, RuntimeError):
        return f"broken link for {name}"
    # Each directory resolves to the identical files and references checked at primary.
    return "pass"


def check_catalog(path, project):
    export = read_object(path)
    data = export.get("result", export)
    entries = data.get("data") if isinstance(data, dict) else None
    if (not isinstance(entries, list) or len(entries) != 1 or not isinstance(entries[0], dict)
            or export.get("error") or export.get("nextCursor") or data.get("nextCursor")):
        return "unknown"
    entry = entries[0]
    skills = entry.get("skills")
    cwd = entry.get("cwd")
    if (entry.get("errors") != [] or entry.get("nextCursor") or not isinstance(skills, list)
            or not isinstance(cwd, str) or not Path(cwd).is_absolute()):
        return "unknown"
    try:
        if Path(cwd).resolve().is_relative_to(release.ROOT) != project:
            return "unknown"
    except (OSError, RuntimeError, ValueError):
        return "unknown"
    seen = set()
    for row in skills:
        if not isinstance(row, dict) or not isinstance(row.get("name"), str):
            return "unknown"
        name = row["name"].split(":")[-1]
        if name not in release.SKILLS:
            continue
        if not row.get("pluginId"):
            return f"local entry for {name}"
        if row["pluginId"] != "ci-health@ci-health-dev" or name in seen:
            return f"unexpected or duplicate plugin for {name}"
        if row.get("enabled") is not True:
            return f"plugin unavailable for {name}"
        seen.add(name)
    return "pass" if seen == set(release.SKILLS) else "missing plugin entry"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, default=Path.home())
    parser.add_argument("--inventory", type=Path, help="Private standalone.json record")
    parser.add_argument("--staged", type=Path, help="skills directory from the verified release")
    parser.add_argument("--phase", choices=("before", "after"), default="before")
    parser.add_argument("--project-catalog", type=Path)
    parser.add_argument("--outside-catalog", type=Path)
    args = parser.parse_args()
    record = read_object(args.inventory)
    primary = home_path(args.home, record.get("primary_root"))
    links = record.get("linked_roots")
    try:
        current = {name.removeprefix("skills/"): digest(release.regular(release.ROOT, name))
                   for name in release.RUNTIME if name.startswith("skills/")}
    except (OSError, ValueError):
        current = None
    prior = prior_hashes(record, primary, current if args.phase == "before" else None)
    checks = {
        "prior_manifest": "pass" if prior else "unknown",
        "staged_files": check_files(args.staged, current),
        "installed_files": check_files(primary, prior if args.phase == "before" else current),
        "project_catalog": check_catalog(args.project_catalog, True),
        "outside_catalog": check_catalog(args.outside_catalog, False),
    }
    if isinstance(links, list):
        seen = {primary}
        for index, value in enumerate(links):
            link = home_path(args.home, value)
            checks[f"linked_root_{index}"] = "unknown" if link in seen else check_link(link, primary)
            seen.add(link)
    else:
        checks["linked_roots"] = "unknown"
    print(json.dumps(checks, indent=2))
    if any(value not in ("pass", "unknown") for value in checks.values()):
        return 1
    return 2 if "unknown" in checks.values() else 0


if __name__ == "__main__":
    raise SystemExit(main())
