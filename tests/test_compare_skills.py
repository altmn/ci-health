"""Exercise both trial modes with synthetic subprocess output and local files only."""

import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch, Mock

ROOT = Path(__file__).resolve().parents[1]
with patch.object(sys, "path", [str(ROOT / "scripts"), *sys.path]):
    import compare_skills as comparison


class ComparisonImportTests(unittest.TestCase):
    def test_direct_and_package_imports_use_the_sibling_evaluator(self):
        scripts = ROOT / "scripts"
        # CodeQL needs a package marker and treats a Python shebang as a standalone script.
        self.assertTrue((scripts / "__init__.py").is_file())
        self.assertFalse((scripts / "compare_skills.py").read_bytes().startswith(b"#!"))
        with patch.object(sys, "path", [str(ROOT), *sys.path]), patch.dict(sys.modules):
            from scripts import compare_skills, evaluate_skill
            self.assertIs(compare_skills.ev, evaluate_skill)
            self.assertEqual(Path(evaluate_skill.__file__).resolve(), scripts / "evaluate_skill.py")
        self.assertEqual(Path(comparison.ev.__file__).resolve(), scripts / "evaluate_skill.py")


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.parent = Path(directory.name).resolve()
        self.out = self.parent / "experiment"
        self.key = "direct-audit"
        self.args = ["run", "--out", str(self.out), "--case", self.key,
                     "--hypothesis", "Synthetic hypothesis"]
        for arm in ("baseline", "candidate", "ablation"):
            path = self.parent / arm
            shutil.copytree(ROOT / "skills", path, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            with (path / "ci-health/SKILL.md").open("a") as file:
                file.write(f"\n{arm}\n")
            self.args.extend([f"--{arm}", str(path)])
        self.launched = []

    def run_offline(self, failed=None):
        run, popen = subprocess.run, subprocess.Popen

        def version(command, **kwargs):
            if command == ["offline-codex", "--version"]:
                return subprocess.CompletedProcess(command, 0, "offline")
            return run(command, **kwargs)

        def start(command, **kwargs):
            if command[0] != "offline-codex":
                return popen(command, **kwargs)
            self.assertTrue((self.out / "plan.json").is_file())
            self.assertNotIn(self.key, " ".join(command))
            self.assertNotIn(str(self.out), " ".join(command))
            skill = ".agents/skills/ci-health/SKILL.md"
            source = (kwargs["cwd"] / skill).read_text()
            arm = source.splitlines()[-1]
            self.launched.append(arm)
            if arm == failed:
                raise OSError("synthetic error")
            if arm == "candidate" and failed == "scope":
                (kwargs["cwd"] / "extra").touch()
            output = Path(command[command.index("--output-last-message") + 1])
            number = ("baseline", "candidate", "ablation").index(arm)
            answer = f"Result {number} in {kwargs['cwd']}"
            if arm != "ablation":
                output.write_text(answer)
            events = [
                {"type": "turn.started"},
                {"type": "item.completed", "item": {"type": "command_execution", "id": "read",
                 "exit_code": 0, "command": f"cat {skill}", "aggregated_output": source}},
                {"type": "item.completed", "item": {"type": "agent_message", "phase": "final_answer", "text": answer}},
                {"type": "turn.completed"},
            ]
            for event in events:
                print(json.dumps(event), file=kwargs["stdout"])
            return Mock(returncode=0)

        with (patch.object(shutil, "which", return_value="offline-codex"),
              patch.object(subprocess, "run", side_effect=version), patch.object(subprocess, "Popen", side_effect=start),
              patch("sys.stdout", new_callable=io.StringIO), patch("sys.stderr", new_callable=io.StringIO)):
            return comparison.main(self.args)

    def review(self):
        audit = comparison.read(self.out / "audit.json")
        for row in audit[self.key].values():
            row.update(checks=["pass"] * len(row["checks"]), evidence="Verified trace and resulting files")
        (self.out / "audit.json").write_text(json.dumps(audit))
        for path in (self.out / "votes").glob("*.json"):
            packet = comparison.read(self.out / "packets" / path.name)
            choice = "first" if "Result 1" in packet["answers"][0] else "second"
            path.write_text(json.dumps({"choice": choice, "evidence": "Concrete observation"}))

    def test_blind_pairs_reverse_order_and_retain_missing_reviews(self):
        self.assertEqual(self.run_offline(), 0)
        study = comparison.read(self.out / "plan.json")
        self.assertEqual(study["schedule"][self.key], self.launched)
        self.assertEqual(len(study["pairs"]), 2)
        self.assertEqual(len(set(comparison.digest(h) for h in study["skills"].values())), 3)
        for pair in study["pairs"]:
            packets = [comparison.read(self.out / "packets" / f"{token}.json") for token in pair["orders"]]
            self.assertEqual(packets[0]["answers"], packets[1]["answers"][::-1])
            self.assertEqual(set(packets[0]), {"answers", "files", "prompt", "review_checks"})
            for answer in packets[0]["answers"]:
                self.assertRegex(answer, r"^Result [012] in <workspace>$")
        with patch.object(comparison.ev, "git_state", wraps=comparison.ev.git_state) as inspect:
            pairs = comparison.score(self.out)["pairs"]
        self.assertCountEqual([call.args[0].parent.name for call in inspect.call_args_list], self.launched)
        for row in pairs:
            self.assertEqual(row["preference"], "unknown")
            self.assertEqual(row["outcome"], "unresolved")
        self.review()
        for row in comparison.score(self.out)["pairs"]:
            self.assertEqual(row["outcome"], "candidate")
        # A preference for the same position in both orders cannot win.
        for token in study["pairs"][0]["orders"]:
            (self.out / "votes" / f"{token}.json").write_text('{"choice":"first","evidence":"Inspect"}')
        self.assertEqual(comparison.score(self.out)["pairs"][0]["outcome"], "tie")
        # Even a previously scored candidate must be verified again on the next call.
        answer = self.out / self.key / "candidate/answer.md"
        original = answer.read_bytes()
        answer.write_text("changed")
        with self.assertRaisesRegex(ValueError, "Answer changed"):
            comparison.score(self.out)
        answer.write_bytes(original)
        (self.out / "packets" / f"{token}.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "packet changed"):
            comparison.score(self.out)

    def test_preference_cannot_override_scope_or_missing_grades(self):
        self.assertEqual(self.run_offline(failed="scope"), 0)
        self.review()
        for row in comparison.score(self.out)["pairs"]:
            self.assertEqual(row["checks"]["candidate"], "fail")
            self.assertEqual(row["preference"], "candidate")
            self.assertEqual(row["outcome"], "unresolved")
        audit = comparison.read(self.out / "audit.json")
        audit[self.key]["candidate"]["checks"].pop()
        (self.out / "audit.json").write_text(json.dumps(audit))
        with self.assertRaisesRegex(ValueError, "every original"):
            comparison.score(self.out)

    def test_failed_arm_stays_in_denominator(self):
        self.assertEqual(self.run_offline(failed="baseline"), 2)
        self.assertEqual(len(self.launched), 3)
        self.review()
        totals = comparison.score(self.out)["counts_by_control"]
        self.assertEqual(totals, {"baseline": {"unresolved": 1}, "ablation": {"candidate": 1}})
        (self.out / "plan.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "Plan changed"):
            comparison.score(self.out)

    def test_summary_cannot_mask_failed_scope_or_changed_workspace(self):
        self.assertEqual(self.run_offline(failed="scope"), 0)
        self.review()
        path = self.out / "results.json"
        original = path.read_bytes()
        receipt = comparison.read(path)
        receipt["results"][self.key]["candidate"]["scope_check"] = "pass"
        path.write_text(json.dumps(receipt))
        with self.assertRaisesRegex(ValueError, "evidence changed"):
            comparison.score(self.out)
        path.write_bytes(original)
        (self.out / self.key / "candidate/workspace/extra").write_text("changed")
        with self.assertRaisesRegex(ValueError, "evidence changed"):
            comparison.score(self.out)

    def test_two_arm_review_rejects_changed_evidence(self):
        del self.args[-2:]
        self.assertEqual(self.run_offline(), 0)
        self.review()
        self.assertEqual(comparison.score(self.out)["counts_by_control"], {"baseline": {"candidate": 1}})
        (self.out / self.key / "baseline/trace.jsonl").write_text("{}")
        with self.assertRaisesRegex(ValueError, "evidence changed"):
            comparison.score(self.out)

    def test_duplicate_case_and_linked_input_fail_before_launch(self):
        self.args.extend(["--case", self.key])
        self.assertEqual(self.run_offline(), 2)
        del self.args[-2:]
        (self.parent / "candidate/ci-health/link").symlink_to("SKILL.md")
        self.assertEqual(self.run_offline(), 2)
        self.assertFalse(self.out.exists())
        self.assertFalse(self.launched)


if __name__ == "__main__":
    unittest.main()
