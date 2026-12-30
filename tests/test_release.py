"""Package boundary and privacy regression tests using temporary synthetic trees."""
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest import mock
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("release", ROOT / "scripts/release.py")
release = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release)


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        # Runtime README links to source guides. Copy the union once per isolated tree.
        files = {*release.RUNTIME, ".agents/plugins/marketplace.json"}
        files.update(path.name for path in ROOT.glob("*.md"))
        files.update(path.relative_to(ROOT).as_posix() for path in (ROOT / "docs").rglob("*") if path.is_file())
        for name in sorted(files):
            destination = self.root / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, destination)

    def test_packaged_workflows_and_handoffs_reach_one_category_inventory(self):
        output = release.build(self.root)
        guide = "skills/ci-health/references/categories.md"
        with zipfile.ZipFile(output) as archive:
            for name in release.SKILLS:
                link = "references/categories.md" if name == "ci-health" else "../ci-health/references/categories.md"
                entry = archive.read(f"skills/{name}/SKILL.md").decode()
                self.assertIn(f"]({link})", entry, name)
            for name in ("audit", "inspection", "optimization", "preflight-impact"):
                text = archive.read(f"skills/ci-health/references/{name}.md").decode()
                self.assertIn("](categories.md)", text, name)
            inventory = archive.read(guide).decode()
            for source in ("orchestration.md", "execution.md", "../scripts/check_coverage.py"):
                self.assertIn(f"]({source})", inventory)

    def test_required_guides_must_exist_and_have_content(self):
        release.validate(self.root)
        for name in ("AGENTS.md", "CONTRIBUTING.md", "docs/releasing.md", "docs/skill-evaluations.md",
                     "docs/installation-verification.md"):
            with self.subTest(guide=name):
                path = self.root / name
                original = path.read_bytes()
                path.unlink()
                with self.assertRaisesRegex(release.ReleaseError, "missing regular file"):
                    release.validate(self.root)
                path.write_text(" \n\t")
                with self.assertRaisesRegex(release.ReleaseError, "empty source guide"):
                    release.validate(self.root)
                path.write_bytes(original)

    def test_first_numbered_changelog_entry_matches_manifest(self):
        version = json.loads((self.root / "plugin.json").read_text())["version"]
        path = self.root / "CHANGELOG.md"
        for date in ("", " - 2026-12-29"):
            path.write_text(f"# Changelog\n\n## Unreleased\n\n## {version}{date}\n")
            release.validate(self.root)
        for headings in ("", f"## {version}0 - 2026-12-29\n## {version}\n",
                         f"## {version}0 – 2026-12-29\n## {version}\n",
                         f"```md\n## {version}\n```\n## {version}0\n"):
            path.write_text("# Changelog\n" + headings)
            with self.assertRaisesRegex(release.ReleaseError, "changelog"):
                release.build(self.root)

    def test_source_only_links_resolve_locally_and_ship_with_release_tag(self):
        manifest = release.validate(self.root)
        source = self.root / "docs/releasing.md"
        original = source.read_text()
        for target in ("missing.md", "AGENTS.md#missing-heading"):
            source.write_text(original + f"\n[Policy]({release.SOURCE_URL}{target})\n")
            with self.assertRaisesRegex(release.ReleaseError, "link|anchor"):
                release.validate(self.root)
        source.write_text(original + "\n[External](https://example.org/independent#reference)\n")
        output = release.build(self.root)
        with zipfile.ZipFile(output) as archive:
            for omitted in ("AGENTS.md", "docs/skill-evaluations.md", "docs/installation-verification.md"):
                self.assertNotIn(omitted, archive.namelist())
            packaged = archive.read("docs/releasing.md")
            self.assertEqual(packaged, (self.root / "dist/local-plugin/docs/releasing.md").read_bytes())
            self.assertIn(f"/blob/v{manifest['version']}/AGENTS.md#".encode(), packaged)
            self.assertNotIn(release.SOURCE_URL.encode(), packaged)
            self.assertIn(b"https://example.org/independent#reference", packaged)
        self.assertIn(release.SOURCE_URL, source.read_text())

    def test_private_patterns_in_source_fixtures_and_tests(self):
        folder = self.root / "tests" / "nested"
        folder.mkdir(parents=True)
        for filename, value in (("sample.json", "/" + "home" + "/synthetic/private"),
                                ("test_example.py", "ghp_" + "x" * 36)):
            with self.subTest(filename=filename):
                path = folder / filename
                path.write_text(json.dumps(value))
                with self.assertRaisesRegex(release.ReleaseError, filename) as error:
                    release.validate(self.root)
                self.assertNotIn(value, str(error.exception))
                path.write_text(json.dumps("synthetic"))
        release.validate(self.root)

    def test_archive_is_deterministic_and_excludes_private_files(self):
        (self.root / "evidence").mkdir()
        (self.root / "evidence/private.json").write_text('{"synthetic": true}')
        with mock.patch.object(release, "privacy_check", wraps=release.privacy_check) as scan:
            output = release.build(self.root)
        scanned = [call.args[1] for call in scan.call_args_list]
        self.assertEqual(len(scanned), len(set(scanned)))
        self.assertTrue(set(release.RUNTIME).issubset(scanned))
        first = output.read_bytes()
        release.build(self.root)
        self.assertEqual(first, output.read_bytes())
        with zipfile.ZipFile(output) as archive:
            self.assertEqual(archive.namelist(), sorted(release.RUNTIME))
            self.assertNotIn(".codex-plugin/plugin.json", archive.namelist())
            for name in release.RUNTIME:
                self.assertEqual(archive.read(name), (self.root / "dist/local-plugin" / name).read_bytes())
        stage = self.root / "dist/local-plugin"
        legacy = json.loads((stage / ".codex-plugin/plugin.json").read_text())
        self.assertEqual(legacy["skills"], "./skills/")
        self.assertEqual(legacy["version"], json.loads((self.root / "plugin.json").read_text())["version"])

    def test_symlink_runtime_rejected(self):
        target = self.root / "PRIVACY.md"
        target.unlink()
        target.symlink_to(ROOT / "PRIVACY.md")
        with self.assertRaises(release.ReleaseError):
            release.validate(self.root)

    def test_packaged_skill_links_resolve_in_archive_and_staging(self):
        output = release.build(self.root)
        extracted = self.root / "unpacked"
        with zipfile.ZipFile(output) as archive:
            archive.extractall(extracted)
        for package in (extracted, self.root / "dist/local-plugin"):
            for skill_root in release.SKILL_ROOTS:
                for path in (package / skill_root).rglob("*.md"):
                    with self.subTest(package=package.name, path=path.relative_to(package)):
                        release.local_links(package, path, set(release.RUNTIME))
                for name in ("SKILL.md", "agents/openai.yaml"):
                    with self.subTest(package=package.name, skill=skill_root, name=name):
                        self.assertEqual((package / skill_root / name).read_bytes(),
                                         (self.root / skill_root / name).read_bytes())

    def test_source_reference_missing_from_package_is_rejected(self):
        for skill_root in release.SKILL_ROOTS:
            with self.subTest(skill=skill_root):
                reference = self.root / skill_root / "references/additional.md"
                reference.parent.mkdir(exist_ok=True)
                reference.write_text("# Additional guidance\n")
                entrypoint = self.root / skill_root / "SKILL.md"
                original = entrypoint.read_text()
                entrypoint.write_text(original + "\n[Additional guidance](references/additional.md#details)\n")
                try:
                    with self.assertRaisesRegex(release.ReleaseError, "unpackaged skill link"):
                        release.build(self.root)
                finally:
                    entrypoint.write_text(original)
                    reference.unlink()

    def test_cross_skill_link_cannot_target_an_omitted_entrypoint(self):
        entrypoint = self.root / release.SKILL / "SKILL.md"
        entrypoint.write_text(entrypoint.read_text() + "\n[Preflight](../ci-health-preflight/SKILL.md)\n")
        members = tuple(name for name in release.RUNTIME if name != "skills/ci-health-preflight/SKILL.md")
        with mock.patch.object(release, "RUNTIME", members):
            with self.assertRaisesRegex(release.ReleaseError, "unpackaged skill link"):
                release.build(self.root)

    def test_preflight_cross_skill_link_is_checked_for_package_membership(self):
        entrypoint = self.root / "skills/ci-health-preflight/SKILL.md"
        entrypoint.write_text(entrypoint.read_text() + "\n[Audit metadata](../ci-health/agents/openai.yaml)\n")
        members = tuple(name for name in release.RUNTIME if name != "skills/ci-health/agents/openai.yaml")
        with mock.patch.object(release, "RUNTIME", members):
            with self.assertRaisesRegex(release.ReleaseError, "unpackaged skill link in skills/ci-health-preflight/"):
                release.build(self.root)

    def test_each_skill_name_and_invocation_metadata_is_validated(self):
        for name, skill_root in zip(release.SKILLS, release.SKILL_ROOTS):
            with self.subTest(skill=name):
                entrypoint = self.root / skill_root / "SKILL.md"
                original = entrypoint.read_text()
                entrypoint.write_text(original.replace(f"name: {name}\n", "name: unrelated\n", 1))
                with self.assertRaisesRegex(release.ReleaseError, f"frontmatter: {name}"):
                    release.validate(self.root)
                entrypoint.write_text(original)
                metadata = self.root / skill_root / "agents/openai.yaml"
                original = metadata.read_text()
                metadata.write_text(original.replace(f"${name}", f"${name}-other") + f"# Use ${name}\n")
                with self.assertRaisesRegex(release.ReleaseError, f"invocation metadata: {name}"):
                    release.validate(self.root)
                metadata.write_text(original)

    def test_skill_invocation_policies_are_preserved(self):
        for name in release.SKILLS:
            with self.subTest(skill=name):
                path = self.root / 'skills' / name / 'agents/openai.yaml'
                original = path.read_text()
                expected = 'false' if name == 'ci-health-preflight' else 'true'
                opposite = 'true' if expected == 'false' else 'false'
                bad = f"allow_implicit_invocation: {opposite}  # formerly allow_implicit_invocation: {expected}"
                path.write_text(original.replace(f"allow_implicit_invocation: {expected}", bad))
                try:
                    with self.assertRaisesRegex(release.ReleaseError, f"invocation metadata: {name}"):
                        release.build(self.root)
                    self.assertFalse((self.root / "dist").exists())
                finally:
                    path.write_text(original)

    def test_plugin_listing_subtitle_length_boundary(self):
        manifest_path = self.root / "plugin.json"
        manifest = json.loads(manifest_path.read_text())
        interface = manifest["extensions"]["com.openai"]["interface"]
        interface["shortDescription"] = "x" * 30
        manifest_path.write_text(json.dumps(manifest))
        release.validate(self.root)
        interface["shortDescription"] += "x"
        manifest_path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(release.ReleaseError, "listing subtitle"):
            release.validate(self.root)

    def test_packaged_skill_links_decode_paths_and_preserve_fragment_handling(self):
        entrypoint = self.root / release.SKILL / "SKILL.md"
        for target in ("references/%6deasurement.md#evidence-to-retain", "#local-section"):
            with self.subTest(target=target):
                entrypoint.write_text(f"## Local section\n[Guidance]({target})\n")
                release.local_links(self.root, entrypoint, set(release.RUNTIME))
        entrypoint.write_text("[Guidance](#old-section)\n## New section\n")
        with self.assertRaisesRegex(release.ReleaseError, "missing Markdown anchor"):
            release.local_links(self.root, entrypoint, set(release.RUNTIME))
        for target in ("%2e%2e/%2e%2e/%2e%2e/outside.md#details", "references/missing.md#details"):
            with self.subTest(target=target):
                entrypoint.write_text(f"[Guidance]({target})\n")
                with self.assertRaisesRegex(release.ReleaseError, "broken or escaping local link"):
                    release.local_links(self.root, entrypoint, set(release.RUNTIME))

    def test_unexpected_stage_content_preserved(self):
        release.build(self.root)
        private = self.root / "dist/local-plugin/private.txt"
        private.write_text("synthetic local content")
        with self.assertRaises(release.ReleaseError):
            release.build(self.root)
        self.assertEqual(private.read_text(), "synthetic local content")

    def test_symlink_output_rejected(self):
        (self.root / "dist").symlink_to(ROOT)
        with self.assertRaises(release.ReleaseError):
            release.build(self.root)

    def test_private_patterns_and_escaping_links_rejected(self):
        # Compose synthetic patterns so the test file contains no actual private credential/path.
        with self.assertRaises(release.ReleaseError):
            release.privacy_check("/" + "Users" + "/example/private", "synthetic")
        with self.assertRaises(release.ReleaseError):
            release.privacy_check("ghp_" + "x" * 36, "synthetic")
        (self.root / "README.md").write_text("[escape](../outside.md)")
        with self.assertRaises(release.ReleaseError):
            release.validate(self.root)

    def test_clean_release_requires_git_provenance(self):
        with self.assertRaises(release.ReleaseError):
            release.build(self.root, require_clean=True)


