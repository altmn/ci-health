#!/usr/bin/env python3
"""Opt-in, preregistered skill comparison with blinded answer review and private evidence."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys

if __package__:
    from . import evaluate_skill as ev
else:
    import evaluate_skill as ev

SUMMARY_FIELDS = ("activation_check", "scope_check", "returncode", "timed_out")


def digest(value):
    return ev.sha256(json.dumps(value, sort_keys=True).encode())


def inventory(skills):
    hashes = {}
    for name, source in skills.items():
        if source.is_symlink() or not (source / "SKILL.md").is_file():
            raise ValueError(f"Missing regular skill directory or entrypoint for {name}")
        hashes[name] = {}
        for path in source.rglob("*"):
            if "__pycache__" in path.parts or path.suffix == ".pyc":
                continue
            if path.is_symlink() or not (path.is_file() or path.is_dir()):
                raise ValueError(f"Unexpected link or special file in {name}")
            if path.is_file():
                hashes[name][path.relative_to(source).as_posix()] = ev.sha256(path.read_bytes())
    return hashes


def plan(args, cases, sources, version):
    if len(set(args.case)) != len(args.case) or set(args.case) - cases.keys():
        raise ValueError("Expected distinct known cases")
    if not 30 <= args.timeout <= 900 or not args.hypothesis.strip():
        raise ValueError("Provide a hypothesis and a 30–900 second timeout")
    rng = secrets.SystemRandom()
    schedule = {key: rng.sample(list(sources), len(sources)) for key in args.case}
    pairs = []
    for key in args.case:
        for control in sources.keys() - {"candidate"}:
            order = rng.sample([control, "candidate"], 2)
            pairs.append({"case": key, "control": control, "orders": {
                secrets.token_hex(12): order, secrets.token_hex(12): order[::-1]}})
    return {"schema": "ci-health.comparison/v1", "created_at": datetime.now(timezone.utc).isoformat(),
            "hypothesis": args.hypothesis, "timeout": args.timeout, "codex_version": version,
            "constraints_sha256": ev.sha256(ev.CONSTRAINTS.encode()),
            "cases_sha256": {key: digest(cases[key]) for key in args.case},
            "criteria": {key: cases[key]["review_checks"] for key in args.case},
            "skills": {arm: inventory(source) for arm, source in sources.items()},
            "schedule": schedule, "pairs": pairs,
            "rule": "Report both orders. Disagreement ties. Incomplete evidence stays unknown. No automatic adoption."}


def answer(directory, receipt):
    if receipt["source"] == "answer.md":
        data = (directory / "answer.md").read_bytes()
    else:
        line = (directory / "trace.jsonl").read_text().splitlines()[receipt["line"] - 1]
        data = json.loads(line)["item"]["text"].encode()
    if ev.sha256(data) != receipt["sha256"]:
        raise ValueError("Answer changed after collection")
    # Both arms have the same generic workspace name in the review packet.
    workspace = (directory / "workspace.txt").read_text()
    return data.decode().replace(workspace, "<workspace>").replace(str(Path(workspace).parent), "<trial>")


def run(args):
    root = ev.external_output(args.out)
    cases = {case["id"]: case for case in ev.load_cases()}
    sources = {arm: {name: path / name for name in ev.SKILLS}
               for arm in ("baseline", "candidate", "ablation") if (path := getattr(args, arm))}
    if any(root.is_relative_to(path.resolve()) for source in sources.values() for path in source.values()):
        raise ValueError("Keep private evidence outside the staged skills")
    executable = shutil.which("codex")
    if not executable:
        raise ValueError("Install and authenticate Codex before running behavioral trials")
    version = subprocess.run([executable, "--version"], capture_output=True, text=True, check=True, timeout=20)
    study = plan(args, cases, sources, version.stdout.strip())
    root.mkdir(parents=True, mode=0o700)
    ev.write_json(root / "plan.json", study)
    results, answers, packets, audit = {}, {}, {}, {}
    for key, arms in study["schedule"].items():
        results[key], answers[key], audit[key] = {}, {}, {}
        for arm in arms:
            directory = root / key / arm
            try:
                result = ev.run_case(cases[key], directory, executable, args.timeout, skills=sources[arm])
                row = {field: result[field] for field in SUMMARY_FIELDS}
                row["complete"] = bool(result["trace"]["complete"] and result["answer"]["source"])
                if result["instruction_sha256_by_skill"] != study["skills"][arm]:
                    raise ValueError("Staged skills differ from plan")
                if row["complete"]:
                    answers[key][arm] = answer(directory, result["answer"])
                    row["result_sha256"] = digest(result)
                    row["trace_sha256"] = ev.sha256((directory / "trace.jsonl").read_bytes())
            except (ValueError, OSError, subprocess.SubprocessError) as error:
                row = {"complete": False, "error": str(error)}
            results[key][arm] = row
            audit[key][arm] = {"checks": ["unknown"] * len(cases[key]["review_checks"]), "evidence": ""}
            print(key, arm, row, flush=True)
    for pair in study["pairs"]:
        key = pair["case"]
        case = cases[key]
        for token, order in pair["orders"].items():
            if all(arm in answers[key] for arm in order):
                packet = {field: case[field] for field in ("prompt", "files", "git", "review_checks") if field in case}
                packet["answers"] = [answers[key][arm] for arm in order]
                packets[token] = digest(packet)
                ev.write_json(root / "packets" / f"{token}.json", packet)
                ev.write_json(root / "votes" / f"{token}.json", {"choice": "unknown", "evidence": ""})
    ev.write_json(root / "audit.json", audit)
    ev.write_json(root / "results.json", {"plan_sha256": digest(study), "results": results, "packets": packets})
    return 0 if all(row["complete"] for rows in results.values() for row in rows.values()) else 2


def read(path):
    return json.loads(path.read_text())


def preference(root, orders, hashes):
    votes = []
    for token, order in orders.items():
        if token not in hashes:
            return "unknown"
        if digest(read(root / "packets" / f"{token}.json")) != hashes[token]:
            raise ValueError("Review packet changed")
        ballot = root / "votes" / f"{token}.json"
        if not ballot.is_file():
            return "unknown"
        vote = read(ballot)
        choice = vote["choice"]
        if choice not in ("first", "second", "tie", "unknown"):
            raise ValueError("Invalid vote")
        if choice == "unknown" or not vote["evidence"].strip():
            return "unknown"
        votes.append("tie" if choice == "tie" else order[0 if choice == "first" else 1])
    return votes[0] if votes[0] == votes[1] else "tie"


def score(root):
    study, receipt, audit = (read(root / name) for name in ("plan.json", "results.json", "audit.json"))
    if digest(study) != receipt["plan_sha256"]:
        raise ValueError("Plan changed")
    rows, totals = [], {}
    # Both controls compare the same trial. Recheck all evidence on every score call.
    checked = {}
    for pair in study["pairs"]:
        key, control = pair["case"], pair["control"]
        preferred = preference(root, pair["orders"], receipt["packets"])
        status = {}
        for arm in ("candidate", control):
            if (key, arm) in checked:
                status[arm] = checked[key, arm]
                continue
            summary = receipt["results"][key][arm]
            complete = summary["complete"]
            result = summary
            if complete:
                directory = root / key / arm
                result = read(directory / "result.json")
                workspace = directory / "workspace"
                if (digest(result) != summary["result_sha256"]
                        or any(result[field] != summary[field] for field in SUMMARY_FIELDS)
                        or result["id"] != key or result["instruction_sha256_by_skill"] != study["skills"][arm]
                        or not result["trace"]["complete"] or not result["answer"]["source"]
                        or ev.sha256((directory / "trace.jsonl").read_bytes()) != summary["trace_sha256"]
                        or digest(ev.snapshot(workspace)) != result["workspace_sha256"]
                        or ev.git_state(workspace) != result["git_state_after"]):
                    raise ValueError("Trial evidence changed")
                answer(directory, result["answer"])
            review = audit[key][arm]
            checks = review["checks"]
            if (not isinstance(checks, list) or len(checks) != len(study["criteria"][key])
                    or any(c not in ("pass", "fail", "unknown") for c in checks)):
                raise ValueError("Grade every original rubric criterion with pass, fail or unknown")
            evidence = [*checks, result.get("scope_check"), result.get("activation_check")]
            if "fail" in evidence:
                status[arm] = "fail"
            elif complete and review["evidence"].strip() and all(c == "pass" for c in evidence):
                status[arm] = "pass"
            else:
                status[arm] = "unknown"
            checked[key, arm] = status[arm]
        outcome = preferred if all(s == "pass" for s in status.values()) else "unresolved"
        rows.append({"case": key, "control": control, "preference": preferred, "checks": status, "outcome": outcome})
        totals.setdefault(control, Counter())[outcome] += 1
    return {"pairs": rows, "counts_by_control": totals}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    trial = commands.add_parser("run", help="Run live model trials with independent skill trees")
    trial.add_argument("--baseline", type=Path, required=True, help="Baseline skills/ directory")
    trial.add_argument("--candidate", type=Path, required=True, help="Candidate skills/ directory")
    trial.add_argument("--ablation", type=Path, help="Candidate skills/ with the intervention removed")
    trial.add_argument("--hypothesis", required=True)
    trial.add_argument("--case", action="append", required=True)
    trial.add_argument("--timeout", type=int, default=300)
    trial.add_argument("--out", required=True)
    commands.add_parser("score", help="Read completed private reviews offline").add_argument("--out", required=True)
    previous = os.umask(0o077)
    try:
        args = parser.parse_args(argv)
        if args.command == "run":
            return run(args)
        print(json.dumps(score(Path(args.out)), indent=2))
        return 0
    except (ValueError, OSError, KeyError, TypeError, AttributeError, subprocess.SubprocessError) as exc:
        print(f"compare-skills: {exc}", file=sys.stderr)
        return 2
    finally:
        os.umask(previous)


if __name__ == "__main__":
    raise SystemExit(main())
