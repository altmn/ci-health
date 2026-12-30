"""Offline fixtures protect accounting, collection completeness and comparisons."""

import copy
from datetime import datetime, timedelta, timezone
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "skills/ci-health/scripts/ci_health.py"
SPEC = importlib.util.spec_from_file_location("ci_health", SCRIPT)
ci = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ci)
START = datetime(2026, 1, 1, tzinfo=timezone.utc)
END = START + timedelta(hours=1)


def run(identity=1, created=START, attempts=1, outcome="success"):
    return {"id": identity, "created_at": ci.iso(created), "updated_at": ci.iso(created + timedelta(minutes=5)),
            "run_attempt": attempts, "status": "completed", "conclusion": outcome,
            "path": ".github/workflows/ci.yml", "event": "pull_request", "head_sha": "a" * 40}


def job(identity=10, run_id=1, seconds=30, outcome="success", labels=None):
    return {"id": identity, "run_id": run_id, "name": "test", "status": "completed", "conclusion": outcome,
            "started_at": ci.iso(START), "completed_at": ci.iso(START + timedelta(seconds=seconds)) if seconds is not None else None,
            "labels": labels if labels is not None else ["ubuntu-latest"], "steps": []}


def successful_shard(identity, attempt, offset=0):
    start = START + timedelta(seconds=offset)
    step = {"number": 1, "name": "Test", "status": "completed", "conclusion": "success",
            "started_at": ci.iso(start), "completed_at": ci.iso(start + timedelta(seconds=30))}
    return {**job(identity), "name": "browser (2/4)", "head_sha": "a" * 40, "run_attempt": attempt,
            "runner_id": 45, "runner_name": "runner-45", "runner_group_id": 1 if attempt == 1 else None,
            "started_at": step["started_at"], "completed_at": step["completed_at"], "steps": [step]}


class FakeAPI:
    def __init__(self, runs=None, jobs=None, capped=False, changed=False):
        self.runs = runs if runs is not None else [run()]
        self.jobs = jobs if jobs is not None else {(1, 1): [job()]}
        self.capped, self.changed = capped, changed
        self.requests = []

    def get(self, endpoint, params):
        self.requests.append((endpoint, dict(params)))
        parts = endpoint.split("/")
        if parts[-1] == "runs":
            lower, upper = map(ci.timestamp, params["created"].split(".."))
            if self.capped and upper - lower >= timedelta(seconds=1):
                return {"total_count": 1000, "workflow_runs": []}
            rows = [item for item in self.runs if lower <= ci.timestamp(item["created_at"]) <= upper]
            page = params.get("page", 1)
            return {"total_count": len(rows), "workflow_runs": copy.deepcopy(rows[(page-1)*100:page*100])}
        run_id = int(parts[5])
        original = next(item for item in self.runs if item["id"] == run_id)
        if "attempts" in parts:
            attempt = int(parts[7])
            if parts[-1] == "jobs":
                rows = self.jobs[(run_id, attempt)]
                page = params.get("page", 1)
                return {"total_count": len(rows), "jobs": copy.deepcopy(rows[(page-1)*100:page*100])}
            return {**copy.deepcopy(original), "run_attempt": attempt}
        result = copy.deepcopy(original)
        if self.changed:
            result["run_attempt"] += 1
        return result


class RerunAPI(FakeAPI):
    def __init__(self, *attempts):
        super().__init__([run(attempts=len(attempts))], {(1, i): rows for i, rows in enumerate(attempts, 1)})

    def get(self, endpoint, params):
        result = super().get(endpoint, params)
        if "run_attempt" in result:
            result["run_started_at"] = ci.iso(START + timedelta(minutes=result["run_attempt"] - 1))
        return result


def manifest(complete=True):
    return {"schema": ci.CAPTURE_SCHEMA, "definitions": ci.DEFINITIONS, "cohort": ci.COHORT,
            "repository": "owner/repo", "host": "github.com", "complete": complete,
            "start_inclusive": ci.iso(START), "end_exclusive": ci.iso(END), "capture_finished_at": ci.iso(END),
            "counts": {"runs": 1, "attempts": 1, "physical_jobs": 1, "raw_responses": 0}, "issues": []}


def rates():
    return {"schema": "ci-health.rates/v1", "currency": "USD", "effective_date": "2026-01-01",
            "rates": [{"id": "linux", "labels_all": ["ubuntu-latest"], "per_minute": "0.01", "quantum_seconds": 60, "minimum_seconds": 0}]}


def report(seconds=30, identity=1, event="pull_request", rate=None, evidence=None):
    item = run(identity)
    item["event"] = event
    return ci.summarize(manifest(), {"runs": [item], "attempts": [item], "jobs": [job(10+identity, identity, seconds)]}, rate, evidence)


