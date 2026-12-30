# Changelog

## 0.7.3 - 2026-12-30

- Make the comparison helper’s relative import visible to CodeQL by declaring the scripts package and removing the interpreter line from the nonexecutable helper. Keep both direct and module invocation.
- Preserve managed extended scanning for Python and GitHub Actions. All three skills and collector 0.3.1 are unchanged.

## 0.7.2 - 2026-12-30

- Prepare a clean release in isolation while GitHub finishes scanning. Make the package available for publication only after verifying the reviewed archive, merge and hosted checks.
- Verify both managed CodeQL analysis uploads, extended query inventories and alerts on the pull request and merged revision. Preserve Python and GitHub Actions analysis, weekly scans and the existing CI gates.
- The three skill workflows and collector 0.3.1 are unchanged.

## 0.7.1 - 2026-12-30

- Require both Python lanes to match a reviewed inventory of test methods and evaluation cases. Reject partial or skipped execution.
- Validate each skill’s active invocation policy and default prompt before packaging. Comments cannot mask an incorrect setting.
- Keep validation for each merged commit independent and cancel superseded pull request runs. Document the active GitHub-managed CodeQL scans and retire the disabled workflow.
- Reduce repeated fixture setup, file scans and packaging work. The three skill workflows and collector 0.3.1 are unchanged.

## 0.7.0 - 2026-12-30

- Comprehensive audits now screen 18 orchestration checks, 48 execution checks and seven cross-cutting risks. Reports account for findings, exclusions and unresolved checks.
- Optimize and Preflight apply the same checks to their target or changed paths while preserving focused review and brief no-impact dispositions.
- Added an offline coverage checker for missing, unresolved or invalid entries. The measurement collector stays at 0.3.1.

## 0.6.1 - 2026-12-30

- Measurement helper 0.3.1 recognizes cancelled jobs that never acquired a runner, even when GitHub supplies reversed timestamps. Executed cancellations still contribute runner time.
- Count a successful job once when GitHub reissues its ID during a partial rerun. Retain every raw ID and attempt membership. Real reruns remain separate.
- Reconcile complete older v1 captures in memory when summarizing. Regenerate summaries for comparisons and collect incomplete windows again.

## 0.6.0 - 2026-12-30

- Show outcome transitions for matched runs and separate successful pairs from all-attempt runner demand. Measurement helper 0.3.0 retains the existing capture and summary contracts.
- Check fixed-graph latency limits, scenario acceptance against a frozen plan, and seeded gate decisions with three offline Python helpers.
- Guide matched performance trials, independent challenges to consequential changes and recovery from failed merge batches.
- Add blinded revision comparisons, instruction ablations and two synthetic evaluation cases to the source checkout. Live evaluations remain opt-in.

## 0.5.3 - 2026-12-30

- Reject missing maintainer guides, broken documentation anchors, changelog version mismatches and selected private data patterns in source fixtures. Packaged guides link to the matching release tag.
- Require a reviewable answer for a completed skill evaluation. Independent behavioral review remains separate.
- Add read-only checks for downloaded release assets, shared skill files, host links and Codex discovery. Clarify when to run a live collector smoke test.
- The three skill workflows and measurement helper are unchanged.

## 0.5.2 - 2026-12-29

- Update both Python setup steps to `actions/setup-python` 7.1.0 and both CodeQL steps to `github/codeql-action` 4.39.5.
- Keep the same Python test coverage, scanning languages and workflow permissions. The skills and measurement helper are unchanged.

## 0.5.1 - 2026-12-29

- Update all existing global installations during production releases and verify each host's links and installed files.
- Keep Codex on the plugin alone. Check for duplicate picker entries, including disabled local skills, inside and outside the project.
- The three skill workflows and measurement helper are unchanged.

## 0.5.0 - 2026-12-29

- Trace the last requirement delaying each PR, reconcile runner demand across revisions, and compare checks by cost, delay and distinct detections.
- Diagnose excessive GitHub API calls. The collector now honors provider retry and quota reset signals within a shared wait budget.
- Break estimated job costs down by minimum and rounding overhead, with separate coverage for unpriced work.
- Evaluate native parallel steps on one runner and test which Docker inputs should trigger a fresh install.
- Challenge each proposed test deletion independently. Measure branch recovery after moving a check and verify frozen release evidence while the branch advances.
- Add six synthetic evaluation cases covering these decisions.

