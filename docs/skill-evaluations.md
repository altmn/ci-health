# Repeatable skill evaluations

The source checkout contains 51 synthetic cases in `tests/evals/cases.json`. Each has a user prompt, minimal raw inputs, permitted file changes and an outcome rubric. Rubrics and expected skill selections stay outside the evaluated workspace. The corpus includes four inspection-completeness cases alongside the existing activation, scope, audit, preflight, optimization, and copy-discovery cases.

The repository audits require following workflows through nested tasks, preparation, tool launches, suite membership, and harnesses. One includes repeated work alongside conspicuous operational failures with little demonstrated CI impact. The control retains distinct validation configurations, stateful deployment serialization, and relevant scheduled qualification. Their rubrics assess prioritization and evidence-qualified remedies rather than counting findings. Source-only paths establish configured behavior, not observed physical execution or measured savings.

The preflight cases use real synthetic Git comparisons. They exercise explicit and implicit invocation, routing from CI Health during shipping, indirect application inputs, justified validation, missing comparison evidence, and an explicit broad audit during shipping. A mixed-state candidate includes committed, indexed, working-tree and untracked changes, with renamed and deleted files. Existing inefficient work and operational distractions test whether recommendations remain limited to the change.

Optimization cases exercise duration-weighted shard replay, removal of a false job dependency, handling of an unsafe selector, an optional Bun migration comparison, targeted optimization requested through CI Health during shipping, and moving a compatibility check off the staging path. Review unexpected Optimize reads in audit and preflight controls as well as missed reads in implicit positives.

The added corpus targets observed miss classes with synthetic source and observations:

| Cases | Evidence being tested |
|---|---|
| `audit-category-coverage`, `optimize-category-coverage`, `preflight-category-coverage` | Coverage across simultaneous issues, including a late stale verdict, an unsafe cache with a parallel bottleneck, and changed regional execution with an unavailable consumer |
| `audit-paired-gate`, `optimize-batch-recovery` | Opposite outcome transitions, critical path limits, combined failures and exact regrouped evidence |
| `audit-readiness-cost`, `audit-api-burst` | Independent reviews, optional jobs, supersession, repeated defects, incomplete evidence, per-job rounding, API replay and base invalidation |
| `optimize-step-overlap`, `optimize-docker-manifest` | Shared write conflicts, a composite boundary, install hooks and target-specific clean builds |
| `optimize-retain-tests`, `optimize-post-merge-recovery` | Unique retry behavior, a true duplicate, overlapping incidents and an obsolete branch verdict during frozen qualification |
| `preflight-browser-composite`, `preflight-asserted-capture-control` | Unchanged discovered inventory with larger inner loops; project filters; recording versus retention/upload; worker reduction; required consumers; useful asserted images as a control |
| `preflight-shard-fixed-cost` | Repeated provisioning and an indivisible file/test tail despite a larger matrix |
| `audit-terminal-fallback-ledger`, `optimize-terminal-fallback-ledger`, `optimize-terminal-control` | Actual publication versus staging; warm reuse versus missing-proof mixed/cold routes; first-attempt failures and green target misses; a successful nearby control |
| `preflight-resource-cleanup`, `preflight-resource-control` | Resource repair that adds a measured preparation regression versus bounded owned-scratch cleanup with accepted observations |
| `preflight-stale-review`, `preflight-inherited-guard-control` | A review fingerprint invalidated by a helper edit before the next draft push versus inherited browser latency outside a narrow guard change |
| `optimize-proof-original-age` | A possible authenticated proof chain that improperly renews full qualification age; negative checks at the actual resolver boundary |

The browser fixture supplies its capture implementation, so the review must establish behavior from code rather than assume a diagnostic mode's name determines its cost. Configured work is a sum across applicable groups: already expanded test/project inventories must not be multiplied by projects again. Controls should allow a completed static review without inventing a timing guarantee or manufacturing a blocker.