class CollectionTests(unittest.TestCase):
    def capture(self, api, start=START, end=END):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        output = Path(temporary.name) / "capture"
        result = ci.Collector(api, output, "owner/repo", start, end).execute()
        return output, result

    def test_collects_all_attempts_deduplicates_carried_success(self):
        api = FakeAPI([run(attempts=2)], {(1, 1): [job(10, seconds=30), job(11, seconds=20, outcome="failure")],
                                              (1, 2): [job(10, seconds=30), job(12, seconds=15)]})
        output, result = self.capture(api)
        self.assertTrue(result["complete"])
        self.assertEqual(result["counts"]["physical_jobs"], 3)
        loaded, data = ci.load_capture(output)
        self.assertEqual(data["jobs"][0]["observed_in_attempts"], [1, 2])
        summary = ci.summarize(loaded, data)
        self.assertEqual(summary["demand"]["total_runner_seconds"], 65)
        self.assertEqual(summary["counts"]["jobs_by_outcome"], {"success": 2, "failure": 1})

    def test_reissued_success_counts_once_but_real_rerun_still_counts(self):
        api = RerunAPI([successful_shard(10, 1)], [successful_shard(20, 2)],
                       [successful_shard(30, 3)], [successful_shard(40, 4, offset=180)])
        output, result = self.capture(api)
        self.assertTrue(result["complete"], result["issues"])
        loaded, data = ci.load_capture(output)
        self.assertEqual({j["id"]: j["observed_in_attempts"] for j in data["jobs"]},
                         {10: [1, 2, 3], 40: [4]})
        self.assertEqual(next(j for j in data["jobs"] if j["id"] == 10)["reissued_ids"], [20, 30])
        received = [j["id"] for path in sorted((output / "raw").glob("*.json"))
                    for j in json.loads(path.read_text())["body"].get("jobs", [])]
        self.assertEqual(received, [10, 20, 30, 40])
        summary = ci.summarize(loaded, data, rates())
        self.assertEqual(summary["counts"]["physical_jobs"], 2)
        self.assertEqual(summary["counts"]["steps_by_outcome"], {"success": 2})
        self.assertEqual(summary["run_rows"][0]["executed_jobs"], 2)
        self.assertEqual(summary["demand"]["total_runner_seconds"], 60)
        self.assertAlmostEqual(summary["cost"]["total_estimated_cost"], .02)
        overall = summary["cost"]["billing_overhead"]["overall"]
        self.assertEqual(overall["priced_subset"]["estimated_billable_seconds"], 120)
        ci.validate_summary(summary)

    def test_legacy_capture_reconciles_in_memory_and_rejects_alias_collision(self):
        api = RerunAPI([successful_shard(10, 1)], [successful_shard(20, 2)])
        with patch.object(ci, "VERSION", "0.2.0"), patch.object(ci, "reconcile_jobs", side_effect=lambda jobs, attempts: jobs):
            output, original = self.capture(api)
        self.assertEqual(original["counts"]["physical_jobs"], 2)
        for _ in range(2):
            loaded, data = ci.load_capture(output)
            self.assertEqual(loaded["counts"]["physical_jobs"], 1)
            self.assertEqual(ci.summarize(loaded, data)["demand"]["total_runner_seconds"], 30)
        self.assertEqual(len(json.loads((output / "normalized.json").read_text())["jobs"]), 2)
        data["jobs"][0]["reissued_ids"] = [10]
        with self.assertRaises(ci.MeasurementError):
            ci.validate_normalized(loaded, data)

    def test_legacy_null_defaults_do_not_erase_real_cancellation_time(self):
        api = FakeAPI(jobs={(1, 1): [job(seconds=12, outcome="cancelled"),
                                    dict(job(11, seconds=0, outcome="cancelled"), runner_id=None, runner_name=None)]})
        original = ci.Collector.add_job

        def legacy_add(collector, record, run_id, attempt):
            original(collector, record, run_id, attempt)
            collector.jobs[record["id"]].update(runner_id=None, runner_name=None)

        with patch.object(ci, "VERSION", "0.2.0"), patch.object(ci.Collector, "add_job", legacy_add):
            output, _ = self.capture(api)
        summary = ci.summarize(*ci.load_capture(output), rates())
        self.assertEqual(summary["demand"]["total_runner_seconds"], 12)
        self.assertEqual(summary["run_rows"][0]["executed_jobs"], 1)

    def test_bad_late_attempt_keeps_original_diagnostic_inventory(self):
        class BrokenClock(RerunAPI):
            def get(self, endpoint, params):
                result = super().get(endpoint, params)
                if endpoint.endswith("/attempts/3"):
                    result["run_started_at"] = "invalid"
                return result

        api = BrokenClock([successful_shard(10, 1), successful_shard(11, 1, 10)],
                          [successful_shard(20, 2)], [successful_shard(31, 3, 10)])
        output, result = self.capture(api)
        self.assertFalse(result["complete"])
        loaded, data = ci.load_capture(output)
        self.assertEqual(len(data["jobs"]), 4)
        self.assertFalse(any("reissued_ids" in j for j in data["jobs"]))
        self.assertIsNone(ci.summarize(loaded, data)["demand"]["total_runner_seconds"])

    def test_reissued_id_needs_matching_execution_evidence(self):
        first, second = successful_shard(10, 1), successful_shard(20, 2)
        changed_step = {**second["steps"][0], "started_at": ci.iso(START + timedelta(seconds=1))}
        for changed in ({"runner_id": 46}, {"runner_name": "another"}, {"head_sha": "b" * 40},
                        {"name": "browser (3/4)"}, {"labels": ["other"]}, {"steps": [changed_step]},
                        {"conclusion": "failure"}):
            with self.subTest(changed=changed):
                output, _ = self.capture(RerunAPI([first], [{**second, **changed}]))
                _, data = ci.load_capture(output)
                self.assertEqual({j["id"] for j in data["jobs"]}, {10, 20})

    def test_coincident_jobs_are_not_deduplicated_without_a_prior_success(self):
        first, second = successful_shard(10, 1), successful_shard(20, 2)
        for api in (RerunAPI([first, successful_shard(20, 1)]),
                    FakeAPI([run(attempts=2)], {(1, 1): [first], (1, 2): [second]}),
                    RerunAPI([successful_shard(10, 1, offset=45)], [successful_shard(20, 2, offset=45)]),
                    RerunAPI([{**first, "steps": []}], [{**second, "steps": []}]),
                    RerunAPI([{**first, "conclusion": "failure"}], [{**second, "conclusion": "failure"}])):
            with self.subTest(jobs=api.jobs):
                output, _ = self.capture(api)
                _, data = ci.load_capture(output)
                self.assertEqual(len(data["jobs"]), 2)

    def test_fetches_every_job_page(self):
        api = FakeAPI(jobs={(1, 1): [job(identity=i) for i in range(201)]})
        _, result = self.capture(api)
        self.assertTrue(result["complete"])
        self.assertEqual(result["counts"]["physical_jobs"], 201)
        self.assertEqual([params["page"] for endpoint, params in api.requests if endpoint.endswith("/jobs")], [1, 2, 3])

    def test_capped_search_is_split_and_half_open_end_excluded(self):
        rows = [run(identity, START + timedelta(seconds=identity % 2)) for identity in range(1, 1001)]
        rows.append(run(1001, START + timedelta(seconds=2)))
        api = FakeAPI(rows, capped=True)
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            (output / "raw").mkdir()
            collector = ci.Collector(api, output, "owner/repo", START, START + timedelta(seconds=2))
            collector.run_window(collector.start, collector.end)
            self.assertEqual(len(collector.runs), 1000)
            self.assertNotIn(1001, collector.runs)

    def test_split_search_reconciles_known_parent_count(self):
        rows = [run(identity, START + timedelta(seconds=identity % 2)) for identity in range(1, 1001)]
        class DeletedBetweenReads(FakeAPI):
            def get(self, endpoint, params):
                result = super().get(endpoint, params)
                if endpoint.endswith("/runs") and result["total_count"] >= 1000:
                    self.runs.pop()
                return result
        api = DeletedBetweenReads(rows)
        _, result = self.capture(api, end=START + timedelta(seconds=2))
        self.assertFalse(result["complete"])
        self.assertIn("underflow", result["issues"][0]["detail"])

    def test_one_second_search_cap_fails_loudly(self):
        class Capped(FakeAPI):
            def get(self, endpoint, params):
                return {"total_count": 1000, "workflow_runs": []}
        output, result = self.capture(Capped(), end=START + timedelta(seconds=1))
        self.assertFalse(result["complete"])
        self.assertIn("capped", result["issues"][0]["detail"])
        self.assertTrue((output / "checksums.sha256").exists())

    def test_changed_attempt_count_marks_capture_incomplete(self):
        _, result = self.capture(FakeAPI(changed=True))
        self.assertFalse(result["complete"])
        self.assertIn("run_changed", [item["code"] for item in result["issues"]])

    def test_final_pass_detects_earlier_run_change_during_later_fetch(self):
        class LateChange(FakeAPI):
            def get(self, endpoint, params):
                result = super().get(endpoint, params)
                if endpoint.endswith("/runs/2/attempts/1/jobs"):
                    self.runs[0]["run_attempt"] = 2
                return result
        api = LateChange([run(), run(2)], {(1, 1): [job()], (2, 1): [job(20, 2)]})
        _, result = self.capture(api)
        self.assertFalse(result["complete"])
        self.assertEqual(len(result["run_rechecks"]), 2)
        self.assertTrue(all(item["observed_at"] for item in result["run_rechecks"]))
        self.assertIn("run_changed", [item["code"] for item in result["issues"]])

    def test_missing_execution_end_preserved(self):
        output, result = self.capture(FakeAPI(jobs={(1, 1): [job(seconds=None)]}))
        self.assertFalse(result["complete"])
        summary = ci.summarize(*ci.load_capture(output))
        self.assertIsNone(summary["demand"]["total_runner_seconds"])
        self.assertEqual(summary["demand"]["jobs_missing_duration"], 1)
        self.assertIsNone(summary["run_rows"][0]["runner_seconds"])

    def test_runnerless_skipped_placeholder_bypasses_interval_validation(self):
        for labels in ([], ["ubuntu-latest"]):
            with self.subTest(labels=labels):
                skipped = job(seconds=-1, outcome="skipped", labels=labels)
                skipped.update(runner_id=0, runner_name="")
                output, result = self.capture(FakeAPI(jobs={(1, 1): [skipped]}))
                self.assertTrue(result["complete"])
                loaded, data = ci.load_capture(output)
                self.assertEqual(data["jobs"][0]["completed_at"], skipped["completed_at"])
                summary = ci.summarize(loaded, data, rates())
                self.assertEqual(summary["demand"]["total_runner_seconds"], 0)
                self.assertEqual(summary["demand"]["jobs_missing_duration"], 0)
                self.assertEqual(summary["run_rows"][0]["executed_jobs"], 0)
                self.assertEqual(summary["job_duration_seconds_by_outcome"]["skipped"]["n"], 0)
                self.assertEqual(summary["cost"]["total_estimated_cost"], 0)

    def test_cancelled_placeholders_do_not_hide_executed_cancellation(self):
        placeholders = [{**job(i, seconds=seconds, outcome="cancelled"), "runner_id": runner_id,
                         "runner_name": runner_name} for i, seconds, runner_id, runner_name in
                        [(10, -1, None, None), (11, 0, 0, ""), (12, None, None, None)]]
        executed = {**job(13, seconds=12, outcome="cancelled"), "runner_id": 7, "runner_name": "runner-7"}
        api = FakeAPI([run(outcome="cancelled")], {(1, 1): [*placeholders, executed]})
        output, result = self.capture(api)
        self.assertTrue(result["complete"], result["issues"])
        loaded, data = ci.load_capture(output)
        summary = ci.summarize(loaded, data, rates())
        self.assertEqual(summary["demand"]["total_runner_seconds"], 12)
        self.assertEqual(summary["demand"]["jobs_missing_duration"], 0)
        self.assertEqual(summary["run_rows"][0]["executed_jobs"], 1)
        self.assertEqual(summary["run_rows"][0]["runner_seconds"], 12)
        self.assertEqual(summary["job_duration_seconds_by_outcome"]["cancelled"]["n"], 1)
        self.assertEqual(summary["cost"]["status_counts"], {"not_executed": 3, "estimated": 1})
        self.assertAlmostEqual(summary["cost"]["total_estimated_cost"], .01)
        self.assertTrue(summary["cost"]["billing_overhead"]["overall"]["complete"])
        ci.validate_summary(summary)

    def test_negative_cancellation_needs_explicit_no_execution_evidence(self):
        cancelled = job(outcome="cancelled", seconds=-1)
        for fields in ({}, {"runner_id": None}, {"runner_name": None},
                       {"runner_id": 7, "runner_name": None}, {"runner_id": None, "runner_name": "runner"},
                       {"runner_id": None, "runner_name": None, "steps": [{"conclusion": "cancelled"}]}):
            with self.subTest(fields=fields):
                _, result = self.capture(FakeAPI(jobs={(1, 1): [{**cancelled, **fields}]}))
                self.assertFalse(result["complete"])

    def test_missing_runner_fields_do_not_prove_nonexecution(self):
        for fields in ({}, {"runner_id": None}, {"runner_name": None}):
            with self.subTest(fields=fields):
                cancelled = {**job(outcome="cancelled", seconds=12), **fields}
                output, result = self.capture(FakeAPI(jobs={(1, 1): [cancelled]}))
                self.assertTrue(result["complete"], result["issues"])
                summary = ci.summarize(*ci.load_capture(output), rates())
                self.assertEqual(summary["demand"]["total_runner_seconds"], 12)
                self.assertEqual(summary["run_rows"][0]["executed_jobs"], 1)
                self.assertAlmostEqual(summary["cost"]["total_estimated_cost"], .01)

    def test_skipped_step_placeholder_has_no_execution_interval(self):
        executed = job()
        executed["steps"] = [{"name": "conditional", "status": "completed", "conclusion": "skipped",
                              "started_at": ci.iso(START), "completed_at": ci.iso(START - timedelta(seconds=1))}]
        output, result = self.capture(FakeAPI(jobs={(1, 1): [executed]}))
        self.assertTrue(result["complete"])
        summary = ci.summarize(*ci.load_capture(output))
        self.assertEqual(summary["demand"]["total_runner_seconds"], 30)
        self.assertEqual(summary["counts"]["steps_by_outcome"], {"skipped": 1})
        self.assertEqual(summary["step_duration_seconds_by_outcome"]["skipped"]["n"], 0)

    def test_negative_executed_intervals_are_rejected_without_clamping(self):
        for negative_step in (False, True):
            with self.subTest(negative_step=negative_step):
                executed = job(seconds=30 if negative_step else -1)
                if negative_step:
                    executed["steps"] = [{"name": "test", "status": "completed", "conclusion": "success",
                                          "started_at": ci.iso(START), "completed_at": ci.iso(START - timedelta(seconds=1))}]
                output, result = self.capture(FakeAPI(jobs={(1, 1): [executed]}))
                self.assertFalse(result["complete"])
                self.assertIn("Negative execution duration", result["issues"][0]["detail"])
                with self.assertRaisesRegex(ci.MeasurementError, "Negative execution duration"):
                    ci.load_capture(output)

    def test_skipped_job_with_runner_or_steps_is_not_silently_free(self):
        evidence = ({"runner_id": 7}, {"runner_name": "allocated-runner"},
                    {"steps": [{"name": "conditional", "conclusion": "skipped"}]},
                    {"steps": [{"name": "test", "conclusion": "success"}]})
        for fields in evidence:
            with self.subTest(fields=fields):
                skipped = {**job(seconds=0, outcome="skipped"), **fields}
                output, result = self.capture(FakeAPI(jobs={(1, 1): [skipped]}))
                self.assertFalse(result["complete"])
                with self.assertRaisesRegex(ci.MeasurementError, "Skipped job"):
                    ci.load_capture(output)
                with self.assertRaisesRegex(ci.MeasurementError, "Skipped job"):
                    ci.price_job(skipped, rates())

    def test_skipped_step_still_requires_an_object(self):
        executed = job()
        executed["steps"] = ["skipped"]
        output, result = self.capture(FakeAPI(jobs={(1, 1): [executed]}))
        self.assertFalse(result["complete"])
        with self.assertRaisesRegex(ci.MeasurementError, "Invalid step record"):
            ci.load_capture(output)

    def test_partial_pagination_fails_loudly(self):
        class Partial(FakeAPI):
            def get(self, endpoint, params):
                response = super().get(endpoint, params)
                if endpoint.endswith("/jobs"):
                    response["total_count"] += 1
                return response
        _, result = self.capture(Partial())
        self.assertFalse(result["complete"])
        self.assertIn("pagination", result["issues"][0]["detail"])

    def test_malformed_api_records_finalize_incomplete_capture(self):
        for field in ("workflow_runs", "jobs"):
            for invalid in (None, [], "record", {"id": []}):
                with self.subTest(field=field, invalid=invalid):
                    class Malformed(FakeAPI):
                        def get(self, endpoint, params):
                            body = super().get(endpoint, params)
                            if field in body:
                                return {"total_count": 1, field: [invalid]}
                            return body
                    output, result = self.capture(Malformed())
                    self.assertFalse(result["complete"])
                    self.assertIn("collection_error", [item["code"] for item in result["issues"]])
                    loaded, _ = ci.load_capture(output)
                    self.assertFalse(loaded["complete"])
                    self.assertGreater(result["counts"]["raw_responses"], 0)
                    self.assertTrue((output / "checksums.sha256").exists())

    def test_named_overhead_goes_only_to_private_report(self):
        record = {**job(seconds=15), "name": "internal-matrix-entry"}
        capture, _ = self.capture(FakeAPI(jobs={(1, 1): [record]}))
        card = capture.parent / "rates.json"
        card.write_text(json.dumps(rates()))
        args = ["summarize", str(capture), "--rates", str(card)]
        destination = capture.parent / "report.json"
        with patch.object(ci.sys, "stdout", new_callable=io.StringIO) as stdout, \
                patch.object(ci.sys, "stderr", new_callable=io.StringIO) as stderr:
            self.assertEqual(ci.main(args), 0)
            self.assertEqual(ci.main(args + ["--out", str(destination)]), 0)
        self.assertNotIn(record["name"], stdout.getvalue() + stderr.getvalue())
        self.assertEqual(destination.stat().st_mode & 0o077, 0)
        saved = json.loads(destination.read_text())
        family = saved["cost"].pop("billing_overhead")["by_job_family"][0]
        self.assertEqual(family["job_name"], record["name"])
        self.assertEqual(family["priced_subset"]["rounding_seconds"], 45)
        self.assertEqual(saved, json.loads(stdout.getvalue()))

    def test_cli_evidence_shapes_use_typed_error_without_report(self):
        capture, _ = self.capture(FakeAPI())
        evidence = capture.parent / "evidence.json"
        valid = {"schema": "ci-health.evidence/v1", "runs": {}}
        for index, value in enumerate(([], "evidence", 1, False, None, valid)):
            destination = capture.parent / f"report-{index}.json"
            evidence.write_text(json.dumps(value))
            result = subprocess.run([ci.sys.executable, "-B", str(SCRIPT), "summarize", str(capture),
                                     "--evidence", str(evidence), "--out", str(destination)],
                                    capture_output=True, text=True, timeout=20)
            with self.subTest(value=value):
                if value == valid:
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertTrue(json.loads(destination.read_text())["complete"])
                else:
                    self.assertEqual(result.returncode, 2, result.stderr)
                    self.assertTrue(result.stderr.startswith("ci-health: "))
                    self.assertNotIn("Traceback", result.stderr)
                    self.assertEqual(result.stdout, "")
                    self.assertFalse(destination.exists())

    def test_capture_cannot_overwrite_or_pass_tampered_checksum(self):
        output, _ = self.capture(FakeAPI())
        original = ci.digest(output / "normalized.json")
        with self.assertRaises(FileExistsError):
            ci.Collector(FakeAPI(), output, "owner/repo", START, END).execute()
        self.assertEqual(ci.digest(output / "normalized.json"), original)
        (output / "normalized.json").write_text("{}")
        with self.assertRaisesRegex(ci.MeasurementError, "checksum failed"):
            ci.load_capture(output)

    def test_only_read_endpoints_no_logs_artifacts(self):
        api = FakeAPI()
        self.capture(api)
        self.assertTrue(all("/actions/runs" in endpoint for endpoint, _ in api.requests))
        self.assertFalse(any("logs" in endpoint or "artifacts" in endpoint for endpoint, _ in api.requests))

    def test_unlisted_raw_file_is_rejected(self):
        output, _ = self.capture(FakeAPI())
        (output / "raw/999999.json").write_text("{}")
        with self.assertRaisesRegex(ci.MeasurementError, "file set"):
            ci.load_capture(output)

    def test_structural_validation_rejects_orphan_job_even_with_new_checksum(self):
        output, _ = self.capture(FakeAPI())
        path = output / "normalized.json"
        data = json.loads(path.read_text())
        data["jobs"][0]["run_id"] = 999
        path.write_text(json.dumps(data))
        checksum = output / "checksums.sha256"
        lines = checksum.read_text().splitlines()
        checksum.write_text("\n".join(ci.digest(path) + "  normalized.json" if line.endswith("  normalized.json") else line for line in lines) + "\n")
        with self.assertRaisesRegex(ci.MeasurementError, "reference"):
            ci.load_capture(output)


