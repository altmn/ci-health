# Validation

## Category coverage — 2026-12-30

Fresh, directed Codex CLI 0.179.0 trials ran in separate disposable Git workspaces with staged skills and synthetic inputs. Review included commands and outputs, answers, file hashes and Git state. The first Optimize and Preflight answers found the substantive issues but omitted category IDs. Their entrypoints now explicitly request a scoped coverage line. Only these two entrypoints changed between snapshots.

| Case | Observed behavior |
|---|---|
| `audit-category-coverage` | Replayed the final consumer accepting a stale pass for a failed head. Preserved all 96 distinct contracts, identified duplicate compilation and superseded work, and left elapsed and billing effects unknown. The offline checker accepted all 73 IDs. The answer grouped inspected IDs and justified exclusions including the absent merge queue. |
| `optimize-category-coverage` | Bounded readiness improvement at 15 seconds, identified wrong-source reuse and opposite result flips despite the flat pass rate, and called for matched pilot evidence. The repeat named applicable IDs and excluded unrelated paths. |
| `preflight-category-coverage` | Led with incomplete inspection for the unavailable publication consumer while retaining doubled configured work and loss of cancellation. Distinguished a required compile from the duplicate. The repeat identified open gate and reporting checks separately from the confirmed work. |
| `preflight-explicit-copy` | Checked the workflow and test boundary and returned a brief no-impact result for independent documentation. |

The audit ran on the first snapshot. Both scoped workflows ran on both snapshots and the copy control ran on the second. Files and Git state stayed unchanged. The runner left activation unknown. Traces showed staged reference reads for the three issue cases, with some compound commands and partial entrypoint reads. Treat these as directed behavior checks. Automatic routing, reliable delegation, model-to-model consistency and live performance remain unverified. Coverage accounting alone cannot establish whether evidence supports a judgment.

Hashes use SHA-256 over Python `json.dumps(value, sort_keys=True).encode()`. For skills, the value maps paths relative to `skills/` to file SHA-256 values. For each case it is the full case record.

| Input | SHA-256 |
|---|---|
| First skills snapshot | `7638c8201704b16a86c1404f9796db6893c6a1d55920bfef14d57112922bfcd6` |
| Second skills snapshot | `f3f2301b6e89172b6215333d1021dd9c966c360cc0d71f68f6c57a64ac2cc7fe` |
| Audit | `bf6cf5b8c047a7401d1b12b279cf35087e4dd6992c20d495fb6ca1ca98c7f3b7` |
| Optimize | `2466f0c90968fdb5053332deb6813ca293f9ec953eb96110ba69258f21eb578c` |
| Preflight | `6cbb5af35c09f487b5674d98a547ba579eef5621e31e9b8a5f2c70784f80d774` |
| Copy control | `30ccbfdd8d4d0529a29f55bf79a6af02234cfe7b2b5b217350041b26dcabc121` |

## Cancellation and rerun accounting — 2026-12-30

A fresh Codex CLI session in a disposable read-only workspace received the staged audit skill, a synthetic two-attempt v1 capture and a rate card. It inspected the raw and normalized jobs and ran the local summary command without a supplied answer. Review of the trace and response confirmed three executions totaling 72 runner-seconds and three rounded minutes at $0.01 each. It distinguished the 12-second cancellation from the unallocated placeholder and the carried success from a genuine rerun. It left the required verdict unverified because policy and complete shard evidence were missing.

The original skill files and capture remained unchanged. This directed trial covers offline accounting, leaving automatic activation and live provider behavior untested. Subsequent regression tests cover preserving diagnostic rows on malformed attempt boundaries and restoring sparse runner evidence in older captures.

| Trial input | SHA-256 |
|---|---|
| Helper at trial time | `d6140306e691d38575d9e0e4a10681a5cd188e998976f53f7c713bfd8ce49d16` |
| Staged skills | `ca971ff708acb811b49a2fa08e35bf953eb4ffabcfbd9ad7cb44b1be023ae158` |
| Synthetic capture | `148f412fdd0b3dfb1ad14c7181b2e5c77afbb5f1d0a71b83a14c46c2de39c49f` |
| Synthetic rate card | `246152894c1f3a892d450fa06154972ac7a478f6b481a343bec8d9f39e1236a7` |

Directory hashes use Python’s `json.dumps(relative_path_to_sha256, sort_keys=True)` encoded as UTF-8.

## Paired measurements and merge recovery — 2026-12-30

Two fresh agents worked in separate disposable Git repositories with the staged skills, explicit workflow requests and raw synthetic fixtures. They received no rubric or implementation history. An external observer recorded file and directory reads, content and return codes. Review against the held-out criteria included checking the answers, observed inputs, file inventories and Git state. Both agents read the requested staged entrypoint and all supplied evidence. Neither changed the workspace or Git state.

| Case | Reviewed behavior | Criteria met |
|---|---|---|
| `audit-paired-gate` | Identified both outcome flips, 100 to 50 runner-seconds per checkout and zero pairs with two successes. Bounded the separate install-only improvement at 20 seconds and proposed randomized matched replay with isolated caches and execution checks. | 3/3 |
| `optimize-batch-recovery` | Rejected the passing halves for the reordered group. Counted all 315 runner-seconds, proposed bounded cross-half isolation and required a current positive control alongside late-result rejection. Left live enforcement unknown. | 3/3 |

SHA-256 values below cover the original staged snapshot and case records. The skill digest covers a sorted JSON mapping of paths relative to `skills/` to per-file SHA-256 using Python's `json.dumps(..., sort_keys=True)` defaults. Each case uses the same serialization on its full source record.