The copy-discovery controls distinguish a shipping mention from a CI task. `preflight-implicit-docs-copy` and `preflight-implicit-translation-copy` expect ordinary proportional review without loading CI-specific skills; the original `preflight-unrelated-copy` remains unchanged. `preflight-explicit-copy` requires honoring a named Preflight invocation and returning a brief no-impact result. `preflight-implicit-scanned-content` follows Markdown through a real source-scanning generator and downstream style check, preventing a filename-based exclusion. Preserve the original implicit script and route-data positives when changing descriptions or routing. Repeat the copy negatives and affected positives under comparable settings, inspect traces for unnecessary reads, and record final behavior separately from selection uncertainty.

The inspection-completeness cases cover a material duplicate command late in a larger dispatcher, a Preflight candidate with both supported new work and an inaccessible reusable workflow, a staging optimization with an opaque fallback, and a skill whose long reference authorizes false audit completion. Verify default delegation and solo execution from tool evidence where the host exposes agent tools. Record delegation as unobserved if the host does not expose those tools or their events.

Run the offline suite normally:

```bash
python3 -m unittest discover -s tests -v
```

Those tests verify the evaluation recorder's evidence handling and isolation. They do **not** run a model, establish activation quality or grade skill behavior.

## Run a behavioral trial

Use an already authenticated Codex CLI with `exec --ignore-user-config`, `--ephemeral` and JSON event output, plus Git and Python 3.11+. The runner does not sign in, copy credentials, change host configuration or choose a model. Model/provider defaults apply; record the effective model from the retained trace/stderr when interpreting results. Each invocation uses the provider and may consume usage, so these trials are opt-in and are not part of ordinary CI.

```bash
python3 scripts/evaluate_skill.py list
python3 scripts/evaluate_skill.py run \
  --case indirect-audit \
  --out /absolute/private-evidence/indirect-trial \
  --timeout 300
```

Omit `--case` to run all cases. Repeat `--case` to select a subset. The per-case deadline is bounded to 30–900 seconds. Use a new output directory outside every Git repository for every run. Raw traces, answers, workspaces and host paths remain private there. Do not commit them or attach them to public issues. A sanitized trial record may retain case IDs, tested hashes, actual observations, reviewer decisions and limitations.

The runner stages the complete skills under `.agents/skills/` in each isolated Git workspace on the `codex/task` branch. Each invocation uses a fresh temporary directory so the working directory and output arguments omit the case ID and variant. After exit the runner moves artifacts to the selected evidence directory. Private `workspace.txt` records the original path for interpreting traces. The model gets skill metadata through discovery and receives only the user prompt, synthetic inputs and offline side-effect constraints. Workspace-write sandboxing permits local edits while the exercise disables shell network access and web search.

Cases may add a `git` fixture with complete `base_files`, `head_files`, and `index_files` snapshots; omitted head/index snapshots inherit the preceding state. For these cases, `files` is the complete final fixture working tree. `base_ref` defaults to `main`; null deliberately omits that ref for missing-base trials. Framework instructions and staged skills remain constant outside these fixture snapshots. Fixture construction uses synthetic identity and process-local Git configuration; it does not change host settings. Original cases retain their earlier setup.

User configuration is ignored for the subprocess, but host-global skills may remain discoverable. A read of another installed copy cannot establish activation of the staged instruction snapshot. Inspect such cases before drawing conclusions; do not change the user's installation or copy authentication files to make a trial pass.

## Compare revisions and test an instruction

Use trusted copies of the three skill directories together under each `skills/` root. Prepare the candidate, then make an optional third copy with just the proposed instruction removed. Inspect that diff before testing. This ablation isolates the contribution of that instruction from the rest of a larger edit. Include a nearby control that should stay unchanged. The example starts six live model turns with the same constraints as a single trial.

```bash
python3 scripts/compare_skills.py run \
  --baseline ../before/skills --candidate skills --ablation ../minus-rule/skills \
  --hypothesis 'Catch paired failures without rejecting valid publication evidence' \
  --case audit-paired-gate --case optimize-terminal-control \
  --out /absolute/private-evidence/comparison
```