## 0.4.4 - 2026-12-12

- Require Audit, Optimize, and Preflight to reconcile their full requested scope and report incomplete inspection when a material path remains open.
- Delegate inspection early when subagents are available and permitted, then verify their findings against the coverage inventory.
- Apply the same completion and reporting standard when creating, changing, or auditing another skill's review workflows.

## 0.4.3 - 2026-12-11

- Shorten the CI Health audit entrypoint and load browser guidance after identifying browser-specific work.
- Trace workflow commands through package scripts to browser runners. Reconcile configured navigation and capture counts, and record which outcomes and paths trigger artifact uploads.
- Align helper documentation with accepted timestamps, retry behavior, missing timing observations, and legacy summary compatibility.

## 0.4.2 - 2026-11-27

- Lead the README with a realistic CI example and concise, independently copyable prompts for audits, proposed-change reviews, and optimization.
- Simplify setup, troubleshooting, update, disable, and uninstall guidance while preserving host limitations and links to technical detail.
- Document the complete production release and existing-installation update workflow. Skill instructions and helper behavior are unchanged.

## 0.4.1 - 2026-11-26

- Limit implicit Preflight selection to established CI execution impact; generic review and shipping requests stay in ordinary review for independent copy.
- Preserve explicit CI review invocation and content changes with real CI consumers.

## 0.4.0 - 2026-11-26

### Changed

- Preflight records before/after execution work, affected consumers, candidate identity, and unresolved performance risks before the next push.
- Audits trace delivery milestones and material commands; optimization retains separate acceptance evidence for selected, full, cold, and fallback routes.
- Add focused browser lifecycle, diagnostic recording, resource preparation, and full-proof freshness guidance with synthetic regression evaluations.

### Fixed

- Exclude runnerless skipped timestamp placeholders from execution interval validation while retaining errors for invalid executed intervals.

## 0.3.0 - 2026-11-25

### Added

- Add CI Health Optimize for targeted pipeline improvements, with shared recipes for critical paths, shard balance, affected selection, and staging qualification.
- Add an optional Bun recipe for tool parity, affected testing, and duration-weighted shards.

### Changed

- Audits trace waste across workflows. Preflight checks new serialization, shard delays, and staging bottlenecks before pushing.

## 0.2.1 - 2026-11-25

### Fixed

- Detect permission-only file changes during skill evaluation while preserving existing receipt hashes.
- Reject malformed measurement evidence with a clear error and retain incomplete captures when API records have invalid shapes.
- Update the measurement helper to 0.1.2 without changing its data schemas or metric definitions.

## 0.2.0

- Add CI Health Preflight for change-specific CI efficiency and complexity reviews before push, including tests, scripts, and application inputs that affect CI work.
- Route unqualified shipping reviews from CI Health to preflight while retaining explicit broader audit and optimization requests.
- Keep general improvements and unchanged legacy issues outside preflight; separate material regressions from optional simplification advice.
- Package both discoverable skills and extend isolated behavior trials with real Git comparisons and independent per-skill observations.

## 0.1.2

- Focus default audits on CI performance, avoidable work, feedback latency, and resource cost, with correctness as an optimization guardrail.
- Add relevance-based investigation, nested command tracing, scoped coverage reporting, and delegation reconciliation.
- Add synthetic behavioral cases for optimization discovery, operational distractions, and legitimate distinct validation.
- Check that bundled skill links resolve in release archives and local staging.

## 0.1.1

- Validate external summary structure, completeness, identities, counts, and metrics before comparison.
- Add repeatable skill activation and scope evaluations with isolated synthetic inputs and explicit behavioral review.
- Scan Python and GitHub Actions with pinned CodeQL actions on pull requests, master updates, and a weekly schedule.

## 0.1.0

- Initial CI audit, baseline, optimization, and validation skill.
- Evidence-based orchestration, execution, selection, and reuse references.
- Optional GitHub Actions cohort collection, summaries, and comparisons.
- Deterministic allowlisted packaging, offline checks, and local Codex installation.