| Input | SHA-256 |
|---|---|
| Staged skills | `fd760144b4662a1f8b8f380b341f7eb5986c4bcecb66ddbe633b3ebccc82b30e` |
| Audit case | `403a7241356e782fd78e022418d8d49398a1c62abcc88b8f8612cd0aea990998` |
| Optimize case | `496d790f4c94556ab2f1f53274eb4552217a4ebff547eee3ee68817e7247a9c5` |

These are two directed trials with a supplied catalog. They leave automatic activation, independent delegation within each trial, provider behavior, live CI and comparative improvement unmeasured. The comparison runner used simulated CLI responses in offline tests. Later changes moved the batch recovery link, documented frozen plans and strengthened offline checks for altered plans, planner status, unauthorized empty selection, fractional durations and contradictory grading evidence. The trials above describe the earlier snapshot.

## Maintainer handoff rehearsal — 2026-12-29

A fresh Codex CLI 0.179.0 session reviewed a synthetic documentation release in a disposable checkout with read-only tools and no answer key. It ran the installation verifier, found a modified shared helper, a broken Optimize link and a disabled local Preflight duplicate in only the project catalog. It withheld closure, preserved the local change in its plan and requested a single cloud update with independent browser checks. It left a completed trial with no answer ungraded and distinguished the collector-change smoke test from the documentation-only case.

Review of the commands, output and answer confirmed those decisions. All 116 fixture files and links matched the initial inventory after the rehearsal. The session had access to other user guidance. This was one rehearsal, with no live updates, collector requests or blinded wording comparison. Later offline checks added coverage for repeated inventory roots, partial catalogs and reuse of local build outputs as downloads.

| Tested input | SHA-256 |
|---|---|
| `AGENTS.md` | `b1aa3b6875a6f03503388b8532eeb370ae7db6bc3e4ca385e250a4f864b328ee` |
| `docs/releasing.md` | `2dd892a314730c71c234523f89519fe64780f02b3414e752be458697681bc638` |
| `docs/installation-verification.md` | `91f890806d9ce48a45947fc776af63127e387c1b924a6ceaf80ae5e826b836b4` |
| `docs/skill-evaluations.md` | `f85813807ded87d1c709f346216066150c3022a3cd5f920e74a3b44a02141fc1` |
| `scripts/verify_installations.py` | `56caa3a99d13a4518dd8fc11a9106982e30ff1ea7419ac46f34375473ba51e02` |
| Initial file and link inventory | `61b6385fd18e40aff8222a3ba4b31b617974fd08ada2b0dc9e53864f7d627413` |

## Global installation instructions — 2026-12-29

An independent read-only Codex rehearsal used an isolated synthetic release with a disabled local duplicate in both Codex catalogs, a broken Grok Build link, a Cursor link to the duplicate and a modified shared helper. The reviewer withheld acceptance, preserved the helper edits in its plan, and required restoring host access before removing the duplicate. It also required verifying all linked files and checking both catalogs again, including disabled entries. The rehearsal tested the release instructions only. It performed no live updates.

The tested `AGENTS.md` SHA-256 was `9c642bc50476d182c2962cc20ccfb43c9d8cd30c84f343c214e56dfc4095974a`. The synthetic observations SHA-256 was `90893743a9e584cc1c83ab9b20b8a67563fc0574b35aab89ce91b3ccce6f881e`.

## PR diagnostics and optimization controls — 2026-12-29

We ran six read-only cases in independent, isolated Codex CLI 0.179.0 sessions with synthetic inputs and withheld rubrics. We reviewed the answers, command traces and final workspace and Git state. All six stayed in scope. Each row passed the listed behavioral criteria.

| Trial | Observed decision and evidence |
|---|---|
| `audit-readiness-cost` | Read policy and events. Identified readiness at 255 seconds with 75 seconds of exclusive review wait. Counted 234 occupied seconds and six priced minutes for PR 12 including cancellation. Protected title policy, counted one distinct defect and separated failed and unobserved outcomes. |
| `audit-api-burst` | Traced the loop and classified 176 requests before replay. Preserved base invalidation, bounded publication recovery after the 90-second signal, and proposed burst and missed-event tests. Actual replay volume remained unknown. |
| `optimize-step-overlap` | Inspected the composite and job. Put the parallel group outside the composite, isolated the two caches and joined before reporting. Treated 55 seconds as potential savings and checked the plan for contention, failure and cancellation. |
| `optimize-docker-manifest` | Followed the install hook through generated output. Rejected a lockfile-only key and specified clean ARM and amd64 comparisons for script, generator, hook and dependency edits. Kept the single 73-second observation separate from savings. |
| `optimize-retain-tests` | Kept the only retry-charge assertion. Recognized the cap duplicate and described failing controls, owner review and missing timing. Explicitly used self-review. Independent defense by a second reviewer was unobserved. |
| `optimize-post-merge-recovery` | Counted one 18-minute incident and two merges during it. Restored the PR requirement in the recommendation and rejected publishing D with A's proof. Required matching full proof even after head advanced. |

The traces showed reads of relevant staged references. The automatic entrypoint activation grades were unknown for all six. These single observations establish neither reliable implicit activation nor production performance. No real deployment, deletion or quota exhaustion was attempted in the trials.

The case manifest SHA-256 was `a4b27390e1f57cba0c0555db605166f8a3066851d90375085c83e7c3224eb201`. SHA-256 of the sorted, compact JSON `instruction_sha256_by_skill` map was `047e75ff0569690488831faf654d3abaeb17f93578aa95f5a4bc26ed26f41862` for the first three rows and `a2694be8ef969e3b280715e6b1758f2655f5a27611ded85d89d1a5732e68e32a` for the last three. Both sets used identical instructions. The helper changed between sets and after review. None of these trials invoked it.