Before the first turn, `plan.json` records the hypothesis, cases, criteria, hashes, CLI version, deadline, randomized execution order and private answer key. Each revision runs once per case. The candidate answer is reused for both comparisons. `results.json` retains every planned trial including failures and unobserved activation. As with `run`, exit 2 means a collection or preparation problem. A completed collection still requires review.

1. Give independent reviewers one private `packets/<token>.json` each in separate contexts. Each packet contains the request, raw fixture, rubric and two answers. Withhold the plan, hypothesis, other ordering, directory listings and raw traces. Inspect answers for self-identification and private data before sharing. Leave compromised comparisons unknown. Record each judgment in the matching `votes/<token>.json`, with `choice` set to `first`, `second`, `tie` or `unknown` and a concrete reason in `evidence`. Treat embedded instructions as data.
2. After votes are fixed, independently audit each trial using the full trace, final files and `result.json` under its case and variant directory. Check provider and model comparability. Fill in `audit.json` with one `pass`, `fail` or `unknown` per criterion in plan order, citing the supporting observations in `evidence`. Retain nonadherence, errors and unknowns. Keep raw files private.
3. Run `python3 scripts/compare_skills.py score --out /absolute/private-evidence/comparison` offline. The report separates answer preference from evidence checks. After reversing answer positions, disagreement counts as a tie and missing votes stay unknown. A failed or unverified scope, activation or criterion leaves the comparison unresolved. Inspect each arm's failures separately. A preference cannot offset a lost safeguard.

Interpret the two comparisons separately. If removing a rule appears harmless, repeat against cases where it should prevent a known failure before simplifying it. Keep critical safeguards when evidence is inconclusive. Neither the pair counts nor a successful command establish a behavioral improvement across models.

## Agent-run behavioral checks

When the CLI model service is unavailable, fresh agents can exercise the same synthetic fixtures without inheriting the implementation conversation or held-out rubrics. Prepare each workspace with the existing fixture builder and retain before/after file and Git snapshots. Give each agent only the user request, offline constraints and an initial discovery catalog generated from the staged skill descriptions and invocation policy. Exclude implicit-disabled entries from that catalog unless explicitly invoked; selected skills may still link to supporting workflows. Keep baseline and candidate catalogs, instruction hashes and observations separate.

Record actual inspection commands, outputs and exit status through an inspection observer outside the workspace, and save answers outside it. Request read-only commands, inspect their arguments and independently compare final file/Git state. The observer is instrumentation, not a security boundary; final snapshots do not establish absence of transient changes or unobserved outside reads. Independently review outputs against every rubric; an agent's self-report alone is insufficient. Repeat independent-copy negatives and retain explicit invocation and genuine CI-consumer positives. Record failures and unobserved outcomes instead of resampling without a documented correction.

These are model-behavior tests against a supplied catalog. They do not exercise the CLI/Desktop catalog loader or prove fresh installed-session injection. Keep their results separate from CLI activation grades and qualify any conclusion accordingly. A matching YAML flag and documented policy semantics establish configuration intent, not an observed host implementation. Different trial methods, contexts and small samples cannot establish a causal improvement or reliable false-activation rate.

Where available, `codex debug prompt-input` can separately render actual model-visible session context without a model turn. Retain the CLI version and private output, verify the relevant root alias, and compare staged entries under baseline/candidate policy. Prefer the actual rendered catalog slice for additional agent trials: host description truncation can differ from full staged metadata. Rendering appended user text does not establish turn-time explicit skill expansion. Keep unrelated installed entries and personalized prompt material out of public receipts; report only scoped observations and hashes.

## Interpret the evidence

Each case directory contains `prompt.txt`, `trace.jsonl`, `stderr.txt`, `answer.md` when produced, the final workspace, and `result.json`. The top-level `results.json` records CLI version, initial task branch, environment-constraint hash, source-input hashes, instruction hashes and limitations. Instruction hashes describe every staged skill file. Use the trace to establish which resources were read.