class SummaryTests(unittest.TestCase):
    def test_cancelled_consumption_separate_from_success_latency(self):
        data = {"runs": [run()], "attempts": [], "jobs": [job(10, seconds=30), job(11, seconds=12, outcome="cancelled")]}
        summary = ci.summarize(manifest(), data)
        self.assertEqual(summary["demand"]["total_runner_seconds"], 42)
        self.assertEqual(summary["job_duration_seconds_by_outcome"]["success"]["mean"], 30)
        self.assertEqual(summary["job_duration_seconds_by_outcome"]["cancelled"]["mean"], 12)

    def test_skipped_job_not_executed_even_if_api_has_timestamps(self):
        skipped = job(outcome="skipped", seconds=0)
        summary = ci.summarize(manifest(), {"runs": [run()], "attempts": [], "jobs": [skipped]}, rates())
        self.assertEqual(summary["run_rows"][0]["executed_jobs"], 0)
        self.assertEqual(summary["job_duration_seconds_by_outcome"]["skipped"]["n"], 0)
        self.assertEqual(summary["cost"]["total_estimated_cost"], 0)

    def test_rounding_is_per_job_and_minimum_is_explicit(self):
        data = {"runs": [run()], "attempts": [], "jobs": [job(10, seconds=61), job(11, seconds=61)]}
        summary = ci.summarize(manifest(), data, rates())
        self.assertAlmostEqual(summary["cost"]["total_estimated_cost"], .04)
        card = rates()
        card["rates"][0]["minimum_seconds"] = 180
        self.assertAlmostEqual(ci.price_job(job(seconds=1), card)["amount"], .03)

    def test_four_short_jobs_run_for_one_minute_but_bill_four(self):
        jobs = [job(i, seconds=15) for i in range(4)]
        jobs.append(job(4, seconds=-1, outcome="skipped"))
        summary = ci.summarize(manifest(), {"runs": [run()], "jobs": jobs}, rates())
        overhead = summary["cost"]["billing_overhead"]
        overall = overhead["overall"]
        self.assertTrue(overall["complete"])
        self.assertEqual(overall["priced_jobs"], 4)
        self.assertEqual(overall["unknown_cost_jobs"], 0)
        self.assertEqual(len(overhead["by_job_family"]), 1)
        subset = overall["priced_subset"]
        self.assertEqual(overhead["by_job_family"][0]["priced_subset"], subset)
        self.assertEqual(subset["runner_seconds"], 60)
        self.assertEqual(subset["estimated_billable_seconds"], 240)
        self.assertEqual(subset["minimum_seconds"], 0)
        self.assertEqual(subset["rounding_seconds"], 180)
        self.assertEqual(subset["overhead_seconds"], 180)
        self.assertAlmostEqual(subset["rounding_cost"], .03)
        self.assertAlmostEqual(subset["overhead_share_of_cost"], .75)

    def test_overhead_separates_minimum_from_rounding_and_ranks_by_cost(self):
        card = rates()
        card["rates"][0]["minimum_seconds"] = 90
        runs = [run(), {**run(2), "event": "push"}, {**run(3), "path": "other.yml"}]
        jobs = [job(seconds=120), job(11, 2, 30, "cancelled"), job(12, 3, 60),
                {**job(13, seconds=80), "name": "other"}]
        overhead = ci.summarize(manifest(), {"runs": runs, "jobs": jobs}, card)["cost"]["billing_overhead"]
        rows = overhead["by_job_family"]
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows[0]["event"], "push")
        self.assertEqual(rows[1]["workflow_path"], "other.yml")
        self.assertEqual(rows[2]["job_name"], "other")
        top = rows[0]["priced_subset"]
        self.assertEqual(top["minimum_seconds"], 60)
        self.assertEqual(top["rounding_seconds"], 30)
        self.assertEqual(top["overhead_seconds"], 90)
        self.assertAlmostEqual(top["minimum_cost"], .01)
        self.assertAlmostEqual(top["rounding_cost"], .005)
        self.assertAlmostEqual(top["overhead_cost"], .015)
        self.assertEqual(rows[3]["priced_subset"]["overhead_cost"], 0)

    def test_overhead_discloses_unpriced_jobs_and_incomplete_captures(self):
        jobs = [job(), job(11, labels=["other"]), {**job(12, seconds=None), "name": "pending"}]
        summary = ci.summarize(manifest(False), {"runs": [run()], "jobs": jobs}, rates())
        overhead = summary["cost"]["billing_overhead"]
        self.assertFalse(overhead["overall"]["complete"])
        self.assertEqual(overhead["overall"]["unknown_cost_jobs"], 2)
        self.assertEqual(overhead["overall"]["priced_subset"]["runner_seconds"], 30)
        self.assertEqual(overhead["by_job_family"][0]["unknown_cost_jobs"], 1)
        self.assertIsNone(overhead["by_job_family"][1]["priced_subset"])
        partial = ci.summarize(manifest(False), {"runs": [run()], "jobs": [job()]}, rates())
        self.assertFalse(partial["cost"]["billing_overhead"]["by_job_family"][0]["complete"])
        self.assertIsNone(report()["cost"]["billing_overhead"])
        free = rates()
        free["rates"][0]["per_minute"] = 0
        self.assertIsNone(report(rate=free)["cost"]["billing_overhead"]["overall"]["priced_subset"]["overhead_share_of_cost"])

    def test_billing_breakdown_is_optional_for_v1_comparisons(self):
        old = report(rate=rates())
        del old["cost"]["billing_overhead"]
        new = report(rate=rates())
        self.assertEqual(ci.compare(old, new)["baseline_weighted_means"]["estimated_cost"]["relative_change"], 0)

    def test_missing_and_ambiguous_rates_stay_unknown(self):
        card = rates()
        card["rates"].append({**card["rates"][0], "id": "also-linux"})
        summary = report(rate=card)
        self.assertIsNone(summary["cost"]["total_estimated_cost"])
        self.assertIsNone(summary["cost"]["billing_overhead"]["overall"]["priced_subset"])
        self.assertEqual(summary["cost"]["status_counts"], {"ambiguous_rate": 1})
        self.assertEqual(ci.price_job(job(labels=["windows-latest"]), rates())["status"], "unmatched_rate")

    def test_negative_duration_and_invalid_rates_rejected(self):
        with self.assertRaisesRegex(ci.MeasurementError, "Negative"):
            ci.duration(job(seconds=-1))
        card = rates()
        card["rates"][0]["quantum_seconds"] = 0
        with self.assertRaises(ci.MeasurementError):
            ci.validate_rates(card)

    def test_no_rate_card_is_not_zero_cost(self):
        summary = report()
        self.assertIsNone(summary["cost"]["total_estimated_cost"])
        self.assertIsNone(summary["cost"]["known_estimated_cost"])

    def test_percentiles_nearest_rank_and_empty_unknown(self):
        result = ci.distribution([None, 1, 2, 3, 4, 5])
        self.assertEqual((result["n"], result["p50"], result["p95"]), (5, 3, 5))
        self.assertIsNone(ci.distribution([])["mean"])

    def test_evidence_cannot_silently_reference_wrong_capture(self):
        evidence = {"schema": "ci-health.evidence/v1", "runs": {"999": {"workload_label": "leaf"}}}
        with self.assertRaisesRegex(ci.MeasurementError, "outside"):
            report(evidence=evidence)


