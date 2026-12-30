#!/usr/bin/env python3
"""Prepare a reviewed merge for publication in a fresh worktree. GitHub reads only."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile

import release
import release_checks as checks


def query_inventory(sha, ref):
    inventory = {}
    scans, jobs = checks.wait_for_checks(sha, ref)
    for scan in scans:
        document = checks.get(f"code-scanning/analyses/{scan['id']}", sarif=True)
        run, = document["runs"]
        source, = run["versionControlProvenance"]
        category = scan["category"]
        if (source["revisionId"] != sha or source["branch"] != ref
                or source["repositoryUri"] != "https://github.com/altmn/ci-health"
                or run["automationDetails"]["id"] != category + "/"
                or run["tool"]["driver"]["name"] != "CodeQL" or run["results"] != []):
            raise ValueError("Unexpected SARIF identity or results")
        if run["properties"]["codeqlConfigSummary"] != {
                "queries": [{"type": "builtinSuite", "uses": "security-extended"}]}:
            raise ValueError("Review changes to the effective CodeQL query suite")
        rules = [rule["id"] for pack in run["tool"]["extensions"] for rule in pack.get("rules", [])]
        if (not rules or not all(isinstance(key, str) and key for key in rules)
                or len(set(rules)) != len(rules) or len(rules) != scan["rules_count"]):
            raise ValueError("Incomplete or duplicate CodeQL rules")
        inventory[category] = set(rules)
    if set(inventory) != {"/language:actions", "/language:python"}:
        raise ValueError("Expected both CodeQL languages")
    return inventory, jobs


def stage_snapshot(stage):
    if stage.is_symlink() or not stage.is_dir():
        raise ValueError("Invalid staging directory")
    files = {}
    for path in stage.rglob("*"):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError("Unexpected staging entry")
        files[path.relative_to(stage)] = None if path.is_dir() else hashlib.sha256(path.read_bytes()).digest()
    return files


def prepare(pr, head, merge, digest):
    if (pr <= 0 or not all(re.fullmatch("[0-9a-f]{40}", sha) for sha in (head, merge))
            or not re.fullmatch("[0-9a-f]{64}", digest)):
        raise ValueError("Supply the PR number, full commit IDs and reviewed ZIP SHA-256")
    root = release.ROOT
    output = root / "dist"
    if output.exists() or output.is_symlink() or release.git_info(root) != (merge, False):
        raise ValueError("Use a fresh clean worktree at the reviewed merge without dist")
    request = checks.get(f"pulls/{pr}")
    if (request["merged"] is not True or request["base"]["ref"] != "master"
            or request["head"]["sha"] != head or request["merge_commit_sha"] != merge):
        raise ValueError("Review the merged PR and commit identities")

    # Hosted analysis is already running. Keep provisional bytes out of all install paths.
    with tempfile.TemporaryDirectory(dir=root.parent) as private:
        stage = Path(private) / "dist"
        archive = release.build(root, require_clean=True, dist=stage)
        record = release.regular(stage, "build-info.json").read_bytes()
        info = json.loads(record)
        if (info["source_commit"] != merge or info["source_dirty"] is not False
                or info["sha256"] != digest or info["archive"] != archive.name):
            raise ValueError("Clean build does not match the reviewed revision and ZIP")
        snapshot = stage_snapshot(stage)
        reviewed, pr_jobs = query_inventory(head, f"refs/pull/{pr}/head")
        protected, push_jobs = query_inventory(merge, "refs/heads/master")
        if protected != reviewed:
            raise ValueError("CodeQL rule inventory changed between PR and merge")
        for sha, expected in ((head, pr_jobs), (merge, push_jobs)):
            current = checks.checks(sha)
            if not current or {name: job["id"] for name, job in current.items()} != expected:
                raise ValueError("Jobs changed while preparing release")
        if (release.git_info(root) != (merge, False) or stage_snapshot(stage) != snapshot
                or hashlib.sha256(release.regular(stage, archive.name).read_bytes()).hexdigest() != digest
                or release.regular(stage, archive.with_suffix(".sha256").name).read_bytes()
                != f"{digest}  {archive.name}\n".encode()):
            raise ValueError("Source or release assets changed during verification")
        if output.exists() or output.is_symlink():
            raise ValueError("Release destination changed during verification")
        stage.rename(output)
    return output / archive.name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr", type=int, required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--merge", required=True)
    parser.add_argument("--sha256", required=True, help="Digest of the independently reviewed local PR build")
    args = parser.parse_args()
    try:
        archive = prepare(args.pr, args.head, args.merge, args.sha256)
    except (ValueError, OSError, RuntimeError, KeyError, TypeError, AttributeError) as error:
        print(f"prepare-release: {error}", file=sys.stderr)
        return 1
    print(f"Verified {archive.name}, SHA-256 {args.sha256}. No tag or release created.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