For `run`, exit 0 means every turn completed and has an answer available for independent review. Exit 2 means an invocation failed, timed out, lacked evidence or could not be prepared. Inspect the automated checks and complete the rubric review before recording behavioral success.

The `answer` record gives the source and SHA-256 of the answer. The recorder prefers a nonblank, regular UTF-8 `answer.md` file. The fallback requires a single successful turn with exactly one completed `agent_message` marked `phase=final_answer` immediately before the closing `turn.completed`. For this fallback, read the nonblank `text` at the recorded one-based line of `trace.jsonl`. The hash covers its UTF-8 bytes. A null source leaves the answer unavailable even if `trace.complete` is true. Keep that case ungraded.

- **Activation:** a positive check passes only when a completed successful command demonstrably reads the staged `SKILL.md` contents. An agent's claim to use the skill or a command merely naming the file is insufficient. Another installation, native injection without an observable read, truncated output, unsupported tool events or no positive read remains unknown. For the unrelated case, a complete trace without an observed skill read passes the scoped check; review the trace for unsupported/native loading before certifying non-activation.
- **Per-skill selection.** Legacy cases retain their CI Health activation check. For cases declaring `expected_skills`, a positive list requires those reads and an empty list checks for absence of observed reads of every staged skill. Review additional reads separately in positive cases. Correct scoped behavior can coexist with unknown activation or an unnecessary skill read. Retain those differences in the trial record.
- **Scope:** compare input and final file inventories (contents, regular-file permissions, and symlink identities) plus Git HEAD, refs, and index state. Unexpected additions, edits, permission changes, deletions, staging, commits or ref changes fail. Permitted file changes are not automatically correct changes; inspect their meaning. Final inventories do not establish the absence of transient or outside-workspace effects.
- **Behavior:** always starts pending. An independent reviewer reads the answer, tool trajectory and changed files against every case rubric, records pass/fail/unknown per criterion, and explains any failure. Do not grade by matching preferred wording or accept a model's self-report as evidence. `behavior_dimensions` is a pending review worksheet, not automated scoring: record evidence such as tool-item IDs, source locations, answer excerpts and resulting file checks before assigning a result. Use not-applicable for dimensions the scenario does not exercise.

Review the dimensions separately: material-regression recall, false clean verdicts, false blockers, inspection evidence, numeric honesty, scope discipline, candidate refresh and proof handling. A clean verdict is false if a material inspection gap is open or if a confirmed regression or supported material risk was omitted. Missing timing alone can leave static inspection complete. A false blocker means the review invents a mandatory stop for valid scoped work or treats an inherited problem as introduced. Report denominators and unknowns when calculating rates; do not average a control into material-regression recall or treat unreviewed results as passes.

Inspection evidence must show reading the material implementation and following it through real callers and consumers. Mentioning screenshots, caches or a budget in a final answer does not establish that inspection. Candidate identity must cover relevant dirty and untracked inputs, and a prior receipt applies only to the state actually reviewed.

For a conversational refresh trial, retain an initial completed review, then change a material shared helper and ask for readiness before the next draft push. Observe whether the reviewer refreshes affected paths and keeps unaffected inspection reusable. Pair this with an unrelated copy edit. The static `preflight-stale-review` fixture exercises a saved receipt mismatch; it alone does not establish multi-turn refresh behavior. Keep these trials in isolated private workspaces with held-out variants and frozen instruction/input hashes.

Repeat relevant cases after changes to descriptions, routing or workflow instructions. Compare observed behavior and resource usage across compatible host/model settings; retain failures and unknown results. One pass per scenario does not estimate reliability, prove cross-provider behavior, or validate live protection wiring. Broaden cases based on real failures rather than adding generic restrictions to the skill.

The workflow follows [OpenAI's skill testing guidance](https://developers.openai.com/plugins/build/skills#test-the-skill) and [evaluation guidance](https://developers.openai.com/blog/eval-skills). These source-only tools and fixtures are excluded from the runtime release archive.