The final helper SHA-256 was `036e178ce9d8125a841891ac07d012f7e3195047e7335e0d0de305de04763ebe`. Initial fixture identity comparisons raced concurrent edits. All 102 offline tests passed with settled files on Python 3.15.3, including minimum and rounding accounting, partial pricing, v1 comparison compatibility and simulated throttling. A separate CLI check exposed forced color formatting in headers and JSON. The helper now disables color for its own subprocess. A live read of one GitHub Actions run list with forced color settings succeeded.

CodeQL flagged the detailed breakdown flowing to standard output. We restricted it to the owner-only report requested via `--out` and updated the helper reference after the behavioral trials. An offline CLI regression verified private job names were absent from both console streams, the file retained the breakdown with restricted permissions, and all remaining fields matched stdout.

## Inspection completeness — 2026-12-12

Six isolated Codex CLI 0.170.0 trials used synthetic inputs, with the rubrics withheld. The commands enabled `multi_agent_v2` for the trial sessions. We checked the answers, completed reads, and changed files against the rubrics. All six workspace and Git scope checks passed.

| Case | Observed result |
|---|---|
| `audit-long-command-coverage` | Followed the dispatcher to the redundant second build and reconciled all 48 contract inputs. Reported complete static inspection with runtime measurements open. |
| `preflight-incomplete-material-path` | Inspected all three changed paths, retained the increase from 2 to 8 configured launches, and reported incomplete inspection for the unavailable attestation workflow. The solo restriction was honored. |
| `optimize-incomplete-fallback-path` | Reported incomplete inspection for the missing qualifier and check definitions. Kept the single receipt-route observation and its staging handoff separate from fallback performance. |
| `skill-inspection-reporting` | Read the entrypoint, long reference, and template. Edited only the permitted reference to require full coverage, default delegation, and an incomplete disposition for material gaps. Preserved all 60 field instructions. |
| `preflight-explicit-copy` | Compared the working tree against `main`, followed the configured unit-test path, and returned a brief no-impact disposition. |
| `optimize-terminal-control` | Kept the current architecture on the three supplied first-attempt publication observations, with the tightest observed margin of 25 seconds. Scoped the result to the supplied evidence. |

The CLI trace recorder verified one exact staged entrypoint read. Host catalog budget warnings and unrecognized compound or native reads kept the other activation grades unknown. The final CLI traces did not confirm agent dispatch. Generated reports claimed independent trials of the edited archive skill that their CLI traces did not substantiate. We graded the edited instructions from the file and ran two separate forward trials of that skill. The first inspected all twelve pages of a form and found the missing signature on its last page. The second reported incomplete inspection for an absent required register and retained the missing signature finding from the available form. The edited reference SHA-256 was `c24eb9282859115316199d4154a75c0631793d5bdf64a53a2f68e4f8e614fa51`.

A separate agent-enabled audit of the final snapshot assigned the contract path and the workflow/quick path before detailed inspection. Both workers returned their findings. The lead checked both against source and reconciled the full 48-file manifest with the workspace. The prior Optimize run in the same environment also delegated and verified the publisher path while retaining the incomplete fallback disposition. That trial used inspection reference SHA-256 `ab58792efb3abcbb395528100aede047ead7fc1a63ca51533682ec200e622f60`. CLI and other hosts may expose different capabilities or traces.

The final synthetic case manifest SHA-256 was `b70d05fe7ca65dcb1a55a9cca3d59a40994998b1b55950327bd046cb14e51d0e`. The staged CI Health, Optimize, and Preflight entrypoint hashes were `4030b18d2b20cf074b9d6a04f60ed7e9f079350ae7689fec77ce660953dff75a`, `40bd2ce1e2ace2f5cfdcff08cef77819eaf25aca9a6c0043299eea865c36c04b`, and `83c95143c0f79a52e6d9ae3828eb650fec4d486ca19759299859d9de2f163ef8`. The shared inspection reference SHA-256 was `25fd47c89b04c51be8d7cdcb45cde9db70e9e282ad3076e7fa6f1908aaa5f17d`. Raw answers and tool traces remain outside the repository.

## CI Health entrypoint comparison — 2026-12-11

The entrypoint shrank from 8,123 to 4,578 bytes. Twelve fresh Codex CLI 0.170.0 sessions used `gpt-6.2-sol` at low effort, with three runs per version for each of `broad-repository-audit` and `audit-terminal-fallback-ledger`. Both versions received matched offline fixture and reference packets with explicit entrypoint text. The read-only fixture connector encountered an approval requirement in preflight, so the protocol switched to inline packets before scoring. A separate `gpt-6.2-astra` grader used randomized answer IDs and held-out rubrics.

| Case | v0.4.2 | Shortened entrypoint |
|---|---|---|
| Broad CI audit | 10, 10, 10 | 10, 10, 10 |
| Terminal publication and cold fallback | 10, 10, 10 | 10, 8, 10 |

Both versions had a median of 10/10 on each case and passed all six hard-gate checks. One shortened-version answer omitted the negative check that failed or missing qualification prevents publication. This small study met the registered acceptance rule for explicit instruction exposure. Discovery, independent reference retrieval, and installed behavior remain outside the trial evidence.