def replay(outcomes, offset=0):
    capture = manifest()
    capture["counts"].update(runs=len(outcomes), attempts=len(outcomes), physical_jobs=len(outcomes))
    runs, jobs = [], []
    evidence = {"schema": "ci-health.evidence/v1", "runs": {}}
    for i, (outcome, seconds) in enumerate(outcomes, 1):
        identity = offset + i
        sha = f"{i:040x}"
        runs.append(dict(run(identity, outcome=outcome), head_sha=sha))
        jobs.append(job(identity + 10, identity, seconds, outcome))
        evidence["runs"][str(identity)] = {
            "workload_label": "leaf", "pair_key": f"case-{i}", "tested_sha": sha,
            "test_manifest_sha256": "b" * 64}
    return ci.summarize(capture, {"runs": runs, "attempts": runs, "jobs": jobs}, rates(), evidence)


class CompareTests(unittest.TestCase):
    def test_baseline_weighted_means_and_outcome_counts(self):
        before, after = report(60, rate=rates()), report(30, rate=rates())
        result = ci.compare(before, after)
        self.assertEqual(result["baseline_weighted_means"]["runner_seconds"]["relative_change"], -.5)
        self.assertEqual(result["cost_basis"], "constant-rate estimate")
        self.assertEqual(result["stratum_results"][0]["before_outcomes"], {"success": 1})

    def test_missing_stratum_never_renormalizes_or_drops(self):
        before, after = report(60), report(30, event="push")
        result = ci.compare(before, after)
        self.assertEqual(len(result["stratum_results"]), 2)
        self.assertFalse(result["baseline_weighted_means"]["runner_seconds"]["supported"])
        self.assertIsNone(result["baseline_weighted_means"]["runner_seconds"]["after"])

    def test_missing_metric_disables_full_normalization(self):
        before, after = report(rate=rates()), report(rate=rates())
        after["run_rows"][0]["estimated_cost"] = None
        result = ci.compare(before, after)
        self.assertFalse(result["baseline_weighted_means"]["estimated_cost"]["supported"])

    def test_incompatible_and_incomplete_reports_rejected(self):
        before, after = report(), report()
        after["cohort"] = "activity"
        with self.assertRaisesRegex(ci.MeasurementError, "cohort"):
            ci.compare(before, after)
        after = report()
        after["complete"] = False
        with self.assertRaisesRegex(ci.MeasurementError, "complete"):
            ci.compare(before, after)

    def test_changed_currency_cannot_be_subtracted(self):
        card = rates()
        card["currency"] = "EUR"
        result = ci.compare(report(rate=rates()), report(rate=card))
        self.assertFalse(result["baseline_weighted_means"]["estimated_cost"]["supported"])

    def test_different_rates_flag_price_confounding(self):
        card = rates()
        card["rates"][0]["per_minute"] = "0.02"
        result = ci.compare(report(rate=rates()), report(rate=card))
        self.assertEqual(result["cost_basis"], "different/absent rate cards")
        self.assertTrue(any("constant-rate" in flag for flag in result["flags"]))

    def test_declared_pairs_require_matching_inputs(self):
        evidence = {"schema": "ci-health.evidence/v1", "runs": {"1": {
            "workload_label": "leaf", "pair_key": "case-1", "tested_sha": "a"*40, "test_manifest_sha256": "b"*64}}}
        before, after = report(60, evidence=evidence), report(30, evidence=evidence)
        result = ci.compare(before, after, paired=True)
        self.assertEqual(result["paired_differences"]["runner_seconds"]["mean"], -30)
        after["run_rows"][0]["tested_sha"] = "c"*40
        with self.assertRaisesRegex(ci.MeasurementError, "tested_sha"):
            ci.compare(before, after, paired=True)

    def test_same_totals_and_marginals_distinguish_swapped_failures(self):
        baseline = replay([("success", 100), ("failure", 100)])
        stable = replay([("success", 80), ("failure", 20)], 100)
        swapped = replay([("failure", 20), ("success", 80)], 100)
        swapped["run_rows"].reverse()  # Match by identity, never by row order.
        a, b = [ci.compare(baseline, candidate, paired=True) for candidate in (stable, swapped)]
        self.assertEqual(a["baseline_weighted_means"], b["baseline_weighted_means"])
        self.assertEqual(a["paired_differences"], b["paired_differences"])
        self.assertEqual(a["paired_differences"]["runner_seconds"]["mean"], -50)
        self.assertEqual(b["paired_outcomes"], [
            {"before": "failure", "after": "success", "count": 1},
            {"before": "success", "after": "failure", "count": 1}])
        self.assertEqual(b["stratum_results"][0]["paired_outcomes"], b["paired_outcomes"])
        self.assertTrue(any("success -> failure" in flag for flag in b["flags"]))
        self.assertEqual(a["successful_pairs"]["excluded_pairs"], 1)
        demand = a["successful_pairs"]["differences"]["runner_seconds"]
        self.assertEqual((demand["before_mean"], demand["after_mean"], demand["mean"]), (100, 80, -20))
        self.assertTrue(demand["supported"])
        self.assertEqual(b["successful_pairs"]["included_pairs"], 0)
        for metric in b["successful_pairs"]["differences"].values():
            self.assertIsNone(metric["mean"])
            self.assertFalse(metric["supported"])

    def test_early_termination_remains_consumed_demand_only(self):
        before = replay([("success", 120)])
        for conclusion in ("failure", "cancelled", "timed_out", "skipped", None):
            with self.subTest(conclusion=conclusion):
                after = replay([(conclusion, 10)], 100)
                result = ci.compare(before, after, paired=True)
                label = conclusion or "unknown"
                self.assertTrue(any(f"success -> {label}" in flag for flag in result["flags"]))
                self.assertEqual(result["successful_pairs"]["excluded_pairs"], 1)
                seconds = 0 if conclusion == "skipped" else 10
                self.assertEqual(result["paired_differences"]["runner_seconds"]["mean"], seconds - 120)
                self.assertTrue(result["paired_differences"]["runner_seconds"]["supported"])

    def test_final_success_requires_observed_execution_for_successful_subset(self):
        before = replay([("success", 60)])
        for count in (None, 0):
            after = replay([("success", 0)], 100)
            after["run_rows"][0]["executed_jobs"] = count
            result = ci.compare(before, after, paired=True)
            self.assertEqual(result["successful_pairs"]["included_pairs"], 0)
            self.assertTrue(any("observed execution" in flag for flag in result["flags"]))

    def test_unknown_outcomes_roundtrip_and_unpaired_comparison_stays_unpaired(self):
        before = replay([("success", 60), ("success", 60)])
        after = replay([("success", 30), ("success", 60)], 100)
        after["run_rows"][0]["outcome"] = None
        result = json.loads(json.dumps(ci.compare(before, after, paired=True), sort_keys=True))
        self.assertEqual(result["stratum_results"][0]["after_outcomes"], {"success": 1, "unknown": 1})
        self.assertEqual(result["successful_pairs"]["included_pairs"], 1)
        observational = ci.compare(before, after)
        self.assertIsNone(observational["paired_outcomes"])
        self.assertIsNone(observational["successful_pairs"])

    def test_empty_cohorts_cannot_claim_zero_change(self):
        capture = manifest()
        capture["counts"].update(runs=0, attempts=0, physical_jobs=0)
        empty = ci.summarize(capture, {"runs": [], "jobs": [], "attempts": []})
        result = ci.compare(empty, empty)
        self.assertFalse(result["baseline_weighted_means"]["runner_seconds"]["supported"])

    def test_paired_currency_mismatch_never_subtracts_money(self):
        evidence = {"schema": "ci-health.evidence/v1", "runs": {"1": {
            "pair_key": "case-1", "tested_sha": "a"*40, "test_manifest_sha256": "b"*64}}}
        card = rates()
        card["currency"] = "EUR"
        result = ci.compare(report(rate=rates(), evidence=evidence), report(rate=card, evidence=evidence), paired=True)
        money = result["paired_differences"]["estimated_cost"]
        self.assertIsNone(money["mean"])
        self.assertEqual(money["missing_pairs"], 1)
        self.assertFalse(money["supported"])
        self.assertEqual(result["successful_pairs"]["differences"]["estimated_cost"], money)

    def test_paired_metric_missingness_is_explicit(self):
        evidence = {"schema": "ci-health.evidence/v1", "runs": {"1": {
            "pair_key": "case-1", "tested_sha": "a"*40, "test_manifest_sha256": "b"*64}}}
        before, after = report(evidence=evidence), report(evidence=evidence)
        after["run_rows"][0]["runner_seconds"] = None
        result = ci.compare(before, after, paired=True)
        self.assertEqual(result["paired_differences"]["runner_seconds"]["missing_pairs"], 1)
        self.assertFalse(result["paired_differences"]["runner_seconds"]["supported"])
        demand = result["successful_pairs"]["differences"]["runner_seconds"]
        self.assertEqual(demand["missing_pairs"], 1)
        self.assertFalse(demand["supported"])
        self.assertIsNone(demand["after_mean"])

    def test_duplicate_run_cannot_inflate_reported_improvement(self):
        before, after = report(60), report(30)
        before["run_rows"].append({**before["run_rows"][0], "runner_seconds": 6000})
        with self.assertRaisesRegex(ci.MeasurementError, "count"):
            ci.compare(before, after)
        # Adjusting the counters still must not count one physical run twice.
        before["counts"].update(runs=2, attempts=2, physical_jobs=2, jobs_by_outcome={"success": 2})
        with self.assertRaisesRegex(ci.MeasurementError, "duplicate.*identity"):
            ci.compare(before, after)

    def test_complete_requires_boolean_true_and_no_issues(self):
        for value in (False, "false", "true", 1, [], None):
            with self.subTest(value=value):
                after = report()
                after["complete"] = value
                with self.assertRaisesRegex(ci.MeasurementError, "complete"):
                    ci.compare(report(), after)
        after = report()
        after["issues"] = [{"code": "missing_page"}]
        with self.assertRaisesRegex(ci.MeasurementError, "issues"):
            ci.compare(report(), after)

    def test_invalid_metrics_cannot_produce_supported_comparison(self):
        for field in ci.METRICS:
            for value in (-1, True, "30", float("nan"), float("inf"), -float("inf"), 10**400):
                with self.subTest(field=field, value=value):
                    after = report(rate=rates())
                    after["run_rows"][0][field] = value
                    with self.assertRaisesRegex(ci.MeasurementError, field):
                        ci.compare(report(rate=rates()), after)
        for value in (.5, 2):
            after = report()
            after["run_rows"][0]["executed_jobs"] = value
            with self.assertRaisesRegex(ci.MeasurementError, "executed_jobs"):
                ci.compare(report(), after)

    def test_invalid_counts_and_identities_are_rejected(self):
        for field, value in (("runs", 2), ("runs", True), ("attempts", 0),
                             ("physical_jobs", 2), ("raw_responses", -1)):
            with self.subTest(field=field, value=value):
                after = report()
                after["counts"][field] = value
                with self.assertRaises(ci.MeasurementError):
                    ci.compare(report(), after)
        for value in (0, -1, True, "1", []):
            with self.subTest(run_id=value):
                after = report()
                after["run_rows"][0]["run_id"] = value
                with self.assertRaisesRegex(ci.MeasurementError, "identity"):
                    ci.compare(report(), after)
        after = report()
        after["run_rows"][0]["physical_jobs"] = 2
        with self.assertRaisesRegex(ci.MeasurementError, "physical job count"):
            ci.compare(report(), after)

    def test_unknown_metrics_remain_unknown_after_json_roundtrip(self):
        before, after = report(60), report(30)
        for field in ci.METRICS:
            after["run_rows"][0][field] = None
        result = ci.compare(json.loads(json.dumps(before)), json.loads(json.dumps(after)))
        for field in ci.METRICS:
            self.assertFalse(result["baseline_weighted_means"][field]["supported"])
            self.assertIsNone(result["baseline_weighted_means"][field]["after"])

    def test_missing_or_malformed_structures_are_handled_errors(self):
        invalid = [[], None, "summary"]
        for field, value in (("run_rows", {}), ("run_rows", [None]), ("counts", []),
                             ("cost", []), ("window", []), ("repository", None), ("host", [])):
            item = report()
            item[field] = value
            invalid.append(item)
        for field in ("run_rows", "counts", "cost", "repository", "host"):
            item = report()
            del item[field]
            invalid.append(item)
        for item in invalid:
            with self.subTest(item=item):
                with self.assertRaises(ci.MeasurementError):
                    ci.compare(item, report())
        for field, value in (("outcome", []), ("runner_labels", [None]), ("pair_key", {}),
                             ("tested_sha", "short"), ("test_manifest_sha256", [])):
            item = report()
            item["run_rows"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ci.MeasurementError):
                ci.compare(report(), item)
        item = report()
        del item["run_rows"][0]["runner_seconds"]
        with self.assertRaisesRegex(ci.MeasurementError, "missing runner_seconds"):
            ci.compare(report(), item)

    def test_cost_currency_must_match_its_rate_card(self):
        after = report(rate=rates())
        after["cost"]["currency"] = "EUR"
        with self.assertRaisesRegex(ci.MeasurementError, "currency"):
            ci.compare(report(rate=rates()), after)

    def test_cli_rejects_malformed_summary_without_output_or_traceback(self):
        invalid = [[], {**report(), "complete": "false"}]
        duplicate = report()
        duplicate["run_rows"].append(dict(duplicate["run_rows"][0]))
        invalid.append(duplicate)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            before, after = root / "before.json", root / "after.json"
            before.write_text(json.dumps(report()))
            for item in invalid:
                after.write_text(json.dumps(item))
                with self.subTest(item=item), patch.object(ci.sys, "stderr", new_callable=io.StringIO) as errors, patch.object(ci.sys, "stdout", new_callable=io.StringIO) as output:
                    status = ci.main(["compare", str(before), str(after), "--out", str(root / "result.json")])
                self.assertEqual(status, 2)
                self.assertTrue(errors.getvalue().startswith("ci-health: "))
                self.assertNotIn("Traceback", errors.getvalue())
                self.assertEqual(output.getvalue(), "")
                self.assertFalse((root / "result.json").exists())


