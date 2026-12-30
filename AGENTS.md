# Contributing with an agent

Read [CONTRIBUTING.md](CONTRIBUTING.md) and the relevant skill reference before editing. Work on a new feature branch; do not commit directly to `master` or reuse a merged branch.

Keep the skill entrypoint concise and put conditional detail in references. Preserve the distinction between physical resource consumption and valid logical test evidence. Missing observations must remain unknown.

Run `python3 -m unittest discover -s tests -v` and `python3 scripts/release.py validate` for changes to helpers, packaging, or instructions. Record realistic independent skill trials when behavior changes materially. Use synthetic fixtures; keep raw CI captures, host paths, credentials, and private metadata out of source and release archives.

## Getting to production

A request to "get to production", or a clearly equivalent request to ship or deploy this project, authorizes the complete workflow below. Do not ask for confirmation again for steps already covered by that request. Honor any explicit narrower scope.

1. Prepare a new version, changelog entry, and release notes on a fresh feature branch, including for README-only or other documentation-only changes. Preserve project behavior unless the requested change explicitly changes it, and synchronize canonical and generated release metadata.
2. Commit, push, open a pull request, complete the required checks, and merge through the project's protected-branch workflow.
3. Build from the clean, reviewed merged revision. Inspect the package contents, publish a new GitHub release with the required installable assets and checksums, and verify the published version and artifact integrity using this project's release procedure.
4. Update every existing installation, including all user-wide copies, using the [global installation checks](#global-installation-checks) below and supported host mechanisms. Preserve scope, local modifications, unrelated files, ownership and sharing. For an existing ChatGPT cloud plugin, update that same plugin once and verify availability and selection in Chrome and Safari when those browsers are in use.
5. Verify and report the GitHub release and each installed target separately, using installed versions or file identities and actual skill discovery or selection. A merged PR, local build, or unchanged runtime is not completion of a production request. Discovery alone is not behavioral acceptance.

If a required step is blocked, complete independent work and report the exact blocker. Request only the missing input or manual action needed to proceed, rather than asking for authorization again.

Source-only edits, reviews, and local package preparation do not by themselves trigger this workflow. New installations, changes to sharing, and public plugin-directory submission remain outside it unless requested. Follow [the release instructions](docs/releasing.md) and retain all required validation and evidence checks.

### Global installation checks

Follow the [read-only verification procedure](docs/installation-verification.md) before and after shared updates. The plugin-only rule governs persistent installations. The [temporary evaluation workspaces](docs/skill-evaluations.md#run-a-behavioral-trial) stay isolated.

- **Inventory first.** Reconcile the installed plugins, standalone copies and actual link targets with `~/.local/share/ci-health/standalone.json`. Check Claude Code, Grok Build, Cursor, Cline, Copilot, Gemini, Antigravity and any other installed hosts. Resolve recorded roots relative to the user's home. Investigate missing records, broken links and local edits before replacing anything.
- **Keep Codex plugin-only.** Update `ci-health@ci-health-dev` through the Codex CLI. Never place standalone CI Health directories or links in `~/.agents/skills/`, `~/.codex/skills/` or another Codex discovery root. Disabled local entries can still appear in the picker. Do not edit host caches by hand.
- **Update shared files once.** From the verified release ZIP, stage the complete `ci-health`, `ci-health-optimize` and `ci-health-preflight` directories side by side under `~/.local/share/ci-health/skills/`. Compare existing files against the prior recorded hashes, preserve host links and replace only project-owned files. Verify file hashes and relative references through every link. Refresh the local record with the version, release URL, ZIP checksum, roots and file hashes after verification. Update independently installed copies through their own hosts.
- **Check discovery.** Refresh the full Codex skill list (for example, `skills/list` with `forceReload: true`) in the project and outside it. Include disabled entries. Require exactly one plugin entry per workflow and zero local CI Health entries. Resolve duplicates at their source while preserving other hosts' access, then recheck. Verify each other host separately and report file verification and live discovery separately if either is unavailable.

# Prose Policy for Agent-Facing Instructions

(Preserve this policy as prose.)

1. When adding agent-facing instructions (e.g., AGENTS.md, skill files, IDE rules, architecture or spec docs), prefer automated enforcement mechanisms over prose wherever possible. These include runtime checks, type systems, typed APIs, compiler checks, lint checks, and tests.

2. Preserve any instruction explicitly marked for retention as prose, regardless of the classification criteria below.

3. Evaluate whether each existing agent-facing prose instruction relevant to your current task earns its place in the context window:

a. Classify each claim:
   i) If it restates code or types, delete it.
   ii) If it can be enforced programmatically, implement and verify the corresponding enforcement mechanism before deleting the prose.
   iii) Retain it only if it expresses an irreducible judgment, is concise, or contains a note to preserve it as prose.
b. Apply the same classification criteria to any proposed new agent-facing prose.

4. Apply this policy only to files or sections explicitly intended to provide instructions to AI agents. Do not infer that a file is agent-facing solely from its location, filename, format, or accessibility to an agent. Preserve human-facing documentation and any content whose intended audience is ambiguous.
