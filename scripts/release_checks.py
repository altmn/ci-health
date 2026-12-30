#!/usr/bin/env python3
"""Read-only verification of CI Health's GitHub Actions and managed CodeQL evidence."""

import argparse
from datetime import datetime
import json
import re
import subprocess
import sys
import time

LANGUAGES = ("actions", "python")
SCANNER = "dynamic/github-code-scanning/codeql"
VALIDATE = "Validate and test"
REQUIRED = (VALIDATE, *(f"Analyze ({language})" for language in LANGUAGES))


def get(path, *, sarif=False):
    command = ["gh", "api", "--hostname", "github.com", "--method", "GET", "repos/altmn/ci-health/" + path]
    if sarif:
        command.extend(["-H", "Accept: application/sarif+json"])
    try:
        return json.loads(subprocess.check_output(command, timeout=20, stderr=subprocess.PIPE))
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise RuntimeError(f"Could not read {path.split('?')[0]} via gh") from exc


def page(path, field):
    data = get(path + ("&" if "?" in path else "?") + "per_page=100")
    if not isinstance(data[field], list) or data["total_count"] != len(data[field]):
        raise ValueError(f"Incomplete {field}")
    return data[field]


def checks(sha):
    jobs = {}
    for job in page(f"commits/{sha}/check-runs?filter=latest", "check_runs"):
        name = job["name"]
        if name == "CodeQL" and job["conclusion"] not in (None, "neutral", "success"):
            raise ValueError("CodeQL summary did not succeed")
        if name not in REQUIRED:
            continue
        if (name in jobs or job["app"]["id"] != 15368 or job["head_sha"] != sha
                or type(job["id"]) is not int or job["id"] <= 0):
            raise ValueError(f"Ambiguous or unexpected producer for {name}")
        jobs[name] = job
        if job["status"] == "completed" and job["conclusion"] != "success":
            raise ValueError(f"{name} did not succeed")
    if len(jobs) == len(REQUIRED) and all(j["status"] == "completed" for j in jobs.values()):
        if len({job["id"] for job in jobs.values()}) != len(jobs):
            raise ValueError("Duplicate job identity")
        return jobs
    return None


def workflows_complete(sha, ref, jobs):
    runs = page(f"actions/runs?head_sha={sha}", "workflow_runs")
    master = ref == "refs/heads/master"
    ci_branch = "master"
    scan_name = "Push on master"
    if not master:
        number = ref.split("/")[2]
        pr = get("pulls/" + number)
        ci_branch = pr["head"]["ref"]
        scan_name = f"PR #{number}"
        if pr["head"]["sha"] != sha or pr["base"]["ref"] != "master":
            raise ValueError("PR head or base changed")
    for path, event, branch, workflow, names in (
        (".github/workflows/ci.yml", "push" if master else "pull_request", ci_branch, "CI", REQUIRED[:1]),
        (SCANNER, "dynamic", "master" if master else ref, scan_name, REQUIRED[1:]),
    ):
        matches = [r for r in runs if r["path"] == path and r["event"] == event
                   and r["head_branch"] == branch and r["head_sha"] == sha and r["name"] == workflow]
        if len(matches) != 1:
            raise ValueError(f"Missing or ambiguous workflow for {path}")
        run = matches[0]
        if run["status"] in ("queued", "in_progress"):
            return False
        if (run["status"] != "completed" or run["conclusion"] != "success"
                or type(run["check_suite_id"]) is not int or run["check_suite_id"] <= 0
                or any(jobs[name]["check_suite"]["id"] != run["check_suite_id"] for name in names)):
            raise ValueError(f"Unverified workflow for {path}")
    return True


def verify_scans(sha, ref, jobs):
    config = get("code-scanning/default-setup")
    if (config["state"] != "configured" or config["query_suite"] != "extended"
            or sorted(config["languages"]) != list(LANGUAGES) or config["schedule"] != "weekly"):
        raise ValueError("Unexpected managed CodeQL configuration")
    scans = get(f"code-scanning/analyses?ref={ref}&per_page=100")
    verified = []
    for language in LANGUAGES:
        job = jobs[f"Analyze ({language})"]
        start = datetime.fromisoformat(job["started_at"])
        if datetime.fromisoformat(config["updated_at"]) > start:
            raise ValueError("Managed CodeQL configuration changed since the scan")
        end = datetime.fromisoformat(job["completed_at"])
        matches = [s for s in scans if s["commit_sha"] == sha and s["ref"] == ref
                   and s["category"] == f"/language:{language}"
                   and s["analysis_key"] == SCANNER + ":analyze"
                   and s["tool"]["name"] == "CodeQL" and start <= datetime.fromisoformat(s["created_at"]) <= end]
        if len(matches) != 1:
            raise ValueError(f"Missing or ambiguous current {language} analysis")
        scan = matches[0]
        if (scan["error"] != "" or scan["warning"] != "" or type(scan["rules_count"]) is not int
                or scan["rules_count"] <= 0 or type(scan["results_count"]) is not int or scan["results_count"] != 0):
            raise ValueError(f"Review the {language} analysis before proceeding")
        if type(scan["id"]) is not int or scan["id"] <= 0 or not scan["sarif_id"]:
            raise ValueError("Missing CodeQL upload identity")
        verified.append(scan)
    if any(verified[0][key] == verified[1][key] for key in ("id", "sarif_id")):
        raise ValueError("Duplicate CodeQL upload identity")
    if get(f"code-scanning/alerts?ref={ref}&state=open&per_page=1") != []:
        raise ValueError("Review open code scanning alerts before proceeding")
    return verified


def wait_for_checks(sha, ref):
    """Check the caller's reviewed commit, with a bounded wait for jobs to finish."""
    if not re.fullmatch("[0-9a-f]{40}", sha) or not re.fullmatch("refs/(heads/master|pull/[1-9][0-9]*/head)", ref):
        raise ValueError("Expected a full commit SHA and refs/heads/master or refs/pull/N/head")
    deadline = time.monotonic() + 600
    try:
        while True:
            jobs = checks(sha)
            if jobs and workflows_complete(sha, ref, jobs):
                break
            if time.monotonic() >= deadline:
                raise RuntimeError("Timed out awaiting validation and both CodeQL jobs")
            time.sleep(5)
        scans = verify_scans(sha, ref, jobs)
        latest = checks(sha)
        if not latest or any(latest[name]["id"] != jobs[name]["id"] for name in REQUIRED):
            raise ValueError("Checks changed during verification")
        return scans, {name: job["id"] for name, job in jobs.items()}
    except (KeyError, TypeError, AttributeError) as exc:
        raise ValueError("Incomplete GitHub release evidence") from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sha", required=True)
    parser.add_argument("--ref", required=True)
    args = parser.parse_args()
    try:
        wait_for_checks(args.sha, args.ref)
    except (ValueError, RuntimeError) as exc:
        print(f"release-checks: {exc}", file=sys.stderr)
        return 1
    print(f"Verified {args.sha} on {args.ref}: validation, both managed CodeQL scans and no open alerts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
