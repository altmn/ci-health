# GitHub measurement helper: CLI, schemas and limits

The bundled `scripts/ci_health.py` uses Python 3.11+ standard library modules. Collection also needs an installed, already authenticated GitHub CLI (`gh`) and Git (`git`, used only to verify external output locations). It does not install software, sign in, request credentials, change workflows, rerun jobs, or download logs/artifacts. Its network operations are explicit GitHub API GETs through `gh`.

The helper measures **original workflow runs created in a UTC interval, with all attempts observed during capture**. This is a run-created cohort, not a complete activity/billing window or a per-candidate ledger. Multiple workflow runs can belong to one revision. A rerun of an older run is outside this cohort even if its execution occurs during the interval.

## Commands

Replace the helper path, repository and dates. Every `--out` must be a new absolute path outside all Git repositories, including ignored directories. All outputs must also be outside existing capture directories; nesting another capture/report would change their immutable file inventory. The helper refuses overwrites. Use one capture directory per collection and one new filename per report.

```bash
CI_HELPER='/absolute/path/to/ci-health/scripts/ci_health.py'

python3 "$CI_HELPER" collect \
  --repo OWNER/REPO \
  --start 2026-01-01T00:00:00Z \
  --end 2026-01-08T00:00:00Z \
  --out /absolute/private-evidence/baseline-capture

python3 "$CI_HELPER" summarize \
  /absolute/private-evidence/baseline-capture \
  --rates /absolute/private-evidence/rates.json \
  --evidence /absolute/private-evidence/baseline-evidence.json \
  --out /absolute/private-evidence/baseline-summary.json

python3 "$CI_HELPER" summarize \
  /absolute/private-evidence/candidate-capture \
  --rates /absolute/private-evidence/rates.json \
  --evidence /absolute/private-evidence/candidate-evidence.json \
  --out /absolute/private-evidence/candidate-summary.json

python3 "$CI_HELPER" compare \
  /absolute/private-evidence/baseline-summary.json \
  /absolute/private-evidence/candidate-summary.json \
  --out /absolute/private-evidence/comparison.json
```

`--rates` and `--evidence` are optional; without them, cost and workload equivalence remain unknown. `summarize` and `compare` default to JSON on stdout. If redirecting stdout yourself, you are responsible for choosing an external destination; prefer `--out` to enforce the policy.

`collect` also accepts `--host` (default `github.com`) and `--api-version` (default `2026-03-10`). Use an API version supported by the target deployment. Authentication remains with `gh`; private repository collection needs Actions read access. Billing permissions are not used because this helper does not collect billing exports.

Use whole-second ISO 8601 timestamps with an explicit zero UTC offset, such as `2026-01-01T00:00:00Z` or `2026-01-01T00:00:00+00:00`. The parser checks the offset and fractional-second value. Collection requires `start < end <= now` and rejects invalid windows before network access or file creation. The cohort is `[start,end)`. The GitHub search uses `start..end-minus-one-second` for its inclusive query and checks returned records against the requested interval.

Exit status is `0` for a successful command and `2` for invalid inputs, failed/incomplete collection, or incomplete summarization. An incomplete capture remains available for diagnosis. `compare` requires complete input summaries. A successful comparison can still contain unsupported metrics or confounding flags; inspect the report, not only its exit status.

## Collection and immutability

1. Read run searches in UTC partitions. At `total_count >= 1000`, recursively split the partition. Reconcile child unique counts against the known parent count/lower bound; underflow (for example, deletion during extraction) is incomplete. A capped one-second partition aborts with an incomplete result.
2. Read every page and compare record/unique-ID counts with the API count. Changed counts, duplicate IDs, invalid identities, missing pages and HTTP failures are errors, not empty data.
3. For each run, read attempts `1..run_attempt` and every page of each attempt's jobs. Preserve every raw job ID. Reconcile repeated IDs and verified copies of earlier successes before calculating demand.
4. After reading **all** runs' attempts and jobs, recheck each run's attempt number, status, conclusion and `updated_at`. A changed record, nonterminal work, or a missing interval for an executed job makes the capture incomplete. A missing step timestamp leaves that step's duration unknown. Each recheck has its own observation cutoff, so a rerun after that cutoff requires a new capture.
5. Write exclusive raw files, normalized data, a capture manifest and SHA-256 checksums. No existing capture is amended. Summarization verifies the complete file/checksum set, declared counts, cohort bounds, unique identities, job-to-attempt references and terminal completeness.