class SafetyTests(unittest.TestCase):
    def test_future_window_rejected_before_network_or_write(self):
        with patch.object(ci, "GitHub") as network, patch.object(ci.sys, "stderr", new_callable=io.StringIO):
            status = ci.main(["collect", "--repo", "owner/repo", "--start", "2098-01-01T00:00:00Z", "--end", "2099-01-01T00:00:00Z", "--out", "/tmp/ci-health-never-created"])
        self.assertEqual(status, 2)
        network.assert_not_called()

    def test_explicit_utc_boundaries(self):
        for invalid in ("2026-01-01", "2026-01-01T00:00:00-08:00", "2026-01-01T00:00:00.1Z"):
            with self.assertRaises(ci.MeasurementError):
                ci.timestamp(invalid, boundary=True)

    def test_output_in_git_is_rejected(self):
        response = subprocess.CompletedProcess([], 0, "true\nfalse\nfalse\n", "")
        with tempfile.TemporaryDirectory() as temporary:
            with patch.object(ci.subprocess, "run", return_value=response):
                with self.assertRaisesRegex(ci.MeasurementError, "outside every Git"):
                    ci.external_destination(Path(temporary) / "output")

    def test_outputs_cannot_be_nested_in_existing_capture(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "capture.json").write_text("{}")
            (root / "checksums.sha256").write_text("")
            with self.assertRaisesRegex(ci.MeasurementError, "nested inside"):
                ci.external_destination(root / "new-collection" / "capture")

    def test_gh_command_is_get_and_transient_retries_bounded(self):
        failure = subprocess.CompletedProcess([], 1, "", "gh: unavailable (HTTP 503)")
        with patch.object(ci.shutil, "which", return_value="/reviewed/gh"), patch.object(ci.subprocess, "run", return_value=failure) as invoke, patch.object(ci.time, "sleep") as sleep:
            with self.assertRaises(ci.MeasurementError):
                ci.GitHub().get("repos/owner/repo/actions/runs", {})
            self.assertEqual(invoke.call_count, 4)
            self.assertEqual([call.args[0] for call in sleep.call_args_list], [1, 2, 4])
            command = invoke.call_args.args[0]
            self.assertEqual(command[command.index("--method")+1], "GET")
            self.assertIn("--include", command)


