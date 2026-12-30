# Optimization-focused CI audits

Use for a broad repository CI audit. A focused baseline, investigation, or requested edit needs only its relevant guidance.

## Establish relevance before collecting

Default to reducing avoidable CI work and improving useful feedback: repeated preparation and execution, test/build overhead, critical paths, queueing, cancellation, caching, resource use, and cost. Preserve required validation while investigating these opportunities. A general coverage, security, deployment-health, or operations review is a separate objective unless the user requests it or it is necessary to assess an optimization.

Investigate a task according to its contribution to the requested outcome. A failed staging cleanup, restore drill, or scheduled check can be consequential operationally without being a priority for CI optimization. Its red status, repetition, or accessible host is insufficient reason to follow it deeply. Note a consequential incidental discovery briefly with evidence and an appropriate follow-up; continue the optimization investigation. Conversely, a costly scheduled regression suite, a required freshness check, or a service failure causing CI retries can belong directly in scope. Classify by effect, not workflow name, trigger, or environment.

Start with the [inspection inventory](inspection.md) for the requested audit and any existing observations. Expand measurement when it can change a decision or the deliverable requires it. A source-supported opportunity can be reported without a fleet census or historical baseline. Missing observations remain unknown.

## Map delivery and clocks

Map candidate arrival to the outcome the user requested across workflow boundaries before choosing a remedy. Follow reusable workflows, event triggers, polling helpers, aggregate required verdicts, environment locks and result consumers. For example, PR checks may feed protected-push reuse, while staging smoke and retained checks feed a later publisher. Newly enforced correctness work can change this path; preserve its contract while investigating scheduling or reuse.

| Outcome | Start and finish evidence |
|---|---|
| PR feedback / actionable failure | Candidate push/event → actual required verdict / first trustworthy relevant failure; label run creation if it is the available proxy |
| [PR merge readiness](measurement.md#pr-readiness-and-demand) | Push → first time all applicable merge requirements hold together, including required reviews |
| Staging readiness | Protected merge/push → last required live smoke, identity, asset or telemetry check |
| Sealed release | Protected merge/push → actual release publication record, not preparation/job completion |
| Whole change cycle | PR arrival → requested terminal milestone, including merge wait |
| Runner demand | Actual deduplicated occupied job intervals across all attempts and outcomes; neither active CPU nor invoice |

Record UTC endpoints and source identities. Separate prerequisite, dispatch, approval, lock and eligible-queue waits; missing eligibility evidence cannot establish queue time. Configuration activation, artifact publication and production promotion are distinct milestones. Investigate only those relevant to the requested outcome.

## Discover consequential work

Identify the relevant event and workflow families and screen every [issue category](categories.md) across them. Use these questions to prioritize deeper analysis. Give expensive, frequent, repeated, and critical-path work deeper analysis. Without timings, visible fanout, repeated commands, and nested loops identify promising leads.

| Question | Evidence and reference |
|---|---|
| What delays a useful result or runs for obsolete candidates? | Dependencies, event fanout, waits, compatible capacity, cancellation; [orchestration.md](orchestration.md) |
| What actually executes, including repeated preparation? | Expanded commands, tool launches, generators, builds, harness phases; [execution.md](execution.md#expand-material-command-paths) |
| Which checks overlap, and which prove different contracts? | Test membership plus configuration, input/output identity, consumer closure; [selection-and-reuse.md](selection-and-reuse.md) |
| What amplifies demand or hides the benefit? | Retries, failures, cache/setup paths, resource contention, artifacts and remote services; relevant execution sections |
| What actually has to finish before the next useful decision? | False DAG edges, repeated proofs, cheaper equivalent checks, and eligibility to move work beyond the urgent path; [optimization.md](optimization.md#choose-the-highest-leverage-change) |
| What can the available numbers establish? | Physical consumption versus elapsed feedback, workload, sample and cost limits; [measurement.md](measurement.md) |

Do not let a reproducible timing baseline or a strong correctness finding replace command-level efficiency investigation. Compare relevant lanes for missing or inconsistent cancellation, caching, repeated setup, native rebuilds, and timeouts. Absence of repository configuration is evidence about that configuration, not proof of live overlap, lack of external caching, or an improvement's payoff. Preserve justified differences in trust, platform, quota, release evidence, and serial mutation.

For each material command family, retain a compact coverage row:

| Family/event | Command and wrappers | Work and lifecycle | Consumers | Evidence and gaps |
|---|---|---|---|---|
| Relevant workflow/lane | Actual command, modes, hooks, child calls | Input cardinality, applicable projects/loops, fixtures, setup/teardown and reporting | Required verdict, deployment or publisher | Source/discovery/profile/run evidence; sampling; unexamined path and next check |

Expand high-demand and critical paths beyond filenames or discovered test totals. Apply actual filters and nested dimensions, then sum distinct groups. Once the command path or run evidence establishes browser execution or browser-specific setup or diagnostics, use [browser-work.md](browser-work.md) for its inner loops, captures and lifecycle. Report configured work separately from measured runtime. Reconcile this coverage record before concluding, including material commands no agent traced.

## Which checks earn their cost?

When investigating PR noise or expensive checks, summarize a representative window by stable check identity, matrix, event action and contract. Use existing evidence first. Report sample size, missing classifications and policy changes.

| Check and trigger | Work | Delay | Detection |
|---|---|---|---|
| App or workflow, inputs, required consumer | Runs, applicable changes, allocated no-ops, runner-minutes | Last blocker count and exclusive wait | Distinct product defects first detected, duplicate signals, infrastructure failures, unknowns |

Trace title/body edits separately from code and base changes. A title policy may need reevaluation while a build has identical inputs. Verify transitive dependencies before declaring an app unaffected. Distinguish an intentional no-op that publishes required status from a runner doing empty work or a failed selector. Where safe, move the decision before expensive allocation and verify the required verdict still arrives.

Group retries of the same failure into one detection episode while retaining every execution's cost. Rare failures alone cannot justify deleting protection. Rank by observed avoidable demand and delay, then check the unique behavior at risk.

## Finish within the declared scope

Reconcile [category coverage](categories.md#reconcile-before-reporting) alongside command coverage. Close the [inspection inventory](inspection.md#finish-and-report) before giving an overall audit conclusion. Compare shared work across lanes, including across delegated assignments. Identify source inspection, observed execution, and controlled measurements as applicable so the coverage record makes clear what the evidence establishes.

Lead with the most consequential supported opportunities, including changes to the work itself when the evidence warrants them. Describe the latency/demand mechanism, evidence strength, tradeoffs, and first validation. Distinguish work removed, moved to another stage, and completed sooner through more capacity. If the highest-impact lead is unmeasured, identify the smallest evidence collection that would change the priority. Keep incidental operational notes secondary and delimit material unexamined work.

Carry explicit targets and unresolved conditions into the [scenario acceptance ledger](experiments.md#scenario-acceptance-ledger) for optimization, preflight and shipping handoffs. Recompute the critical path after each major intervention: removing browser repetition may expose quality checks, setup or publication. Close only the observed accepted routes; a completed audit or a fast reuse route does not certify cold fallback or another terminal milestone.

For each unmet required scenario, hand off the smallest concrete next check: candidate/conditions, actual consumer and endpoint, exact inventory reconciliation, and the failure or missing-evidence behavior that must remain nonpassing. Identify the observation that closes the finding rather than merely restating the performance target. Keep that action in the final report.