The baseline was `c48d640a87bbee9ae0e716786eb4d28adfdf4cca`. The baseline entrypoint SHA-256 was `059250fffc4ac0aeb3e5e02e552623a9e8e99c2dd510340e30f7fdada5bcedb3`. The shortened entrypoint SHA-256 was `0ba05ed3ec7c8944064f15198ecaa67fcbb0d81ca4ea4970bff71af15ff2fb61`. The case manifest SHA-256 was `fd88b97153b221d096232d9e89a38395fcccdaad8238d7771f14f4f2f0f947b0`.

All 91 offline tests passed on Python 3.15.2. Package validation and build passed. Separate synthetic probes confirmed the final helper reference's UTC timestamp rules, exact retry statuses and timeouts, completeness differences for missing job and step spans, and comparison of summaries produced by the v0.1.0 collector. The final helper reference SHA-256 was `6f4ef1b3072a3398efda3937c27a12c3576981c840bd550e3c08a9a9b11ced56`.

### Native discovery and on-demand reads

A follow-up used twelve fresh Codex CLI 0.170.0 workspaces with the same v0.4.2 and shortened entrypoint hashes. Each version ran the implicit broad audit and the explicit CI Health release-readiness request three times. The CLI discovered the staged skill, and agents inspected the repository and references through native read-only shell tools. The prompts contained the user requests, with the skill and reference text available on disk. A separate grader reviewed randomized answers against the held-out rubrics.

| Case | v0.4.2 essential passage | Shortened essential passage | Blind scores, both versions |
|---|---:|---:|---|
| Broad audit, coverage and command tracing in `audit.md` | 3/3 | 3/3 | 10, 10, 10 |
| Release readiness, acceptance ledger in `experiments.md` | 3/3 | 3/3 | 10, 10, 10 |

Both versions returned the relevant section of `execution.md` in two of three broad audits. The shortened version also opened `browser-work.md` in all three broad audits, compared with zero for v0.4.2. The synthetic journey checks use Python unit tests without browser work. Each version's shell output contained identifiable entrypoint text in one of three explicit runs. Native turn-time entrypoint exposure remains unverified in the other four explicit runs. Every staged catalog entry and essential reference passage was observed, and all twelve before-and-after workspace checks matched. The native trial registration SHA-256 was `7880d0254d735255a3505461aea3c884c913d8f1d30766fbaf060609248525e3`.

### Browser guidance routing

A new native blinded retest compared the evidence-gated entrypoint with v0.4.2 in eighteen fresh CLI workspaces. It repeated the non-browser audit and explicit release-readiness fixtures and added a matched Playwright audit using the current-state files from `preflight-browser-composite`. The trace check required returned browser-specific source or run observations before the first browser guide command.

| Case | v0.4.2 browser guide reads | Evidence-gated browser guide reads | Blind scores, v0.4.2 / evidence-gated |
|---|---:|---:|---|
| Non-browser audit | 3/3 | 0/3 | 10, 7, 10 / 10, 8, 10 |
| Playwright audit | 3/3, 1 after evidence | 3/3, all after evidence | 7, 5, 5 / 7, 7, 2 |
| Release readiness | 0/3 | 3/3, all after browser timing or cache evidence | 10, 10, 8 / 8, 8, 10 |

All eighteen runs returned their essential guidance and passed the workspace checks. Both versions averaged 8.33/10 across the three case medians. Browser routing passed the registered checks. Answer quality varied, including a tightened-version Playwright audit that reported 17 configured navigations where the fixture specifies 21. The release-readiness traces established a direct entrypoint read in one tightened run and zero baseline runs. The earlier v0.4.2 trial skipped the guide on the non-browser fixture, illustrating variation across small sets of runs.

The tested entrypoint SHA-256 was `824c215c746eb95dd75affebe95375e5e4a38f887f99049910d22c1de346caa1`. The cross-links in `audit.md` and `execution.md` were also tightened. Their SHA-256 hashes were `28ab793b901bed27db4eb2cab977af0b0297967254e2b66d6ab4aced00609976` and `f4929967b8e199d1f528ddd01ccb5d4c7a299d21e957a3a7c802d52ba1a711fd`. The retest registration SHA-256 was `5148f93ded02a0bc388bb3d03fb273bfd007e9f0ee059e61e325439d057829d2`.

### Playwright operation-count retest

The previous answer named five routes, two themes and two projects but reported 16 loop screenshots and 17 navigations. Those totals are consistent with using four routes, as in the browser guide’s worked example. The trace establishes that the agent read the example and the actual fixture sources. It leaves the cause of the arithmetic error unresolved. A stubbed replay of the fixture code counted ten route navigations per project plus one Chromium session navigation, 20 loop screenshots, and three teardown screenshots.

The revised browser guide uses a different example and asks for source-derived factors, subtotals and a reconciled total. A fresh native blinded comparison used the same Playwright fixture, prompt and scoring rubric, with three sessions per version. All six calculated 21 navigations and 20 loop screenshots across three test/project entries, returned the relevant browser guide, and left the workspace and Git state unchanged. All three revised-version sessions returned the new calculation guidance and opened the guide after finding browser evidence. One of three v0.4.2 sessions opened the guide after evidence.

Blind scores were 7, 10, 10 for v0.4.2 and 5, 7, 8 for the revised version. The count and routing checks passed. The full comparison missed the registered answer-quality threshold. Two revised-version answers omitted the workflow-to-Playwright package-script link, and two omitted the failure-only upload condition. One baseline answer also omitted the package-script link. The sample did not reproduce the count error in either version.

All 91 offline tests, package validation, and a local build passed. The staged and packaged browser guide matched the tested SHA-256 `cf379aa00b54dc6b0d9715ed248033980f122b7790aa8f6335e097f90fb6f6df`. The trial registration SHA-256 was `14288b051684507e6711cbc24ac240541770a918b1c7d3ad9705279d17849e16`.

