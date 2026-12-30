"""Offline acceptance and refusal paths for the local release handoff."""

import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "scripts"), *sys.path]):
    import prepare_release as prep

HEAD = "a" * 40
MERGE = "b" * 40
DIGEST = hashlib.sha256(b"sample").hexdigest()


class PreparationTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Path(directory) / "checkout"
        self.root.mkdir()
        self.dist = self.root / "dist"
        self.request = dict(merged=True, base=dict(ref="master"), head=dict(sha=HEAD), merge_commit_sha=MERGE)
        self.edit = lambda run: None
        self.enterContext(patch.object(prep.release, "ROOT", self.root))
        self.git = self.enterContext(patch.object(prep.release, "git_info", return_value=(MERGE, False)))
        self.enterContext(patch.object(prep.release, "build", self.build))
        self.enterContext(patch.object(prep.checks, "get", self.get))
        self.enterContext(patch.object(prep.checks, "wait_for_checks", self.wait))
        self.latest = self.enterContext(patch.object(prep.checks, "checks", return_value={"job": {"id": 1}}))

    def build(self, root, *, require_clean, dist):
        self.assertEqual(root, self.root)
        self.assertTrue(require_clean)
        dist.mkdir()
        self.archive = dist / "sample.zip"
        self.archive.write_bytes(b"sample")
        self.archive.with_suffix(".sha256").write_text(f"{DIGEST}  sample.zip\n")
        (dist / "build-info.json").write_text(json.dumps(dict(
            source_commit=MERGE, source_dirty=False, sha256=DIGEST, archive="sample.zip")))
        return self.archive

    def wait(self, sha, ref):
        self.assertFalse(self.dist.exists())
        self.assertTrue(self.archive.exists())
        self.assertEqual(ref, {HEAD: "refs/pull/1/head", MERGE: "refs/heads/master"}[sha])
        self.sha, self.ref = sha, ref
        return [dict(category="/language:" + name, id=i, rules_count=2)
                for i, name in enumerate(("actions", "python"), 1)], {"job": 1}

    def get(self, path, *, sarif=False):
        if not sarif:
            self.assertEqual(path, "pulls/1")
            return self.request
        language = {"code-scanning/analyses/1": "actions", "code-scanning/analyses/2": "python"}[path]
        run = dict(versionControlProvenance=[dict(revisionId=self.sha, branch=self.ref,
                   repositoryUri="https://github.com/altmn/ci-health")],
                   automationDetails=dict(id=f"/language:{language}/"), results=[],
                   properties=dict(codeqlConfigSummary=dict(queries=[dict(type="builtinSuite", uses="security-extended")])),
                   tool=dict(driver=dict(name="CodeQL"), extensions=[dict(rules=[dict(id="a"), dict(id="b")])]))
        if self.sha == MERGE and language == "python":
            self.edit(run)
        return dict(runs=[run])

    def test_verified_output_after_both_scans(self):
        self.assertEqual(prep.prepare(1, HEAD, MERGE, DIGEST), self.dist / "sample.zip")
        self.assertEqual((self.dist / "sample.zip").read_bytes(), b"sample")
        self.assertEqual(self.sha, MERGE)
        with self.assertRaises(ValueError):
            prep.prepare(1, HEAD, MERGE, DIGEST)

    def test_unreviewed_or_dirty(self):
        for args in [(1, MERGE, MERGE, DIGEST), (1, HEAD, HEAD, DIGEST), (1, HEAD, MERGE, "c" * 64)]:
            with self.assertRaises(ValueError):
                prep.prepare(*args)
        self.git.return_value = (MERGE, True)
        with self.assertRaises(ValueError):
            prep.prepare(1, HEAD, MERGE, DIGEST)
        self.assertFalse(self.dist.exists())

    def test_changed_evidence_or_files_never_promoted(self):
        for edit in (
            lambda r: r["versionControlProvenance"][0].update(branch="other"),
            lambda r: r.update(results=[{}]),
            lambda r: r["properties"].update(codeqlConfigSummary={}),
            lambda r: r["tool"]["extensions"][0]["rules"].pop(),
            lambda r: r["tool"]["extensions"][0]["rules"][0].update(id="b"),
            lambda r: r["tool"]["extensions"][0]["rules"][0].update(id="replacement"),
            lambda r: self.archive.write_bytes(b"changed"),
            lambda r: (self.archive.parent / "extra").touch(),
            lambda r: self.archive.with_suffix(".sha256").write_bytes(b"changed"),
            lambda r: setattr(self.git, "return_value", (MERGE, True)),
        ):
            self.edit = edit
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                prep.prepare(1, HEAD, MERGE, DIGEST)
            self.assertFalse(self.dist.exists())
            self.assertFalse(self.archive.exists())

    def test_pr_rerun_during_master_scan_stops_promotion(self):
        self.latest.side_effect = lambda sha: {"job": {"id": 2 if sha == HEAD else 1}}
        with self.assertRaisesRegex(ValueError, "Jobs changed"):
            prep.prepare(1, HEAD, MERGE, DIGEST)
        self.assertFalse(self.dist.exists())

    def test_failed_hosted_check_removes_staging(self):
        with patch.object(prep.checks, "wait_for_checks", side_effect=RuntimeError), self.assertRaises(RuntimeError):
            prep.prepare(1, HEAD, MERGE, DIGEST)
        self.assertFalse(self.dist.exists())
        self.assertFalse(self.archive.exists())
