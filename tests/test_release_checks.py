"""Offline checks for the maintainer's read-only GitHub release gate."""

from copy import deepcopy
import importlib.util
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("release_checks", Path(__file__).resolve().parents[1] / "scripts/release_checks.py")
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)

SHA = "a" * 40
MASTER = "refs/heads/master"
PR = "refs/pull/1/head"
START = "2026-01-01T00:00:01Z"
END = "2026-01-01T00:01:00Z"
OLD = "2025-12-31T00:00:00Z"


def fixture(ref):
    jobs = [dict(name=name, app={"id": 15368}, head_sha=SHA, status="completed", conclusion="success",
                 id=i, check_suite={"id": 1 if i == 1 else 2}, started_at=START, completed_at=END)
            for i, name in enumerate(("Validate and test", "Analyze (actions)", "Analyze (python)"), 1)]
    runs = [dict(path=path, head_branch=branch, head_sha=SHA, event=event, status="completed",
                 name="CI" if i == 1 else ("Push on master" if ref == MASTER else "PR #1"),
                 conclusion="success", check_suite_id=i, created_at=START)
            for i, (path, branch, event) in enumerate([
                (".github/workflows/ci.yml", "master" if ref == MASTER else "feature",
                 "push" if ref == MASTER else "pull_request"),
                ("dynamic/github-code-scanning/codeql", "master" if ref == MASTER else ref, "dynamic"),
            ], 1)]
    scans = [dict(ref=ref, commit_sha=SHA, id=i, sarif_id=f"upload-{i}", category=f"/language:{lang}",
                  analysis_key="dynamic/github-code-scanning/codeql:analyze", tool={"name": "CodeQL"},
                  created_at="2026-01-01T00:00:45Z", error="", warning="", results_count=0, rules_count=20)
             for i, lang in enumerate(("actions", "python"), 1)]
    return {
        f"commits/{SHA}/check-runs": dict(check_runs=jobs, total_count=3),
        "actions/runs": dict(workflow_runs=runs, total_count=2),
        "pulls/1": {"head": {"ref": "feature", "sha": SHA}, "base": {"ref": "master"}},
        "code-scanning/default-setup": dict(state="configured", query_suite="extended", updated_at=OLD,
                                            languages=["python", "actions"], schedule="weekly"),
        "code-scanning/analyses": scans,
        "code-scanning/alerts": [],
    }