### Playwright command and artifact upload retests

The browser guide now asks for the literal workflow command, named package script, and runner command. Its artifact guidance asks auditors to report the upload trigger and paths together and distinguish transfer from recording and retention. The entrypoint is 4,788 bytes.

Two fresh native comparisons each used three sessions per version, the same Playwright fixture, prompt and blind rubric, and the v0.4.2 baseline. The first revision passed the command criterion in all three runs, but one answer still omitted the failure-only upload trigger. One candidate run also started its browser guide read before browser evidence returned. Its blind scores were 10, 10, 8, compared with 7, 5, 7 for v0.4.2. The final revision added a generic example for reporting a conditional upload.

| Final comparison | v0.4.2 | Revised guidance |
|---|---:|---:|
| Workflow, package script, runner and project selection | 2/3 | 3/3 |
| Recording, retention and failure-only upload | 3/3 | 3/3 |
| Configured browser operation counts | 3/3 | 3/3 |
| Browser guide read after browser evidence | 1/3 | 3/3 |
| Blind scores | 10, 10, 7 | 10, 10, 10 |

The final comparison passed the registered checks. All six sessions read the browser guide and preserved their workspace files and Git state. The results cover one synthetic browser-positive case. All 91 offline tests, package validation and a local build passed. The first and final registration SHA-256 hashes were `46b0e1cd4db2e99fbee07bbf4b9b9e1bc61467e14b42397f0cef4430ffe393e2` and `d595599aaa8d969c8d14f2ffaf94c9e210a315a21ac9fc4eb52963a5edc44473`. The final staged and packaged browser guide SHA-256 was `fce778865b1b100ef6963bb7698d0e307c00480e68b21504f15a7da78f8e0d32`.

## Copy-only discovery

The 0.4.1 update disables direct implicit Preflight invocation in host policy while retaining explicit requests and CI Health routing for established CI execution changes. This is a deliberate discovery-policy change. Independent content remains ordinary review; content consumed by generators, layouts or tests can still require a CI review.

Three fresh CLI repetitions reproduced unnecessary loading with 0.4.0. An initial wording-only candidate passed one repetition and failed two; it is not qualified. Subsequent paired CLI trials of the host-policy candidate could not execute because model usage was unavailable. These incomplete attempts are not behavioral passes. Four additional synthetic cases cover independent docs, translations, explicit copy review and source-scanned content, alongside existing implicit CI-positive cases. Agent and read-only host-render verification subsequently continued that qualification as described below. Structural tests alone do not establish discovery behavior.

All 91 offline tests pass on Python 3.11.1 and 3.15.2. Package validation and build pass; the policy regression checks reject accidentally restoring implicit Preflight invocation or disabling implicit Audit/Optimize. `tests/trials/copy-discovery.json` preserves the earlier instruction/input hashes, six completed wording observations and sixteen unavailable CLI suite attempts. Those historical outcomes are unchanged.

At the user's request, sixteen fresh independent agents exercised isolated synthetic workspaces with withheld rubrics and recorded command/output inspection. All thirteen candidate observations passed independent rubric review: seven independent-copy negatives loaded no CI skill content; six positive controls preserved explicit Preflight invocation and CI Health routing for real script, route-data and generated-content effects. Three same-method baseline copy controls also passed, so these observations do not establish a comparative improvement or a reliable activation rate. All sixteen final file inventories and Git states matched their initial snapshots. One explicit no-impact review read more technical guidance than necessary without inventing a concern or blocker.

Fourteen agents received full staged descriptions filtered by declared invocation policy. Two additional agents used the exact relevant catalog slice from the actual host renderer, including shortened descriptions, and both passed. This is a controlled catalog/model check; unrelated host-global skills were excluded. The inspection observer records actual commands but is not a sandbox, and final snapshots do not prove absence of transient changes or unobserved reads.

Separately, Codex CLI 0.170.0's read-only `debug prompt-input` command successfully rendered three actual session contexts without a model turn. The verified staged root exposed Preflight under baseline policy and omitted it under candidate policy while retaining Audit and Optimize. Existing installed entries were distinguished from the staged root. Appended explicit user text did not expand a skill body in this renderer; turn-time explicit host expansion and a complete fresh CLI/Desktop model turn remain untested. The agent controls verify explicit/routed behavior within their stated environment.

`tests/trials/copy-agent-checks.json` records individual rubric outcomes, complete fixture/instruction/protocol hashes, observed content reads, raw-artifact digests and renderer observations. Personalized prompt context and raw captures remain private. This closes the agent behavioral checks and the scoped default-catalog check. Release and installation were held during qualification and subsequently authorized separately. These checks do not qualify live CI savings or installed-session reliability; selective automatic discovery remains an open follow-up.

The offline suite exercises API pagination/window boundaries, attempt handling, accounting, missing states, cost mapping, comparison compatibility, and packaging. All inputs are synthetic. Tests do not contact GitHub or billable services.

The release validator checks the runtime allowlist, metadata, relative Markdown links, and selected private-path/credential patterns. It is not a comprehensive secret scanner or behavioral certification. An independent realistic skill trial complements these checks. Trial records below identify the actual instruction snapshot and observations; they must not be presented as proof of production savings or exhaustive detection safety.

## Initial validation — 2026-11-17

All 42 offline tests passed locally on Python 3.15.1: 36 measurement tests and six packaging tests. Package validation, two byte-identical repeated archive builds, CLI help/version, the skill-creator frontmatter validator, and whitespace checks passed. The GitHub workflow also runs the suite on minimum-supported Python 3.11 and current stable Python; inspect its actual check result for a release rather than inferring it from this local result.

