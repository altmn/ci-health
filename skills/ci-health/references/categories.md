# CI issue categories

## Screen the whole inventory

For every broad or comprehensive audit, screen **every ID** below against each materially distinct in-scope workflow family, including missing work and downstream effects. Start from the [inspection inventory](inspection.md), before ranking opportunities. A conspicuous failure, a fast baseline or one confirmed saving cannot end discovery. Check each applicable mechanism against source and available observations. Follow new leads beyond this list.

For Optimize apply the same screen to the target, alternatives, side effects and fallback before choosing a remedy and again after relevant changes. For Preflight screen the before/after paths the diff can affect, including cheap changes to expensive consumers. Attribute only introduced or worsened problems. Independent copy with no CI effect stays a brief no-impact review. Keep a focused diagnosis or baseline within its requested subset.

Read the ID titles with `python3 scripts/check_coverage.py --list` from the CI Health directory or from the linked inventories. Read the matching details for each applicable check. Screen even without a measured slowdown.

- [Orchestration O1–O18](orchestration.md) covers admission, event fanout, effective configuration, verdicts, queues, scheduling, trust, capacity, feedback loops and reporting.
- [Execution E01–E48](execution.md) covers setup, caches, containers, parallelism, resources, test signal, builds, services, reporting and specialized environments. Expand wrappers, filters and inner loops. Follow [browser work](browser-work.md) only with evidence of browser execution, preparation or diagnostics.
- Check these interactions across jobs, attempts and consumers too.

| ID | Issue | What to check |
|---|---|---|
| X1 | Misleading speedups | Did work disappear, fail early, move elsewhere or shift cost? Reconcile workload, first attempts, retries, cancellations and all physical demand against valid completions, actual endpoints and [billing evidence](measurement.md). |
| X2 | Hidden regressions | Compare [matched outcomes](helper-schema.md#optional-workload-and-pairing-evidence) in both directions. Flat totals can hide a new failure offset by a recovery. Separate time on successful pairs from failure and detection rates. |
| X3 | Implausible savings | [Bound latency gains](optimization.md#bound-the-plausible-saving) by removing only the proposed duration and recomputing the longest required path with parallel blockers and waits. Check the real clock, changed dependencies, capacity and cold fallback. |
| X4 | Merge queue waste | Inspect [batch recovery](orchestration.md#recover-a-failed-batch), retries and discarded work. Passing halves can hide interactions. Verify the ordered survivors on the current base and reject abandoned results. |
| X5 | False green or blocked valid work | Trace required inventory, actual tested revision and missing, stale, partial or failed evidence to the deciding consumer. Pair a [negative case](selection-and-reuse.md#negative-gate-cases) with a legitimate pass. |
| X6 | Order-dependent failures | Trace cancellation, replacement, retry and late or duplicate reports through each decision. Retain the failing order. Check isolation and [replay limits](replay.md) before inferring concurrency safety. |
| X7 | Unsafe selection or reuse | Challenge filters, shards, omissions, cache identities and trust against [required evidence](selection-and-reuse.md). Check original qualification age, detection loss, full fallback and downstream exposure through [publication and rollback](experiments.md). |

Use the [independent challenge](inspection.md#challenge-consequential-changes) for consequential changes. Screening calls for inspection. Experiments, live collection, mutation and rollout still require relevant scope and authority.

## Reconcile before reporting

Retain evidence by family and ID with the existing path records. Group only checks sharing a disposition and a specific evidence pointer or exclusion reason. A missing observation is never an exclusion. Separate unknown timing or pending performance acceptance from a missing material source path.

For a comprehensive audit, consolidate all families once per ID. Use `open` for any unresolved material inspection or applicability gap, then `finding` for a supported issue, `clear` for completed applicable inspection without one, or `excluded` only if irrelevant everywhere. Keep individual findings even when another family remains open.

Run [check_coverage.py](../scripts/check_coverage.py) before claiming comprehensive coverage when local Python 3.11+ execution is available and permitted. Pipe plain lines to `python3 scripts/check_coverage.py` on stdin. These are example rows from a larger record.

```text
O1,O5 | clear | pr.yml lines 1–15 bind one event and cancellation group per PR
O4,X4 | excluded | workflow inventory and branch rules show no merge queue
E01-E02 | finding | build.yml lines 22–40 repeat the same install in four shards
X5 | open | required aggregate calls unavailable shared workflow, inspect its pinned revision
```

Resolve missing, duplicate or invalid entries and recheck. A complete record can contain findings. The checker verifies accounting only. If execution is unavailable, reconcile every ID manually and disclose that limitation. For scoped work reconcile applicable IDs in the existing plan or impact receipt.

Include a compact coverage summary in the report or handoff. Show which IDs were checked, excluded with reasons or left open, using ranges and references to evidence. Lead with **incomplete inspection** for any unresolved material path, category or applicability decision. Give its impact and exact next check. Refresh affected entries when inputs change.
