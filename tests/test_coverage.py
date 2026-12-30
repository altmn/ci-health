"""Exercise the offline inspection record checker against the shipped inventory."""
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills/ci-health"
SCRIPT = SKILL / "scripts/check_coverage.py"
checker = runpy.run_path(str(SCRIPT))
inventory = checker["inventory"]
RECORD = """O1,O3-O18 | clear | workflow and trigger inventory
O2 | finding | required result drops failed jobs
E01-E48 | clear | command inventory
X1-X7 | excluded | example scope restriction
"""


class CoverageTests(unittest.TestCase):
    def invoke(self, text, *args):
        return subprocess.run([sys.executable, SCRIPT, *args], input=text, capture_output=True, text=True)

    def test_list_and_complete_record_with_finding(self):
        listed = self.invoke("", "--list")
        self.assertEqual(listed.returncode, 0, listed.stderr)
        self.assertEqual(len(listed.stdout.splitlines()), 73)
        self.assertIn("O1 Duplicate events", listed.stdout)
        self.assertIn("E48 Benchmark false alarms", listed.stdout)
        self.assertRegex(listed.stdout, r"\nX7 \S")
        result = self.invoke(RECORD)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("73", result.stdout)

    def test_open_and_missing_are_independently_visible(self):
        for text in ("", RECORD.replace("O1,", "").replace("finding", "open")):
            result = self.invoke(text)
            self.assertEqual(result.returncode, 1)
            self.assertIn("missing: O1", result.stderr)
            if text:
                self.assertIn("open: O2", result.stderr)
            self.assertNotIn("drops failed jobs", result.stderr)

    def test_invalid_rows_and_overlaps_are_not_accepted(self):
        keys = list(inventory())
        for group in ("O2-O3", "O2,O2", "O2,", "O3-O2", "E1", "E01-X1", "O2-", "O2-O" + "9" * 5000):
            with self.subTest(group=group[:16]):
                with self.assertRaisesRegex(ValueError, "line 2") as caught:
                    checker["check"](RECORD.replace("O2 |", group + " |").splitlines(), keys)
                self.assertNotIn("drops failed jobs", str(caught.exception))
        for row in ("X1|clear|  ", "X1|pass|private", "X1|excluded", "X1|open|private|extra"):
            with self.subTest(row=row):
                with self.assertRaisesRegex(ValueError, "line 1") as caught:
                    checker["check"]([row], keys)
                self.assertNotIn("private", str(caught.exception))
        self.assertEqual(self.invoke(RECORD + "O1 | clear | repeated").returncode, 2)

    def test_changed_catalog_cannot_silently_reduce_or_extend_scope(self):
        with tempfile.TemporaryDirectory() as folder:
            refs = Path(folder) / "references"
            shutil.copytree(SKILL / "references", refs)
            for name, marker in (("orchestration", "## O1."), ("execution", "| **E01 "), ("categories", "| X1 |")):
                path = refs / (name + ".md")
                original = path.read_text()
                row = next(line for line in original.splitlines() if line.startswith(marker))
                for edited in (original.replace(row, ""), original + "\n" + row,
                               original + "\n" + row.replace("1", "99", 1)):
                    path.write_text(edited)
                    with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                        inventory(refs)
                path.write_text(original)