class RateLimitTests(unittest.TestCase):
    def setUp(self):
        with patch.object(ci.shutil, "which", return_value="gh"):
            self.api = ci.GitHub()
        self.invoke = self.enterContext(patch.object(ci.subprocess, "run"))
        self.sleep = self.enterContext(patch.object(ci.time, "sleep"))
        self.enterContext(patch.object(ci.time, "time", return_value=1000.5))
        self.enterContext(patch.object(ci.time, "monotonic", return_value=100))

    @staticmethod
    def response(status, headers="", body="{}", error=""):
        output = f"HTTP/2.0 {status} Status\nSet-Cookie: private-example\r\n{headers}\r\n{body}"
        return subprocess.CompletedProcess([], int(status >= 400), output, error)

    def test_waits_for_both_server_deadlines_and_discards_response_headers(self):
        self.invoke.side_effect = [
            self.response(403, "retry-After: 7\r\nX-RateLimit-Remaining: 0\r\nx-ratelimit-reset: 1015\r\n"),
            self.response(429, "Retry-After: 20\nX-RateLimit-Remaining: 33\nX-RateLimit-Reset: 9999\n"),
            self.response(200, body='{"ok": true}'),
        ]
        self.assertEqual(self.api.get("runs", {}), {"ok": True})
        self.assertEqual([call.args[0] for call in self.sleep.call_args_list], [16, 20])

    def test_force_color_cannot_obscure_headers_or_json(self):
        self.invoke.return_value = self.response(200)
        with patch.dict(ci.os.environ, {"CLICOLOR_FORCE": "1", "GH_FORCE_TTY": "80"}):
            self.api.get("runs", {})
            self.assertEqual(self.invoke.call_args.kwargs["env"]["NO_COLOR"], "1")
            self.assertEqual(self.invoke.call_args.kwargs["env"]["GH_FORCE_TTY"], "80")

    def test_last_successful_request_delays_next_read_only(self):
        self.invoke.side_effect = [self.response(200, "x-ratelimit-remaining: 0\nx-ratelimit-reset: 1199\n"),
                                   self.response(200)]
        self.api.get("runs", {})
        self.sleep.assert_not_called()
        self.api.get("jobs", {})
        self.sleep.assert_called_once_with(200)

    def test_http_date_and_timeout_backoff(self):
        self.invoke.side_effect = [self.response(503, "Retry-After: Thu, 01 Jan 1970 00:17:00 GMT\n"),
                                   subprocess.TimeoutExpired("gh", 90), self.response(200)]
        self.api.get("runs", {})
        self.assertEqual([call.args[0] for call in self.sleep.call_args_list], [20, 2])

    def test_secondary_limit_fallback_is_exponential_and_budget_is_shared(self):
        secondary = self.response(403, error="gh: secondary rate limit (HTTP 403)")
        self.invoke.side_effect = [secondary, self.response(429), self.response(200),
                                   self.response(429, "Retry-After: 121\n")]
        self.api.get("runs", {})
        with self.assertRaisesRegex(ci.MeasurementError, "wait budget"):
            self.api.get("jobs", {})
        self.assertEqual([call.args[0] for call in self.sleep.call_args_list], [60, 120])
        self.assertEqual(self.invoke.call_count, 4)

    def test_permission_failure_and_oversized_delay_stop_without_private_payload(self):
        self.invoke.side_effect = [
            self.response(403, body="private-body", error="private-error"),
            self.response(429, "Retry-After: 3600\n"),
            self.response(429, "Retry-After: private-bad-date\n"),
            self.response(200, "x-ratelimit-remaining: 0\nRetry-After: " + "9" * 320 + "\n"),
        ]
        for message in ("HTTP 403", "wait budget", "Invalid GitHub", "Invalid GitHub"):
            with self.assertRaisesRegex(ci.MeasurementError, message) as raised:
                self.api.get("runs", {})
            self.assertNotIn("private", str(raised.exception))
        self.sleep.assert_not_called()


if __name__ == "__main__":
    unittest.main()