class ReleaseChecksTests(unittest.TestCase):
    def verify(self, data, ref=MASTER):
        with patch.object(gate, "get", side_effect=lambda path: data[path.split("?")[0]]):
            return gate.wait_for_checks(SHA, ref)

    def test_wait_only_polls_checks_until_all_jobs_finish_then_rechecks(self):
        for ref in (PR, MASTER):
            data = fixture(ref)
            paths = []

            def read(path):
                paths.append(path)
                response = deepcopy(data[path.split("?")[0]])
                if len(paths) == 1:
                    response["check_runs"][2].update(status="in_progress", conclusion=None)
                return response

            with patch.object(gate, "get", side_effect=read), patch.object(gate.time, "sleep") as sleep:
                self.assertEqual(gate.wait_for_checks(SHA, ref)[0], data["code-scanning/analyses"])
                sleep.assert_called_once()
                self.assertEqual(paths[0], paths[1])
                self.assertEqual(paths[1], paths[-1])
                self.assertIn("filter=latest", paths[0])
                self.assertIn(f"ref={ref}", paths[-2])

    def test_failed_ambiguous_truncated_or_replaced_jobs_block(self):
        key = f"commits/{SHA}/check-runs"
        for changes in ({"conclusion": "failure"}, {"conclusion": "skipped"}, {"conclusion": "cancelled"},
                        {"app": {"id": 1}}, {"head_sha": "b" * 40}, {"name": "Analyze (actions)"}, {"id": 1}):
            data = fixture(MASTER)
            data[key]["check_runs"][2].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.verify(data)
        data = fixture(MASTER)
        data[key]["total_count"] += 1
        with self.assertRaises(ValueError):
            self.verify(data)
        with patch.object(gate, "checks", side_effect=[{"job": 1}, None]), \
                patch.object(gate, "workflows_complete", return_value=True), \
                patch.object(gate, "verify_scans"), self.assertRaisesRegex(ValueError, "changed"):
            gate.wait_for_checks(SHA, MASTER)

    def test_missing_job_is_bounded_and_api_failure_is_not_success(self):
        data = fixture(MASTER)
        data[f"commits/{SHA}/check-runs"] = dict(check_runs=[], total_count=0)
        with patch.object(gate.time, "monotonic", side_effect=[0, 601]), self.assertRaisesRegex(RuntimeError, "Timed out"):
            self.verify(data)
        with patch.object(subprocess, "check_output", side_effect=subprocess.TimeoutExpired("gh", 20)) as request:
            with self.assertRaises(RuntimeError):
                gate.wait_for_checks(SHA, MASTER)
            self.assertIn("GET", request.call_args.args[0])
            self.assertGreater(request.call_args.kwargs["timeout"], 0)
            with self.assertRaises(ValueError):
                gate.wait_for_checks(SHA, "refs/heads/master&other=1")
            self.assertEqual(request.call_count, 1)
        with patch.object(subprocess, "check_output", return_value=b"{}") as request:
            gate.get("code-scanning/analyses/1", sarif=True)
            self.assertIn("Accept: application/sarif+json", request.call_args.args[0])

    def test_workflow_origin_pr_binding_and_scan_configuration(self):
        data = fixture(MASTER)
        data["actions/runs"]["workflow_runs"][1].update(status="in_progress", conclusion=None)
        with patch.object(gate.time, "monotonic", side_effect=[0, 601]), self.assertRaisesRegex(RuntimeError, "Timed out"):
            self.verify(data)
        data = fixture(MASTER)
        data["actions/runs"]["workflow_runs"][1]["name"] = "Scheduled"
        with self.assertRaises(ValueError):
            self.verify(data)
        for changes in ({"path": "other"}, {"check_suite_id": 1}, {"conclusion": "failure"},
                        {"head_branch": "master"}, {"event": "push"}):
            data = fixture(PR)
            data["actions/runs"]["workflow_runs"][1].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.verify(data, PR)
        data = fixture(PR)
        data["pulls/1"]["head"]["sha"] = "b" * 40
        with self.assertRaises(ValueError):
            self.verify(data, PR)
        for changes in ({"state": "disabled"}, {"query_suite": "default"}, {"languages": ["python"]},
                        {"schedule": None}, {"updated_at": END}):
            data = fixture(MASTER)
            data["code-scanning/default-setup"].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.verify(data)

    def test_only_current_unique_complete_clean_uploads_pass(self):
        for changes in ({"ref": PR}, {"commit_sha": "b" * 40}, {"category": "/language:ruby"},
                        {"analysis_key": "other"}, {"tool": {"name": "other"}}, {"created_at": OLD},
                        {"created_at": "2026-01-01T00:02:00Z"}, {"results_count": 1}, {"results_count": False},
                        {"warning": "partial"}, {"error": "error"}, {"rules_count": 0}, {"id": 1},
                        {"sarif_id": "upload-1"}):
            data = fixture(MASTER)
            data["code-scanning/analyses"][1].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.verify(data)
        data = fixture(MASTER)
        scans = data["code-scanning/analyses"]
        scans.append(dict(scans[0], created_at=OLD))
        self.assertEqual(self.verify(data)[0], scans[:2])
        scans[-1]["created_at"] = END
        with self.assertRaises(ValueError):
            self.verify(data)
        data = fixture(MASTER)
        data["code-scanning/alerts"].append({"number": 1})
        with self.assertRaises(ValueError):
            self.verify(data)
