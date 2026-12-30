"""Exercise the read-only release inventory CLI against synthetic hosts."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("ci-health", "ci-health-preflight", "ci-health-optimize")
HELPER = "ci-health/scripts/ci_health.py"


class InstallationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.staged = self.home / "stage"
        self.primary = self.home / "shared"
        self.links = self.home / "host"
        self.links.mkdir()
        for name in SKILLS:
            shutil.copytree(ROOT / "skills" / name, self.staged / name,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            (self.links / name).symlink_to(self.primary / name, target_is_directory=True)
        shutil.copytree(self.staged, self.primary)
        self.hashes = {"skills/" + p.relative_to(self.primary).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                       for p in self.primary.rglob("*") if p.is_file()}
        self.record = {"primary_root": "shared", "linked_roots": ["host"], "skill_files": self.hashes}
        self.project = self.catalog(ROOT)
        self.outside = self.catalog(self.home)

    def catalog(self, cwd):
        return {"cwd": str(cwd), "errors": [], "skills": [
            {"name": f"ci-health:{name}", "pluginId": "ci-health@ci-health-dev", "enabled": True}
            for name in SKILLS]}

    def run_check(self, exit_code, phase="before"):
        args = [sys.executable, "-B", str(ROOT / "scripts/verify_installations.py"),
                "--home", str(self.home), "--staged", str(self.staged), "--phase", phase]
        for key, data in (("inventory", self.record), ("project-catalog", {"data": [self.project]}),
                          ("outside-catalog", {"result": {"data": [self.outside]}})):
            path = self.home / (key + ".json")
            path.write_text(json.dumps(data))
            args.extend(["--" + key, str(path)])
        result = subprocess.run(args, cwd=self.home, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, exit_code, result.stderr + result.stdout)
        self.assertNotIn(str(self.home), result.stdout)
        return json.loads(result.stdout)

    def test_old_installation_before_and_after_update(self):
        helper = self.primary / HELPER
        helper.write_bytes(b"old helper")
        self.hashes["skills/" + HELPER] = hashlib.sha256(helper.read_bytes()).hexdigest()
        self.assertEqual(set(self.run_check(0).values()), {"pass"})
        self.assertIn("modified", self.run_check(1, "after")["installed_files"])
        shutil.copyfile(self.staged / HELPER, helper)
        self.run_check(0, "after")

    def test_local_edit_and_broken_link_survive_failed_verification(self):
        (self.primary / HELPER).write_bytes(b"local changes")
        link = self.links / SKILLS[-1]
        link.unlink()
        link.symlink_to(self.home / "missing")
        result = self.run_check(1)
        self.assertIn("modified", result["installed_files"])
        self.assertIn("broken", result["linked_root_0"])
        self.assertEqual((self.primary / HELPER).read_bytes(), b"local changes")
        self.assertTrue(link.is_symlink())
        self.assertEqual(result["outside_catalog"], "pass")

    def test_wrong_link_and_incomplete_stage(self):
        link = self.links / SKILLS[0]
        link.unlink()
        link.symlink_to(self.staged / SKILLS[0])
        (self.staged / HELPER).unlink()
        result = self.run_check(1)
        self.assertIn("wrong target", result["linked_root_0"])
        self.assertIn("missing", result["staged_files"])

    def test_relative_reference_is_checked_even_with_matching_hash(self):
        entry = self.primary / SKILLS[0] / "SKILL.md"
        entry.write_text("[Missing](../absent.md)")
        self.hashes["skills/ci-health/SKILL.md"] = hashlib.sha256(entry.read_bytes()).hexdigest()
        self.assertIn("reference", self.run_check(1)["installed_files"])

    def test_disabled_local_and_duplicate_plugin_are_both_counted(self):
        self.project["skills"].append({"name": SKILLS[0], "enabled": False})
        self.outside["skills"].append(self.outside["skills"][1])
        result = self.run_check(1)
        self.assertIn("local", result["project_catalog"])
        self.assertIn("duplicate", result["outside_catalog"])

    def test_missing_plugin_and_disabled_plugin(self):
        self.project["skills"].pop()
        self.outside["skills"][2]["enabled"] = False
        result = self.run_check(1)
        self.assertIn("missing", result["project_catalog"])
        self.assertIn("unavailable", result["outside_catalog"])

    def test_unknown_when_catalog_or_inventory_incomplete(self):
        self.project["errors"] = [{"message": "incomplete"}]
        self.outside = self.catalog(ROOT)
        self.hashes.pop("skills/" + HELPER)
        result = self.run_check(2)
        for key in ("prior_manifest", "installed_files", "project_catalog", "outside_catalog"):
            self.assertEqual(result[key], "unknown")

    def test_untrusted_record_paths(self):
        self.record["linked_roots"] = ["../other", str(self.home)]
        self.hashes["skills/ci-health/../../other"] = "0" * 64
        result = self.run_check(2)
        for key in ("installed_files", "linked_root_0", "linked_root_1"):
            self.assertEqual(result[key], "unknown")

    def test_duplicate_roots_and_partial_catalog_cannot_prove_coverage(self):
        self.record["linked_roots"] = ["host", "shared", "./host"]
        self.project["nextCursor"] = "more"
        result = self.run_check(2)
        self.assertEqual(result["linked_root_0"], "pass")
        for key in ("project_catalog", "linked_root_1", "linked_root_2"):
            self.assertEqual(result[key], "unknown")