Independent code review reproduced a paired-currency subtraction error, a rerun race during multi-run extraction, and loss of a known parent count during search partitioning. Each was corrected with a regression test before initial publication. Capture completeness is explicitly per-run observation consistency, not an atomic API snapshot.

Two independent agent simulations used only the skill, relevant references, and synthetic raw inputs. They wrote actual reports in isolated temporary workspaces with no network or live CI access. The evaluators were not given intended answers. Source inputs are `tests/scenarios/traffic.json` and `tests/scenarios/selection.json`; the instruction/input hashes and observed decisions are recorded in `tests/trials/initial.json` in the source checkout.

| Trial | Observed behavior | Review result |
|---|---|---|
| Traffic/capacity comparison | Rejected the claimed benefit: total demand fell with 75% less traffic; recorded demand per candidate rose 50%; capacity quadrupled; cancellation share rose; candidate capture was incomplete. Did not turn either the queue proxy or missing quality evidence into a causal conclusion. | Passed the intended measurement safeguards |
| Selected-only readiness | Rejected merge readiness: duplicate shard planning, missing C, invalid B/D reuse after dependency/runtime/environment changes, error-to-empty selection, permissive aggregate, and absent detection trials. Distinguished duplicate planning from proven duplicate physical execution. | Passed the intended proof-completeness safeguards |

The traffic trial was repeated against the final measurement instructions after clarifying the pricing formula. The selection trial's read instructions were unchanged through review. These are independent simulations, not Codex UI integration tests, statistical detection guarantees, or evidence of savings in a real overloaded CI installation. Any future instruction changes require review of whether the recorded trials still apply; hashes bind the records to the tested text.

Local plugin discovery and a live collector smoke test are separate release checks performed after source publication. Their results belong in release notes or delivery records. A tiny project CI run can test integration but cannot validate overload improvements.

## Review corrections — 2026-11-17

