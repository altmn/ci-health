"""Offline end-to-end checks for the post-publication verifier."""
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("release", ROOT / "scripts/release.py")
release = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release)


class VerifyReleaseTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.record = Path(temp.name) / "build-info.json"
        self.assets = Path(temp.name) / "downloads"
        self.assets.mkdir()
        checkout = Path(temp.name) / "source"
        self.verifier = checkout / "scripts/verify_release.py"
        self.verifier.parent.mkdir(parents=True)
        for script in ("verify_release.py", "release.py"):
            shutil.copyfile(ROOT / "scripts" / script, self.verifier.parent / script)
        manifest = {"name": "ci-health", "version": "1.2.3"}
        for name in release.RUNTIME:
            path = checkout / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(manifest) if name == "plugin.json" else name, encoding="utf-8")
        version = manifest["version"]
        self.archive = self.assets / f"ci-health-{version}.zip"
        self.checksum = self.archive.with_suffix(".sha256")
        self.files = release.runtime_bytes(checkout, manifest)
        self.info = {"schema_version": 1, "version": version, "source_commit": "a" * 40,
                     "source_dirty": False, "archive": self.archive.name,
                     "runtime_files": {path: hashlib.sha256(data).hexdigest() for path, data in self.files.items()}}
        self.package(self.files)

    def package(self, files):
        release.write_zip(self.archive, files)
        self.info["sha256"] = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        self.checksum.write_text(f"{self.info['sha256']}  {self.archive.name}\n", encoding="utf-8")

    def check_cli(self, error=None, **changes):
        self.record.write_text(json.dumps(self.info), encoding="utf-8")
        args = {"--reviewed-commit": "a" * 40, "--tag-commit": "a" * 40,
                "--published-tag": f"v{self.info['version']}", "--assets": self.assets,
                "--build-info": self.record, **changes}
        command = [sys.executable, str(self.verifier)]
        for key, value in args.items():
            command.extend([key, str(value)])
        result = subprocess.run(command, capture_output=True, text=True, timeout=20)
        if error is None:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(self.info["sha256"], result.stdout)
        else:
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn(error, result.stderr)
            self.assertEqual(result.stdout, "")

    def test_published_identity_must_match_reviewed_clean_build(self):
        self.check_cli()
        self.check_cli("commits must match", **{"--tag-commit": "b" * 40})
        self.check_cli("commits must match", **{"--reviewed-commit": "b" * 40})
        self.check_cli("published tag", **{"--published-tag": "v" + self.info["version"] + "0"})
        self.info["source_dirty"] = True
        self.check_cli("clean build")
        del self.info["source_dirty"]
        self.check_cli("clean build")

    def test_downloaded_assets_and_detached_checksum(self):
        self.checksum.write_text(f"{self.info['sha256']}  other.zip\n", encoding="utf-8")
        self.check_cli("checksum")
        self.archive.write_bytes(b"stale archive")
        self.checksum.write_text(f"{hashlib.sha256(self.archive.read_bytes()).hexdigest()}  {self.archive.name}\n")
        self.check_cli("differs from the reviewed build")
        self.checksum.unlink()
        self.check_cli("missing regular file")

    def test_build_outputs_cannot_stand_in_for_downloads(self):
        dist = self.verifier.parents[1] / "dist"
        shutil.copytree(self.assets, dist)
        self.check_cli("separately downloaded", **{"--assets": dist})
        self.check_cli()
        (self.record.parent / self.archive.name).hardlink_to(self.archive)
        self.check_cli("separately downloaded")

    def test_outer_hash_alone_cannot_cover_missing_or_changed_members(self):
        self.package({path: data for path, data in self.files.items() if path != "README.md"})
        self.check_cli("runtime allowlist")
        self.package({**self.files, "README.md": b"changed"})
        self.check_cli("content mismatch")
        self.info["runtime_files"]["README.md"] = hashlib.sha256(b"changed").hexdigest()
        self.check_cli("file inventory")