The helper uses [`gh api --include`](https://cli.github.com/manual/gh_api) to read status and retry headers in memory. Only successful JSON bodies enter the raw capture. Each GET has at most four attempts with a 90-second subprocess timeout per attempt. The whole collection shares a 300-second sleep budget. If a required delay exceeds the remaining budget, collection stops incomplete without shortening the wait and retrying early. Collect again later into a new directory.

- For HTTP 429 or a rate-limited 403, honor `Retry-After` and wait past `X-RateLimit-Reset` when `X-RateLimit-Remaining` is zero. Use the later deadline if both apply. Without a usable deadline, start at one minute and double on repeated failures, within budget. A successful response that exhausts the quota delays the next GET. [GitHub rate limit guidance](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api#handle-rate-limit-errors-appropriately)
- Subprocess timeouts and HTTP 500, 502, 503 and 504 use 1-, 2- and 4-second backoff, extended for server deadlines. Other API failures, including ordinary permission errors, stop collection.

```text
capture-directory/
  capture.json
  normalized.json
  raw/
    000001.json
    000002.json
    ...
  checksums.sha256
```

The helper does not overwrite these files; it does not make them filesystem-immutable or cryptographically authenticate GitHub. Checksums detect accidental modification, not a person who edits both data and checksums. Capture directories are created with private permissions and JSON files with mode `0600`; existing parent-directory/access policies still apply. Raw responses can contain private repository names, PR metadata, actor names and runner identifiers. Do not publish them with the skill or attach them to public issues without reviewing/redacting them.

## Capture schema

`capture.json` uses `ci-health.capture/v1`:

| Field | Meaning |
|---|---|
| `collector_version` | Helper release version, currently `0.3.1` |
| `definitions` | Metric contract; `run-created-cohort-demand/v1` |
| `cohort` | `run-created-half-open-all-observed-attempts` |
| `repository`, `host`, `api_version` | Explicit API target and version |
| `start_inclusive`, `end_exclusive` | Original run creation boundaries |
| `capture_started_at`, `capture_finished_at` | Local retrieval bookkeeping, not workflow clocks or an atomic as-of snapshot |
| `run_rechecks` | Per-run final observation timestamp and observed attempt/status/conclusion/update fields |
| `complete` | Required reads were internally consistent and observed work terminal at each run's final recheck |
| `issues` | Codes/details for incomplete collection |
| `counts` | Runs, attempts, deduplicated physical jobs and raw responses |

`normalized.json` contains `runs`, `attempts`, and `jobs`. Runs and attempt records retain their API metadata. Jobs retain ID/run/name/status/conclusion, execution timestamps, labels, runner identifiers, head SHA, steps and observed attempt membership. The raw envelope separately preserves request endpoint/query, observation time and original JSON body. No authorization headers or token values are deliberately captured.

Release versions describe the code release; schema/definition versions describe data compatibility. Compatible helper patch releases can share these schema versions. A change to cohort/metric meaning requires a new definitions version; comparison rejects mismatches.

### Partial reruns

A successful execution can reappear under a different ID. The normalized row keeps its original ID, lists later IDs in `reissued_ids` and records all attempts in `observed_in_attempts`. Check raw responses for the exact ID in each attempt. The match requires the same run, revision, job name, labels, runner ID and name, interval and complete step records with timed work. GitHub can clear the runner group on a copy. The execution must start within the original attempt and finish before every later attempt starts. Ambiguous matches and actual reruns stay separate.

Re-summarize complete older v1 captures before comparing them. The loader reconciles them in memory and consults raw cancellation records when older collectors filled missing runner fields with null. Existing summaries cannot recover this evidence. Repeat an incomplete collection into a new directory.

## Summary semantics

The report uses `ci-health.summary/v1` and retains capture provenance, counts, issues, window, cost basis and one `run_rows` entry per original run. When a capture is incomplete, observed counts and known seconds remain useful diagnostics, but complete total demand and per-run totals are null. The entire incomplete capture is treated conservatively; no partial per-run total is advertised as complete.

- `runner_seconds`: sum of valid physical job `completed_at − started_at` across all observed attempts and outcomes. A carried-forward success is counted once. This is execution demand, not workflow elapsed time or eligible queue delay.
- Cancelled jobs contribute their observed consumed seconds. Their duration is censored relative to natural completion and appears in its own outcome distribution.
- Runnerless, step-free skipped jobs are not executed jobs, even when the API supplies reversed placeholder timestamps. They have no duration observation. Their execution cost is zero because they did not execute; this does not invent a zero timing observation. Requested runner labels alone do not establish allocation. A skipped row containing assigned-runner or step evidence is rejected as ambiguous, rather than priced free.
- A completed cancellation with explicit empty runner identity (`runner_id` null or 0 and `runner_name` null or empty) and `steps: []` is an unexecuted placeholder. Keep its outcome and original timestamps. Exclude it from execution, duration and billing even when the timestamps are missing or reversed. Omitted runner fields alone cannot prove nonexecution.
- A missing start or end on an executed job leaves its duration unknown and makes the capture incomplete. With both timestamps present on an executed job or step, a parsing error or reversed interval raises a validation error. Failed, timed-out, cancelled and successful durations have separate distributions.
- Step outcome counts include steps without timing samples. A skipped step or a step with a missing start or end contributes no duration to its outcome distribution. Use job intervals for runner demand. Step intervals can omit overhead or overlap.
- Distributions include `n`, mean, min/max and nearest-rank p50/p95 (`sorted_values[ceil(p*n)-1]`). Empty distributions have null statistics. Small N does not establish stable tail behavior.
- `executed_jobs` counts jobs with an execution start after excluding placeholders. The v1 `physical_jobs` inventory includes placeholders. Test retries inside a job require separate test evidence.
- Per-run demand includes all attempts, so it answers cost/service per original workflow run, not per PR, tested revision or valid verdict. Obtain candidate mappings manually before reporting those other denominators.

The helper does not infer exact eligible queue, required-verdict, approval wait, retry admission, actual checked-out tree or billing timings from REST. In particular, `created_at`, `run_started_at`, and `updated_at` are not interchangeable clocks. Use separate event/provider/test evidence and the skill's measurement templates for these questions.

## Explicit rate-card schema

There are no default runner prices. Example inputs below are **invented**, not vendor rates:

```json
{
  "schema": "ci-health.rates/v1",
  "currency": "USD",
  "effective_date": "2026-01-01",
  "rates": [
    {
      "id": "example-linux",
      "labels_all": ["ubuntu-latest"],
      "labels_none": ["self-hosted"],
      "per_minute": "0.01",
      "quantum_seconds": 60,
      "minimum_seconds": 0
    }
  ]
}
```

Every entry needs a unique ID, a nonempty `labels_all`, a nonnegative per-minute price, a positive billing quantum, and an optional nonnegative minimum (default zero). Labels match exactly and case-sensitively. All `labels_all` must occur and no `labels_none` may occur. **Exactly one entry must match.** Overlapping entries are ambiguous, not priority ordered; unmatched/ambiguous jobs have unknown cost. Runner labels can be insufficient to identify a real billing SKU; leave that cost unknown until there is adequate mapping evidence.

The estimate's contract is:

```text
billable_seconds = ceil(max(observed_job_seconds, minimum_seconds)
                        / quantum_seconds) * quantum_seconds
estimated_job_cost = billable_seconds / 60 * per_minute
```

Thus the minimum is applied before rounding to the quantum. Pricing uses decimal arithmetic per job and JSON numeric totals. Estimates do not include storage, transfer, idle infrastructure, discounts, allowances, taxes, operations or different provider-meter boundaries. Record these separately. A provider with incompatible minimum/rounding semantics needs a separate estimator; do not force it into this schema.

`effective_date` documents the supplied rate-card snapshot. It does not automatically select historical prices by job date. Applying one card to both periods is an explicit constant-rate valuation. Using different cards is allowed but flagged as a combination of usage and price changes. Different currencies are never subtracted; no FX conversion is performed. `known_estimated_cost` is only the priced subset; `total_estimated_cost` is null if any executed job is unpriced or the capture is incomplete.

### Billing overhead

Use `summarize --rates CARD --out FILE` to include `cost.billing_overhead.overall` and `cost.billing_overhead.by_job_family` in an owner-only file. Without rates the file records null for `billing_overhead`. Standard output retains the earlier v1 format and omits this breakdown to keep job names out of logs. Treat both formats as private. Comparison uses the same per-run metrics as before.

Families group executed jobs by exact workflow path, event and displayed job name, in descending order of observed overhead cost. Missing labels remain null. Check matrix identity, renames and actual work before interpreting a group as one logical check. Treat names as private. Each breakdown reports `priced_jobs`, `unknown_cost_jobs` and `complete`. An incomplete capture or any unpriced job in the group makes its breakdown partial.

`priced_subset` is null if no job could be priced. Otherwise it reports `runner_seconds`, `estimated_billable_seconds`, `estimated_cost` and the following estimates summed over priced jobs only.

| Fields | Meaning |
|---|---|
| `minimum_seconds`, `minimum_cost` | Extra seconds and cost from applying the minimum to each job |
| `rounding_seconds`, `rounding_cost` | Further uplift to the next billing quantum |
| `overhead_seconds`, `overhead_cost` | Sum of the two increments |
| `overhead_share_of_cost` | Fraction of the priced subset's estimated cost due to both increments, null for zero cost |

For four 15-second jobs at the example rate above, 60 runner-seconds become 240 billable seconds. Rounding contributes $0.03 of the $0.04 estimate. Verify provider metering, concurrency and isolation before proposing consolidation. The overhead alone cannot establish achievable savings.

## Optional workload and pairing evidence

Evidence is supplied by the investigator, not inferred from PR titles or branch names:

```json
{
  "schema": "ci-health.evidence/v1",
  "runs": {
    "123456789": {
      "workload_label": "leaf-change-warm-linux",
      "pair_key": "replay-case-17",
      "tested_sha": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "test_manifest_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
    }
  }
}
```

Each field is optional for ordinary summarization. Run IDs outside the capture are rejected. Hashes must be full hexadecimal hashes (40/64 characters for the tested Git SHA, 64 for a SHA-256 manifest). `tested_sha` should come from the actual checkout; `test_manifest_sha256` should identify a canonical inventory of test/project/runtime/platform inputs. Pair labels are investigator declarations, not proof that hidden dependencies, environment or quality were equivalent.

Use `compare --paired` for controlled replay. Each stratum requires identical unique pair-key sets and matching nonempty tested SHA and test-manifest hash per pair. Review three outputs together.

| Field | Interpretation |
|---|---|
| `paired_outcomes` | Counts of each before → after transition, overall and by stratum. Missing conclusions appear as `unknown`. Changes can cancel out in the marginal outcome totals. |
| `paired_differences` | Candidate minus baseline demand for every matched pair, including adverse outcomes and all attempts. |
| `successful_pairs` | Included and excluded counts plus `differences` for pairs with final workflow success and at least one observed job execution on both sides. A subset may omit entire strata. |

For each metric, `supported` means all expected pairs in that view have comparable values. Check `n`, `expected_pairs` and `missing_pairs`. Partial delta distributions describe only observed pairs. The two arm means remain null if any pair lacks that metric or currencies differ for cost. Unpaired comparisons leave the three paired views null.

Verify first-pass outcomes, required test execution and valid reuse independently. A green workflow can hide a missing shard or a retry. Neither paired view establishes equivalent coverage or faster feedback.

## Comparison contract

`compare` accepts complete compatible summaries for the same repository, host, cohort and definition version. Default strata are `workflow_path,event,runner_labels,workload_label`. `runner_labels` is the sorted union of labels observed across that run's jobs, not a verified hardware/image identity.

Before calculation, it validates the summary structure, literal `complete: true`, empty collection issues, unique positive run IDs, reconciled run/physical-job counts, rate-card currency, and finite nonnegative metrics. Job counts must be integers. Required metric fields must be present; explicit null values remain unknown and disable the affected comparison. A report from an earlier collector can be compared when it meets the current v1 schema, metric definitions, and validation rules. Invalid summaries fail with exit status 2 before output. Retain the original checked captures to support provenance, since comparison validates the supplied summaries structurally.

Use `--strata workflow_path,event,workload_label`, for example, when runner labels intentionally change during the experiment; the report flags the omitted runner stratification. Explain the intended infrastructure change and retain its measurements separately. Allowed fields are precisely the four default fields. Unknown workload labels remain explicit null strata.

The report includes per-stratum counts, outcome counts, distributions, missing metric counts, changes in means, and means weighted by baseline run proportions:

```text
normalized_before = sum(baseline_weight[k] * mean_before[k])
normalized_after  = sum(baseline_weight[k] * mean_after[k])
relative_change   = normalized_after / normalized_before - 1
```

Any missing/new stratum makes the overall normalized comparison unsupported; no common-strata subset is silently renormalized. A missing metric disables normalization for that metric. Zero baselines yield an undefined/null relative change. Per-stratum results remain visible for diagnosis. Percentiles are never averaged across strata. Comparisons are observational unless declared paired inputs pass validation; neither mode proves that required checks, quality, queue behavior, workload size or deployment conditions were equivalent.

To distinguish usage changes from rate changes, re-summarize **both original captures with exactly the same rate-card content** and compare those new summaries. Keep separate summaries using the original period cards if actual-period valuations are also useful. The comparison identifies its cost basis, preserves input hashes, and keeps negative improvements.

## Required evidence outside this MVP

Before claiming that an optimization relieved overloaded CI, also record offered/admitted arrivals, eligible queue age, capacity and autoscale timelines, exact required-check verdicts, missing-verdict counts, cold/warm cache state, full-validation freshness and regression detection. Include old-run retries in a separate activity ledger and reconcile costs against provider billing at its supported grain. Use matched workload/arrival-trace experiments and the skill's acceptance/rollback checklist.

This helper deliberately does not parse provider invoices, install agents, change settings, collect sensitive logs, resolve arbitrary dependency graphs, generate a test selector, or operate a standing monitor. Its purpose is reproducible read-only evidence and explicit measurement limits.