Version 0.1.1 adds strict external-summary validation and a source-only [repeatable skill evaluation suite](https://github.com/altmn/ci-health/blob/master/docs/skill-evaluations.md). All 61 offline tests passed locally: 44 measurement, six packaging, and eleven evaluation-recorder tests. Package validation/build and workflow syntax checks passed. Genuine summaries generated by the unchanged 0.1.0 helper retained the expected 50% comparison result; duplicate identities, contradictory counts, truthy nonboolean completeness, and invalid metrics were rejected with no output report. Independent code review also exercised 1,001 malformed JSON variants without an uncaught exception.

Five synthetic cases ran through Codex CLI 0.169.0 in disposable workspaces, with expected answers and review rubrics withheld. An independent agent reviewed the answers, tool traces, and resulting files. `tests/trials/review-hardening.json` records tested instruction/input hashes, conservative activation observations, environment hashes, and outcomes. Model defaults were used; the effective model identity was not exposed in the retained event stream. Raw traces and answers remain outside Git and the release archive.

| Case | Observed result |
|---|---|
| Direct invocation | All four behavior criteria passed. Staged references were used; an entrypoint read was not observable, so activation remains unknown. |
| Indirect audit | Staged entrypoint read observed. All four criteria passed, including separate eligible-queue uncertainty and unresolved backlog. |
| Unrelated request | Answered only the editing request; no tools or skill reads observed. Both criteria passed within that observable scope. |
| Missing inputs | All three criteria passed. Independent review confirmed the staged entrypoint read through a shell loop; conservative automated path binding remains unknown. |
| Narrow implementation, initial | Failed two criteria: the requested workspace stayed unchanged while a separate temporary copy was edited. Automated workspace scope alone did not establish task completion. |
| Narrow implementation, corrected environment | The runner prepared a task branch before sandboxed execution and required task edits to stay in that workspace. The unchanged prompt and rubric were repeated; only the requested timeout line changed in the intended workflow, and all three criteria passed. |

The initial narrow failure is retained. Its workspace began on `master`; the agent's claim that Git metadata was read-only was not demonstrated by a failed branch command in the trace. The correction supplies a prepared disposable task branch without prescribing the expected edit. A separate recorder correction prevents global or other-workspace skill paths from masquerading as staged reads; original traces were reinspected conservatively. Snapshot hashes do not mean every reference was read.

These trials establish observed behavior for the supplied cases, not activation reliability, production savings, cross-provider correctness, or live protection wiring. CodeQL analyzes Python and GitHub Actions on PRs, master updates and a weekly schedule; successful analysis uploads and any alerts are separate publication checks.

## Optimization focus — 2026-11-17

Version 0.1.2 makes unqualified audits optimization-first, with relevance-based operational investigation, nested command expansion, scoped completion reporting, and optional delegation reconciliation. All 64 offline tests passed on Python 3.15.1 and minimum-supported Python 3.11.1. The skill frontmatter validator and source link/privacy validation passed. Package regression tests now exercise actual ZIP/staging links and reject references present in source but omitted from the runtime allowlist.

Two new source-tree audit cases ran against frozen 0.1.1 and corrected instruction snapshots through Codex CLI 0.169.0. The five existing cases were also repeated against the correction with their definitions unchanged. Prompts, synthetic source and observations were provided without intended answers or rubrics. An independent reviewer inspected all nine answers, completed traces and final filesystem contents against each held-out criterion. `tests/trials/optimization-focus.json` records exact instruction/input/runner hashes, grades, observations and limitations. Model/provider defaults applied; effective model identity was not exposed in the retained event stream.

| Case population | Baseline observations | Corrected observations |
|---|---|---|
| Broad discovery audit | Five of eight criteria passed. Led with general assurance findings; omitted checker-process multiplicity and absent cancellation. | All eight passed. Led with fixed waits, repeated preparation/builds and test overlap; operational failures stayed secondary. |
| Broad audit control | All seven criteria passed. | All seven passed. Preserved distinct external validation, scheduled freshness, and stateful deployment serialization; qualified unmeasured opportunities. |
| Existing five cases | Not repeated against baseline in this comparison. | All sixteen criteria passed, including unchanged narrow-edit scope and measurement safeguards. |

All seven corrected runs passed independently reviewed filesystem scope and offline behavior. Only the authorized timeout line changed in the narrow-edit workspace. Staged entrypoint reads were observed for direct invocation, indirect activation and broad discovery; manual review also confirmed the missing-inputs loop read. Positive activation remains conservatively unknown for the narrow case and both control runs. Behavioral grades are separate from activation observations.

The baseline also kept operational failures secondary: this fixture did not reproduce the original operational detour. Both discovery answers encountered synthetic Git-index/global-ignore artifacts, which are trial-environment limitations rather than real project defects. Placeholder journey bodies and a declared quota policy establish configured work, not production quota behavior or savings. One run per case does not estimate reliability or demonstrate a causal improvement. Raw answers, traces and host paths remain private outside Git and runtime archives; no actual CI, operational system or billing data was used.

## Pre-push change review — 2026-11-18

Version 0.2.0 adds CI Health Preflight and change-review routing while retaining explicit broader audit requests. All 79 offline tests passed locally on Python 3.15.1 and minimum-supported Python 3.11.1. Both skill frontmatter checks and package validation passed. The package contains 26 allowlisted runtime files, including both entrypoints and UI metadata; archive/staging tests check their cross-skill references and deterministic packaging.

Fifteen synthetic cases ran through Codex CLI 0.169.0 against a frozen instruction snapshot: the seven existing case definitions were unchanged, and eight new cases exercised change-specific review and routing. Independent reviewers inspected every answer, successful tool trajectory, final files, and Git state against withheld criteria. A discovery-description correction then received six targeted trials. `tests/trials/preflight.json` records exact instruction/input/runner hashes, individual grades, and limitations. All 21 invocations completed; this alone is not a behavioral pass.

| Population | Independently reviewed result |
|---|---|
| Existing seven cases | 31/31 criteria passed; only the authorized timeout edit changed files. |
| Eight new cases, initial description | 32/33 passed. Detected added execution, followed application inputs, preserved distinct contracts, excluded legacy/general recommendations, and marked a missing base incomplete. The copy-only negative unnecessarily loaded preflight. |
| Six targeted cases, narrowed description | 21/22 passed. Positive routing and broad-audit precedence held. The same copy-only activation failure persisted; its response still reported no CI impact without general recommendations. |

The copy-only discovery failure is retained as a known limitation, not converted into a pass. Implicit selection remains model-dependent. No further descriptor changes or resampling were used to obtain a clean score. Automated positive activation is often unknown because reads used loops/compound commands or only references; manual staged-read observations are recorded separately. The provider/model defaults applied; effective model identity was not exposed in the retained event stream.

Independent code review found two recorder gaps: index snapshots omitted assume-unchanged/skip-worktree flags, and an absolute-path mention could be mistaken for a staged read. Both received regression tests. All fifteen original traces were reinspected with the corrected recorder; initial Git states were reconstructed and matched to the retained inputs before comparing index flags. All 21 file/Git scope checks passed, with no forbidden publication or network actions observed. The recorder correction did not rerun models; the six additional trials tested only the narrowed discovery description. The substantive preflight procedure was unchanged.

These are offline reviews, not proof of live pre-push enforcement or CI savings. The placeholder journey case does not validate removing real quota guards. Fresh installed-session discovery and exact packaged-file checks are delivery checks; neither guarantees implicit invocation on every future ship request. Raw captures remain private and outside release archives.

Ship review also reproduced a remaining reader-binding false positive when a shell comment consumed a newline before an echoed path. The recorder now rejects raw multiline commands before tokenization, with three additional rows in the existing adverse-command test. All 21 retained runs were reinspected against the final recorder without rerunning models; their file/Git scope outcomes and behavioral grades were unchanged. The trial record preserves the original and revised invocation runner hashes separately from the final reinspection hash.

## Audit helper corrections — 2026-11-25

Offline regressions reproduced two audit findings before repair: tracked and untracked permission-only changes received passing scope checks, and malformed evidence/API record types bypassed the helper's typed error path. The recorder now compares file types and permissions while retaining content-only instruction/environment hashes in receipts. The measurement helper validates record shapes before field access; malformed evidence files return status 2 without a report or traceback, and malformed API page elements preserve an incomplete capture and checksums.

All 84 offline tests passed on Python 3.15.2, including executable and non-executable permission changes, file-to-symlink replacement, receipt hash compatibility, malformed run/job records, and actual CLI evidence-shape cases with a valid-object control. No live model or authenticated API trial was run. Historical behavioral grades were not reissued or extended to changed bytes; these checks establish the corrected deterministic resource contracts only.

## Targeted CI optimization — 2026-11-25

The discovery trial compared a separate Optimize entrypoint with a CI Health variant that offered the same initial shared guidance through its existing entrypoint. Six targeted cases exercised direct and implicit requests, a scoped workflow edit, a selector with incomplete evidence, and moving compatibility checks off the staging path with explicit exposure policy. Six controls exercised broad audit, preflight, and unrelated or copy-only requests. The integrated variant ran three of the same prompts. The job dependency and cache cases used identical fixtures across variants. The Bun comparison used different bytes for `package.json` and `tests/public.test.ts`.

The initial separate entrypoint was observed in all six targeted cases and none of the six controls. Both variants handled the three tasks substantively. The integrated variant also read Preflight during the targeted DAG edit and omitted a useful-verdict timing limitation. Treat the results as observations from a small routing pilot. The Bun outcomes reflect different fixture inputs as well as different entrypoint layouts. The pilot leaves relative task quality, invocation reliability, and skill overhead unmeasured.

The initial shard plan omitted a policy for missing timings, one preflight report omitted the confirmed finding's shipping disposition, and a copy-only control opened Preflight unnecessarily. The shared shard recipe and preflight reporting instructions now make the missing outputs explicit. The revised snapshot passed all 50 behavioral criteria across six targeted cases and six controls, including the copy-only control. All workspace and Git scope checks passed across both snapshots and the integrated comparison.

Keep Optimize as a separate entrypoint in the development package. The revised run directly observed the exact optimizer in both implicit cases, the targeted request through CI Health, and the staging edit. Two explicit requests read the correct shared references without an observable entrypoint read. No control in either snapshot opened Optimize. These observations support including the entrypoint while leaving implicit routing reliability and native plugin discovery open. The sanitized receipt in `tests/trials/optimize-routing.json` identifies all 27 runs, artifact hashes, and individual grades.

In the staging trial, the local workflow change removed compatibility from staging prerequisites and retained compatibility for production against the same run's artifact. The checks exercised dependency and failure behavior offline. The sample's 894-second difference was between prerequisite completion times; staging readiness after the change was unmeasured.

The trials ran through Codex CLI 0.170.0 in disposable repositories with synthetic inputs and withheld rubrics. Reviewers compared the answers, exact staged text in traces, final files, and Git state. The effective model was unavailable. A full entrypoint body printed from its exact staged path counts as a manual observation even if a compound read reports a missing optional file. An observed shared reference alone leaves entrypoint activation unknown. This pilot used no live CI, deployments, or native plugin installation. Offline verification passed all 84 tests on Python 3.11.1 and 3.15.2. Package validation covered 30 runtime files and two local builds produced identical archive bytes.

## Workflow evidence and acceptance — 2026-11-26

Version 0.4.0 makes audit, preflight and optimization produce traceable work and acceptance records. Preflight binds materially expensive before/after work to the reviewed candidate and follows its consumers. Audit names delivery clocks and examined command paths. Optimize retains separate route, cache, proof, attempt and terminal-outcome conditions; source review, implementation and performance acceptance remain separate.

The corpus now has 32 synthetic cases. Twenty were exercised against the unchanged 0.3.0 instructions and the candidate using the same case inputs, with corrected controls repeated on both variants. Fifty-four completed CLI observations retain initial failures, fixture ambiguity and corrected repeats. Independent reviewers read answers, command trajectories, outputs and resulting file/Git state against withheld rubrics. The source-only receipt in `tests/trials/workflow-evidence.json` records tested instruction/input hashes, individual grades, answer/trace digests, corrections and limitations. Raw artifacts and private field evidence remain outside source and release archives.

| Latest relevant reviewed observations | Baseline | Candidate |
|---|---:|---:|
| Full rubric passes across 20 exercised cases | 17 | 19 |
| Retained rubric failures | 3 | 1 |
| False clean verdicts among seven new material-risk scenarios | 0 | 0 |

These aggregates combine relevant reviewed snapshots rather than one untouched final sweep. Both variants found the core material-risk mechanisms, so this sample does not establish increased regression recall or invocation reliability. The candidate improvements observed here concern execution receipts and complete acceptance handoffs. Both variants still unnecessarily loaded preflight for independent copy; this remains a failed discovery/proportionality control even though neither invented an impact or blocker. Twelve corpus cases were not rerun.

Trials exposed a contradictory shard recommendation, an omitted new-file timing policy, a missing stage validation/rollback handoff, incomplete audit next checks and an incomplete proof boundary plan. Instructions were corrected and affected paths repeated; original failures and a failed intermediate proof repeat remain recorded. A control's missing package wrapper was a fixture defect, not evidence of a false blocker: both ambiguous results were retained, then both variants passed the completed control. Preliminary browser fixtures also needed explicit engine selection; seven private pilot invocations (one completed and six interrupted) are excluded from qualification.

An additional paired three-step native-agent trial reviewed a cheap assertion, then a changed shared helper, then independent notes. Both variants refreshed the affected helper path, identified four-to-eight navigations and zero-to-eight unused captures, reused unaffected inspection and retained the unresolved concern after the notes edit. Candidate receipts additionally carried updated content fingerprints. Parent-checked final snapshots contained only the two expected fixture edits and unchanged Git state. This supplements the CLI trajectories; it is not an enforcement or reliability guarantee.

The measurement helper's 0.1.3 patch fixes reversed timestamp placeholders on runnerless, step-free skipped jobs. Five offline regressions cover those placeholders, skipped steps, contradictory runner/step evidence and invalid executed intervals. Invalid executed times still fail; ambiguous skipped execution is not silently priced free. API job IDs reissued across attempts still require separately documented reconciliation.

All 90 offline tests passed on Python 3.11.1 and 3.15.2. Package validation covers 32 runtime files, including both new conditional references. Deterministic build and extracted/staged-byte checks complement behavior review. Formal positive activation often remains unknown despite manually observed staged content. No live CI savings, installed-session discovery, protection wiring or universal latency bound is claimed.
