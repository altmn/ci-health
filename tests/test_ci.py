"""Guard the small set of workflow lines that determine which evidence survives."""
from pathlib import Path
import unittest


WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/ci.yml"


class WorkflowTests(unittest.TestCase):
    def test_only_updates_to_the_same_pr_supersede_validation(self):
        block = WORKFLOW.read_text().split("\nconcurrency:\n")[1].split("\njobs:")[0]
        self.assertEqual(block.strip().splitlines(), [
            "group: ci-${{ github.event_name }}-${{ github.event.pull_request.number || github.sha }}",
            "  cancel-in-progress: ${{ github.event_name == 'pull_request' }}",
        ])

    def test_both_interpreters_gate_the_single_validating_build(self):
        workflow = WORKFLOW.read_text()
        self.assertNotRegex(workflow, r"(?m)^ +(if|continue-on-error) *:")
        steps = workflow.split("\n      - name: ")[1:]
        commands = [line.strip() for step in steps for line in step.splitlines()
                    if line.strip().startswith(("python-version:", "run:"))]
        self.assertEqual(commands, [
            "python-version: '3.11'", "run: python scripts/run_tests.py",
            "python-version: '3.x'", "run: python scripts/run_tests.py",
            "run: python scripts/release.py build",
        ])
