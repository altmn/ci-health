# Releasing

A request to "get to production" includes publishing a new versioned release and updating and verifying existing installed copies without another confirmation. This includes documentation-only releases. Use the reviewed checkout’s `AGENTS.md` and `CONTRIBUTING.md` as authoritative. Packaged readers can follow the [project instructions](https://github.com/altmn/ci-health/blob/master/AGENTS.md#getting-to-production). Local package preparation alone does not request production.

1. Work on a new feature branch. Update the canonical package version in `plugin.json` and `CHANGELOG.md` for each new release, including a documentation-only production request. The helper's collector version tracks helper changes; change schema/definition identifiers only with deliberate compatibility handling.
2. Run offline tests, package validation, and relevant independent behavior trials. Review source changes and all intended Git refs for sensitive data, including author metadata. Do not push backup refs or raw evidence.
3. Open a pull request and inspect the effective rules for `master`, including rulesets. Require `Validate and test` on the current PR head and merge reviewed changes. Match the merged revision to the PR. Verify the checks and both CodeQL analysis uploads for each revision and review alerts separately. Do not reuse the merged branch. Keep the validation workflow read-only, time-bounded and pinned. Check GitHub’s managed CodeQL configuration with `gh api repos/altmn/ci-health/code-scanning/default-setup`. Confirm both languages, the extended query suite and the weekly schedule.
4. From the clean merged revision, run `python3 scripts/release.py build --require-clean`. Inspect the runtime member list and `dist/build-info.json`; compare ZIP bytes across repeated builds if packaging changed. The `.sha256` file records archive integrity, not a publisher signature.
5. Tag the reviewed commit and publish the archive and checksum through a GitHub release when a release is intended. Do not attach local captures, test workspaces, or generated files outside the runtime allowlist. Do not submit to a plugin directory without a separate decision.
6. [Verify the published release](#verify-the-published-release) before installation. Follow the [global installation checks](https://github.com/altmn/ci-health/blob/master/AGENTS.md#global-installation-checks) for all existing hosts. Use the [installation verification procedure](https://github.com/altmn/ci-health/blob/master/docs/installation-verification.md) in `docs/installation-verification.md` before and after shared updates. Keep shared standalone files outside Codex discovery paths. Use the supported CLI update path. Only register or re-add the existing installation if needed.

```bash
codex plugin marketplace add "$PWD"
codex plugin add ci-health@ci-health-dev
codex plugin list --marketplace ci-health-dev --json
```

Verify the installed version and bundled skills, including their relative references. Test `$ci-health`, `$ci-health-preflight`, and `$ci-health-optimize` discovery in a new session if needed. Evaluate implicit selection, UI behavior, and real-world savings separately. Resolve installation issues through the supported host commands.

For updates, use the current CLI's documented marketplace/plugin update path (`--help`); if removal/re-addition is required, preserve unrelated installations and user configuration. The source archive is reproducible from runtime file bytes, not dependent on an absolute local path or checkout time.

## Prepare while scans finish

For steps 3–5, use a reviewed local checkout with Python 3.11 or later and authenticated GitHub CLI access. Never run unreviewed PR code with credentials. Keep managed Python and Actions scanning on the extended suite. Recheck provider eligibility before relying on overlays. A default-suite-only optimization would remove required queries.

On the exact reviewed PR head, build with `python3 scripts/release.py build --require-clean`. Inspect the ZIP members and build record. Record its SHA-256 as `digest` and verify the PR before merging.

```bash
python3 scripts/release_checks.py --sha "$head" --ref "refs/pull/$pr/head"
```

After merge, verify that the merged tree matches the reviewed tree. From a fresh worktree at that full merge SHA, the following sequence overlaps a separate clean build with the protected checks. Set the reviewed version and release notes path first. Use this sequence only for an authorized release.

```bash
python3 scripts/prepare_release.py --pr "$pr" --head "$head" --merge "$merge" --sha256 "$digest" &&
  git push origin "$merge:refs/tags/v$version" &&
  gh release create "v$version" --verify-tag --title "CI Health $version" --notes-file "$notes" \
    "dist/ci-health-$version.zip" "dist/ci-health-$version.sha256"
```

Both helpers only read GitHub. Preparation uses the same clean build as step 4, compares the reviewed digest, verifies both workflows and fresh analysis uploads on each revision, checks alerts and compares effective SARIF rule IDs across revisions. It exposes `dist/` only after rechecking job identities and staged files. Stop on missing, changed or failed evidence. Investigate changes to the scanner or query set before retrying. Always perform step 6.

## Verify the published release

Use the clean checkout and `dist/build-info.json` from step 4. Obtain the full merged commit ID from the reviewed PR, the actual published tag from GitHub and its resolved commit ID (peel an annotated tag). Download both published assets into a new private directory, separate from the build output.

```bash
python3 scripts/verify_release.py --reviewed-commit "$merge_sha" \
  --tag-commit "$resolved_tag_sha" --published-tag "$published_tag" \
  --assets "$download_dir"
```

This offline check compares the supplied identities, version, checksum, ZIP members and bytes with the build record and checkout. It relies on the provenance of the supplied evidence. Investigate any mismatch before installation.

## Live collector check

Run a live collector smoke test after publication when collector behavior changes, or when explicitly requested. A documentation-only release needs no live collection unless requested. Use a small, completed GitHub Actions window in `altmn/ci-health` with existing read access, or the explicitly authorized target. Follow the [helper contract](../skills/ci-health/references/helper-schema.md) and keep the capture in a new private directory outside Git. Record the outcome and limitations in delivery notes. If access is unavailable, report the gap without claiming a passing check.