class InvocationTests(unittest.TestCase):
    def test_only_unambiguous_fields_determine_prompt_and_policy(self):
        name = "ci-health-preflight"
        interface = ('interface:  # heading\n'
                     '  display_name: "Use $ci-health-preflight"\n'
                     '  short_description: "CI #1"\n'
                     '  default_prompt: "Use $ci-health-preflight."\n')
        policy = "policy:\n  allow_implicit_invocation: false\n"
        commented = policy.replace("false", "false  # formerly allow_implicit_invocation: true")
        release.validate_invocation(name, commented + interface)
        for invalid in (
            interface + policy.replace("false", "true"),
            interface + policy.replace("false", '"false"'),
            interface + policy.replace("false", "falsehood"),
            interface + policy.replace("allow", "# allow"),
            interface + policy.replace("policy:\n", ""),
            interface + policy + "  allow_implicit_invocation: true\n",
            interface + policy + policy,
            interface + '  default_prompt: "Use $ci-health"\n' + policy,
            interface.replace("Use $ci-health-preflight.", "Use $ci-health.") + policy,
            interface.replace("Use $ci-health-preflight.", "Use $$ci-health-preflight.") + policy,
            interface.replace("default_prompt:", "# default_prompt:") + policy,
            interface + policy + "# comment\u0085  allow_implicit_invocation: true\n",
            interface + policy + "---\n" + interface + policy,
        ):
            with self.subTest(metadata=invalid), self.assertRaisesRegex(release.ReleaseError, name):
                release.validate_invocation(name, invalid)


if __name__ == "__main__":
    unittest.main()
