"""Exercise inventory checks with real unittest outcomes and synthetic suites."""

import io
from pathlib import Path
import runpy
import unittest


runner = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/run_tests.py"))
CASES = [{"id": "first"}, {"id": "second"}]


def suite_for(case_ids=("first", "second"), skip=False):
    class Preparation(unittest.TestCase):
        def id(self):
            return runner["CASE_TEST"]

        def runTest(self):
            for case in case_ids:
                with self.subTest(case=case):
                    if skip:
                        self.skipTest("fixture skipped")

    return unittest.TestSuite([Preparation()])


class InventoryTests(unittest.TestCase):
    def execute(self, suite, reviewed):
        output = io.StringIO()
        planned = runner["planned_ids"](suite, CASES)
        success = runner["run"](suite, planned, reviewed, output)
        return success, output.getvalue()

    def test_accepts_complete_results_in_any_order(self):
        suite = suite_for(("second", "first"))
        success, output = self.execute(suite, runner["planned_ids"](suite, CASES))
        self.assertTrue(success, output)
        self.assertIn("Verified 1 tests and 2 evaluation fixtures", output)

    def test_empty_and_duplicate_plans_cannot_refresh_inventory(self):
        duplicate = suite_for()
        duplicate.addTests(suite_for())
        for suite, cases in ((unittest.TestSuite(), CASES), (duplicate, CASES),
                             (suite_for(), []), (suite_for(), CASES * 2)):
            with self.subTest(suite=suite, cases=cases), self.assertRaises(ValueError):
                runner["planned_ids"](suite, cases)

    def test_missing_unexpected_duplicate_and_substituted_ids(self):
        reviewed = runner["planned_ids"](suite_for(), CASES)
        for stale in ([], reviewed + ["test_old.Case.test_lost"], reviewed[:-1],
                      reviewed + reviewed[:1], reviewed[1:] + ["case:lost"]):
            with self.subTest(stale=stale):
                success, output = self.execute(suite_for(), stale)
                self.assertFalse(success, output)
                self.assertIn("Inventory", output)

    def test_preparation_must_complete_each_case_once(self):
        reviewed = runner["planned_ids"](suite_for(), CASES)
        for cases in ((), ("first",), ("first", "first"), ("first", "second", "second")):
            with self.subTest(cases=cases):
                success, output = self.execute(suite_for(cases), reviewed)
                self.assertFalse(success, output)
                self.assertIn("Successful IDs", output)
        self.assertFalse(self.execute(suite_for(skip=True), reviewed)[0])

    def test_unittest_green_without_successful_completion_is_rejected(self):
        class Partial(unittest.TestCase):
            @unittest.skip("skipped")
            def test_skipped(self):
                pass

            @unittest.expectedFailure
            def test_expected_failure(self):
                self.fail("expected failure")

            def test_skipped_subtest(self):
                with self.subTest(part=1):
                    self.skipTest("skipped")

            def test_failed_subtest(self):
                with self.subTest(part=1):
                    self.fail("failure")

        for name in unittest.TestLoader().getTestCaseNames(Partial):
            with self.subTest(name=name):
                suite = suite_for()
                suite.addTest(Partial(name))
                success, output = self.execute(suite, runner["planned_ids"](suite, CASES))
                self.assertFalse(success, output)
                self.assertIn("Incomplete or unsuccessful", output)
