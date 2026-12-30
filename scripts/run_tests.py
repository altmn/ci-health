#!/usr/bin/env python3
"""Run the full offline suite and reconcile each Python lane against reviewed IDs."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import unittest

TESTS = Path(__file__).resolve().parents[1] / "tests"
INVENTORY = TESTS / "inventory.txt"
CASE_TEST = "test_skill_evals.SkillEvaluationTests.test_preparation_keeps_expectations_outside_agent_workspace"


def test_ids(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from test_ids(test)
        else:
            yield test.id()


def planned_ids(suite, cases):
    methods = list(test_ids(suite))
    if CASE_TEST not in methods or not cases:
        raise ValueError("Missing evaluation preparation test or empty case inventory")
    ids = methods + ["case:" + case["id"] for case in cases]
    duplicates = [name for name, count in Counter(ids).items() if count > 1]
    if duplicates:
        raise ValueError(f"Duplicate planned IDs: {duplicates}")
    return sorted(ids)


class InventoryResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.passed = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.append(test.id())

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if test.id() == CASE_TEST and err is None:
            self.passed.append("case:" + subtest.params["case"])


def check(phase, expected, actual, stream):
    missing = expected - actual
    extra = actual - expected
    if missing:
        print(f"{phase} missing: {', '.join(sorted(missing.elements()))}", file=stream)
    if extra:
        print(f"{phase} unexpected or duplicate: {', '.join(sorted(extra.elements()))}", file=stream)
    return actual == expected


def run(suite, planned, reviewed, stream):
    expected = Counter(reviewed)
    if not check("Inventory", expected, Counter(planned), stream):
        print("Review any intentional changes with scripts/run_tests.py --write-inventory", file=stream)
        return False
    result = unittest.TextTestRunner(stream=stream, verbosity=2, resultclass=InventoryResult).run(suite)
    complete = check("Successful IDs", expected, Counter(result.passed), stream)
    cases = sum(name.startswith("case:") for name in planned)
    if (not complete or not result.wasSuccessful() or result.skipped or result.expectedFailures
            or result.testsRun != len(planned) - cases):
        print("Incomplete or unsuccessful test execution", file=stream)
        return False
    print(f"Verified {result.testsRun} tests and {cases} evaluation fixtures on Python {sys.version.split()[0]}",
          file=stream)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-inventory", action="store_true", help="Regenerate IDs for review without running tests")
    args = parser.parse_args()
    loader = unittest.TestLoader()
    suite = loader.discover(str(TESTS))
    if loader.errors:
        print(*loader.errors, sep="\n", file=sys.stderr)
        return 1
    planned = planned_ids(suite, json.loads((TESTS / "evals/cases.json").read_text())["cases"])
    if args.write_inventory:
        INVENTORY.write_text("\n".join(planned) + "\n")
        return 0
    return 0 if run(suite, planned, INVENTORY.read_text().splitlines(), sys.stderr) else 1


if __name__ == "__main__":
    sys.exit(main())
