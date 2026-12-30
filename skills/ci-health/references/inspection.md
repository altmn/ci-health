# Inspection coverage and completion

## Establish the inspection inventory

Bind the target, comparison or revision, requested outcome, and scope before claiming coverage. Start with an inventory and add paths as tracing reveals them. Record why excluded paths cannot affect the requested outcome or which explicit user limit excludes them.

| Workflow | Inventory to reconcile |
|---|---|
| Audit | Configured workflow and trigger families within the requested objective, including distinct jobs, modes, commands, shared preparation, required evidence and downstream consumers. Classify relevance from actual effects. |
| Optimize | Paths that could change the recommendation or invalidate the proposed improvement, from invocation to the requested endpoint. Include material prerequisites, alternate routes, fallback and downstream contracts. |
| Preflight | Every changed input and hunk in the requested comparison, including both sides of renames and deletions and relevant untracked inputs. Classify by actual CI consumption and follow each material before/after path to its consumers. |

Prioritize depth by consequence. Trace each material path through its applicable conditions, wrappers, inputs, fixtures and consumers to a boundary whose effect is established. Group paths only after establishing which implementation and relevant conditions they share. Record any distinct branches separately. If the user asks for a file-by-file review, account for every in-scope file explicitly.

Read whole in-scope files through their end when the review covers those files in full. Split large files into consecutive ranges and verify no required content was skipped or truncated. For a change or path-specific review, read every in-scope change and enough surrounding logic to establish actual effects through callers and consumers. Use search results and summaries to locate primary evidence. Inspection can be complete with sampled observations when the structural inventory is covered. State the observed sample and limit timing, cost and reliability claims to the evidence it supports.

## Delegate and reconcile

Once you have an initial inventory, assign independent inspection work to subagents before doing the detailed reads whenever a subagent tool is available and the user permits it. This applies to read-only work and requires no separate request from the user. Assign distinct path groups in parallel or ask one agent to independently check coverage or a key path on a narrow task. Give each agent the same target identity and scope, specific ownership, relevant references and tool or side-effect limits. Ask for inspected files and ranges as needed, material internal and cross-path dependencies, evidence for findings and exclusions, and anything unresolved.

The lead owns the complete inventory. Record which assignments returned results and which source or observations substantiate their material claims. Reconcile overlap and cross-path effects, and inspect or reassign omissions and failed assignments. Work through the same inventory directly if delegation is unavailable or prohibited. Claim an independent trial only when you received and checked its actual result.

### Challenge consequential changes

For a material change to selection, reuse, required gates, exposure or publication, use an independent inspection assignment to try to invalidate the proposed result. Give the reviewer the exact candidate, contract and raw evidence before sharing the proposed verdict. Ask for a concrete case where required work disappears, stale evidence passes, or a legitimate control is blocked. Keep this within the caller's scope.

Trace each challenge to the consumer. A reproducible observation or a decisive source invariant can establish a defect. Record the smallest counterexample, nearby valid control, effect and disposition. Distinguish supported risks from speculation and missing observations. Retest the affected path after correction. Stop repeating review when no new evidence or change warrants it. Label solo challenges and unresolved gaps explicitly. Existing shipping rules govern blockers.

## Finish and report

For comprehensive CI audits, targeted optimization and CI-affecting change reviews, reconcile [issue categories](categories.md) within the workflow scope above. Reconcile the expected inventory against inspected evidence before a final report or handoff. Use a compact record of path or file, evidence reviewed, and disposition. Account for each item as inspected with findings, inspected without a supported finding, excluded with a reason, or still uninspected or unresolved. Reopen affected entries when the candidate, review inputs, or scope change.

Resolve gaps using authorized evidence and tools while useful work remains. If any material part of the requested inspection remains open, label the overall result **incomplete inspection** up front. Report supported findings within the inspected portion, and name each material gap, its effect on confidence, and what would close it. Reserve completion and clean verdicts for reconciled coverage, including resolved relevance decisions. A user-requested spot check can conclude on its named subset and must identify the subset in the result.

Track inspection completion independently from experiment and rollout acceptance. Missing runtime telemetry can leave performance acceptance open after static inspection is complete. If the requested deliverable includes measurement, name any missing observation that prevents meeting it and leave that part of the deliverable open.

## Apply the standard to other skills

When the task includes creating, modifying, or auditing a skill, apply the same coverage standard to that work. Inventory the effective entrypoints, routing and applicable instructions, then follow references, templates, scripts, and handoffs that govern the requested behavior. Include alternate entrypoints, fallback and reporting paths, and the checks that validate them. For a whole-skill audit, account for every in-scope resource and read the material instructions and implementation through their end, including long references. For a targeted edit, include every instruction path and consumer that could affect the changed behavior.

For target workflows that audit, review, verify, or otherwise claim completion, check that their own instructions identify the population, cover it without silent omissions, and qualify claims when inspection or evidence is incomplete. Check that they use subagents by default when the host supports delegation and the user permits it, and reconcile their work. When authorized to write or change those workflows, put these requirements at their actual entrypoints or in guidance they load before reporting. Exercise new or changed completion behavior with independent realistic trials when available, including material evidence late in a long input and a required input that cannot be inspected. For audit-only work, report defects and the evidence for them within the requested scope.
