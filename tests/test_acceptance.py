"""Synthetic offline trials of the packaged scenario checker."""

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1] / "skills/ci-health"
SCRIPT = ROOT / "scripts/acceptance.py"
SPEC = importlib.util.spec_from_file_location("acceptance", SCRIPT)
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)


def example():
    doc = (ROOT / "references/acceptance.md").read_text(encoding="utf-8")
    return json.loads(doc.split("```json")[1].split("```")[0])


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.data = example()
        self.plan = self.data["scenarios"]["cold"]
        self.attempts = self.data["observations"]["cold"]
        self.obs = self.attempts[0]

    def row(self, name="cold"):
        return checker.evaluate(self.data)["rows"][name]

    def test_example_matches_both_contracts(self):
        self.assertTrue(checker.evaluate(self.data)["accepted"])
        result = self.row()["attempts"][0]
        self.assertEqual(result["margin_seconds"], 25)
        self.assertIsNone(result["runner_seconds"])

    def test_absent_observation_and_partial_receipts_are_unknown(self):
        for key in ("candidate", "policy", "event", "endpoint", "consumer", "artifact",
                    "proof", "route", "cache", "inventory", "published", "elapsed_seconds",
                    "evidence", "outcome"):
            with self.subTest(key=key):
                value = self.obs.pop(key)
                self.assertEqual(self.row()["status"], "unknown")
                self.obs[key] = value
        del self.data["observations"]["cold"]
        self.assertEqual(self.row(), {"status": "unknown", "attempts": []})
        self.assertFalse(checker.evaluate(self.data)["accepted"])

    def test_substitute_endpoints_conditions_and_inventory_cannot_pass(self):
        for key, bad in (("candidate", "tree-B"), ("event", "pr"), ("policy", "v2"),
                         ("endpoint", "staging"), ("consumer", "builder"), ("published", False),
                         ("artifact", "digest-B"), ("route", "reuse"), ("proof", "valid-full"),
                         ("cache", {"store": "hit", "engine": "miss"}), ("inventory", []),
                         ("inventory", ["cart@webkit", "cart@webkit"]),
                         ("inventory", ["cart@webkit", "login@chrome"])):
            with self.subTest(key=key, bad=bad):
                value, self.obs[key] = self.obs[key], bad
                self.assertEqual(self.row()["status"], "failed")
                self.obs[key] = value

    def test_inclusive_limit_and_strict_budget(self):
        self.obs["elapsed_seconds"] = 420
        self.assertEqual(self.row()["attempts"][0]["margin_seconds"], -120)
        self.obs["elapsed_seconds"] = 300
        self.assertEqual(self.row()["status"], "over_target")
        self.plan["max_seconds"] = self.plan.pop("under_seconds")
        self.assertEqual(self.row()["status"], "accepted")

    def test_execution_without_a_performance_goal(self):
        for record in (self.plan, self.obs):
            record.update(route="execute", proof="none", endpoint="required-verdict")
            del record["artifact"]
        del self.plan["under_seconds"]
        del self.obs["published"], self.obs["elapsed_seconds"]
        self.assertEqual(self.row()["status"], "accepted")
        self.assertIsNone(self.row()["attempts"][0]["margin_seconds"])
        self.obs["first_outcome"] = "failure"
        with self.assertRaises(ValueError):
            self.row()

    def test_retry_preserves_every_outcome_and_demand(self):
        self.attempts.append(dict(self.obs, attempt=2))
        for outcome in ("failure", "cancelled", "timed_out"):
            self.obs.update(outcome=outcome, published=False, runner_seconds=25)
            row = self.row()
            self.assertEqual(row["status"], "failed")
            first, last = row["attempts"]
            self.assertEqual(first["runner_seconds"], 25)
            self.assertIsNone(first["margin_seconds"])
            self.assertEqual(last["status"], "accepted")
        self.attempts.pop(0)
        with self.assertRaises(ValueError):
            self.row()

    def test_wrong_rejection_or_unexpected_publication(self):
        obs = self.data["observations"]["negative"][0]
        for key, bad in (("reason", "quota"), ("outcome", "failure"), ("outcome", "success"),
                         ("consumer", "simulator"), ("published", True)):
            with self.subTest(key=key):
                self.data["observations"]["negative"][0] = dict(obs, **{key: bad})
                self.assertEqual(self.row("negative")["status"], "failed")

    def test_reuse_evaluates_the_original_anchor(self):
        self.plan.update(route="reuse", proof="valid-full", ttl_seconds=600)
        anchor = dict(candidate="tree-A", policy="v3", authenticated=True,
                      age_seconds=90, inventory=self.obs.pop("inventory"))
        self.obs.update(route="reuse", proof="valid-full", anchor=anchor)
        self.assertEqual(self.row()["status"], "accepted")
        for key, bad in (("candidate", "tree-B"), ("policy", "v2"), ("authenticated", 1),
                         ("age_seconds", 600), ("inventory", ["cart@webkit"])):
            with self.subTest(key=key):
                self.obs["anchor"] = dict(anchor, **{key: bad})
                self.assertEqual(self.row()["status"], "failed")
        self.obs.pop("anchor")
        self.assertEqual(self.row()["status"], "unknown")

    def test_malformed_contracts_and_measurements(self):
        for patch in ({"proof": "valid-full"}, {"inventory": []}, {"under_second": 300},
                      {"max_seconds": 300}, {"under_seconds": -1}, {"route": "missing"}):
            self.data["scenarios"]["cold"] = dict(self.plan, **patch)
            with self.assertRaises(ValueError):
                self.row()
        self.data["scenarios"]["cold"] = self.plan
        for bad in (-1, True, float("nan"), float("inf")):
            self.obs["elapsed_seconds"] = bad
            with self.assertRaises(ValueError):
                self.row()

    def test_cli_is_read_only_and_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger.json"
            valid = json.dumps(self.data)
            self.data["observations"].clear()
            for content, code in ((valid, 0), (json.dumps(self.data), 1),
                                  ('{"observations":{},' + valid[1:], 2)):
                path.write_text(content, encoding="utf-8")
                run = subprocess.run([sys.executable, SCRIPT, path], capture_output=True, text=True)
                self.assertEqual(run.returncode, code, run.stderr)
                self.assertEqual(path.read_text(encoding="utf-8"), content)
                if code != 2:
                    self.assertEqual(json.loads(run.stdout)["accepted"], code == 0)

    def test_frozen_contract_detects_removed_row_and_relaxed_budget(self):
        with tempfile.TemporaryDirectory() as directory:
            plan = Path(directory) / "original.json"
            ledger = Path(directory) / "ledger.json"
            plan.write_text(json.dumps({"schema": self.data["schema"], "scenarios": self.data["scenarios"]}))
            for change, code in (("same", 0), ("budget", 2), ("remove", 2)):
                if change == "budget":
                    self.plan["under_seconds"] = 999
                if change == "remove":
                    self.plan["under_seconds"] = 300
                    del self.data["scenarios"]["negative"], self.data["observations"]["negative"]
                ledger.write_text(json.dumps(self.data))
                result = subprocess.run([sys.executable, SCRIPT, ledger, "--plan", plan], capture_output=True)
                self.assertEqual(result.returncode, code, result.stderr)


if __name__ == "__main__":
    unittest.main()
