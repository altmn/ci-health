"""Offline exercises for timing bounds and injected gate faults."""
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/ci-health/scripts"
ceiling = runpy.run_path(str(SCRIPTS / "ceiling.py"))["ceiling"]
replay = runpy.run_path(str(SCRIPTS / "replay.py"))


class TimingTests(unittest.TestCase):
    def setUp(self):
        self.data = {"endpoint": "ready", "accelerate": ["install"],
                     "nodes": {"install": {"seconds": 60, "needs": []},
                               "unit": {"seconds": 540, "needs": ["install"]},
                               "lint": {"seconds": 580, "needs": []},
                               "ready": {"seconds": 0, "needs": ["unit", "lint"]},
                               "optional": {"needs": []}}}

    def test_other_path_limits_gain(self):
        self.assertEqual(ceiling(self.data | {"claimed_saving_seconds": 60}),
                         {"endpoint": "ready", "baseline_seconds": 600, "floor_seconds": 580,
                          "max_saving_seconds": 20, "off_path": [], "claim_exceeds_bound": True})
        self.data["nodes"]["lint"]["seconds"] = 500
        self.assertFalse(ceiling(self.data | {"claimed_saving_seconds": 60})["claim_exceeds_bound"])
        optional = ceiling(self.data | {"accelerate": ["optional"]})
        self.assertEqual(optional["off_path"], ["optional"])
        self.assertEqual(optional["max_saving_seconds"], 0)

    def test_missing_duration_is_unknown(self):
        self.data["nodes"]["install"]["seconds"] = None
        result = ceiling(self.data | {"claimed_saving_seconds": 100})
        self.assertIsNone(result["claim_exceeds_bound"])
        self.assertIsNone(result["max_saving_seconds"])
        self.assertEqual(result["floor_seconds"], 580)

    def test_fractional_boundary_and_duplicate_keys(self):
        self.data["nodes"]["install"]["seconds"] = 0.1
        self.data["nodes"]["unit"]["seconds"] = 0.4
        self.data["nodes"]["lint"]["seconds"] = 0
        self.assertFalse(ceiling(self.data | {"claimed_saving_seconds": 0.1})["claim_exceeds_bound"])
        self.assertTrue(ceiling(self.data | {"claimed_saving_seconds": 0.10001})["claim_exceeds_bound"])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "graph.json"
            path.write_text('{"endpoint":"missing",' + json.dumps(self.data)[1:])
            result = subprocess.run([sys.executable, SCRIPTS / "ceiling.py", path], capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn(b"duplicate", result.stderr)

    def test_bad_graph_or_duration(self):
        for invalid in ({"needs": ["missing"]}, {"needs": ["ready"]}, {"needs": "unit"},
                        {"seconds": True}, {"seconds": -1}, {"seconds": float("nan")}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                ceiling(self.data | {"nodes": self.data["nodes"] | {"install": {"needs": []} | invalid}})


def observe(case, defect=None):
    """A small in-memory aggregate, unaware of scenario names or expected decisions."""
    current = case["revision"]
    required = set(case["required"])
    reports, decisions = {}, []
    planned = False
    for event in case["events"]:
        if event["kind"] == "replace":
            current, planned, reports = event["revision"], False, {}
        elif event["revision"] == current or defect == "stale":
            if event["kind"] == "plan":
                if defect == "trust-selector":
                    required = set(event["selected"])
                planned = ((event["ok"] or defect == "ignore-status") and required == set(event["selected"])
                           and (bool(required) or defect == "trust-empty"
                                or event.get("reason") == case["authorized_reason"] == "docs"))
            elif defect == "last-wins" or event["attempt"] == 1:
                reports[event["test"]] = event["result"]
        decisions.append(planned and reports.keys() == required and all(v == "pass" for v in reports.values()))
    return decisions


class ReplayTests(unittest.TestCase):
    def run_gate(self, seed, defect=None):
        pack, oracle = replay["suite"](seed)
        observed = {"suite_sha256": pack["suite_sha256"],
                    "decisions": {case["id"]: observe(case, defect) for case in pack["cases"]}}
        return replay["check"](pack, oracle, observed)["results"]

    def test_seeded_replay_and_controls(self):
        traces = set()
        for seed in range(16):
            pack, oracle = replay["suite"](seed)
            self.assertEqual((pack, oracle), replay["suite"](seed))
            traces.add(json.dumps(pack["cases"]))
            self.assertTrue(all(row["status"] == "passed" for row in self.run_gate(seed).values()))
            self.assertEqual(oracle["authorized-empty"], [True])
            self.assertFalse(any(oracle["empty"]))
            self.assertEqual(oracle["reordered"][2:5], [True, False, False])
        self.assertGreater(len(traces), 2)

    def test_faults_expose_false_green(self):
        for defect, case in (("ignore-status", "failed-plan"), ("last-wins", "retry"),
                             ("trust-selector", "dynamic-omission"), ("trust-empty", "unapproved-empty"),
                             ("stale", "wrong-revision"), ("stale", "combined-conflict")):
            with self.subTest(defect=defect, case=case):
                self.assertEqual(self.run_gate(17, defect)[case]["status"], "failed")

    def test_missing_or_invalid_evidence(self):
        pack, oracle = replay["suite"](3)
        data = {"suite_sha256": pack["suite_sha256"], "decisions": {"complete": [True, None]}}
        results = replay["check"](pack, oracle, data)["results"]
        self.assertEqual(results["complete"]["status"], "failed")
        self.assertEqual(results["retry"]["status"], "unknown")
        for bad in ({"suite_sha256": "other"}, {"decisions": {"complete": [1]}},
                    {"decisions": {"extra": []}}, {"decisions": {"empty": [False, False]}}):
            with self.assertRaises(ValueError):
                replay["check"](pack, oracle, data | bad)

    def test_cli_observation_round_trip(self):
        command = [sys.executable, str(SCRIPTS / "replay.py"), "--seed", "3"]
        pack = json.loads(subprocess.check_output(command))
        observations = {"suite_sha256": pack["suite_sha256"],
                        "decisions": {case["id"]: observe(case) for case in pack["cases"]}}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "observed.json"
            for expected in (0, 1, 2):
                path.write_text(json.dumps(observations))
                result = subprocess.run([*command, "--check", path], capture_output=True)
                self.assertEqual(result.returncode, expected, result.stderr)
                if expected == 0:
                    del observations["decisions"]["retry"]
                else:
                    observations["suite_sha256"] = "different"


if __name__ == "__main__":
    unittest.main()
