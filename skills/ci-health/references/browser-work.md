# Browser work beyond discovered tests

Use when a browser, shared fixture, route/content input, capture mode, worker setting or build/runtime path materially affects CI. Inspect the installed version and actual implementation. These are mechanisms to test, not universal claims that browsers, screenshots or more coverage are waste.

## Expand the operations actually configured

Show the exact workflow command, each script or wrapper it invokes, and the final runner command with its flags. For `npm run <script>`, resolve the named `scripts` entry in the applicable `package.json` using the step’s working directory and any workspace selection. Trace the runner configuration through project filters, fixtures, test bodies, input catalogs, reports and consumers.

Count navigations/reloads, contexts, readiness waits, captures, assertions and retries separately where they dominate. Sum distinct groups and multiply only nested dimensions. Discovery may already expand projects: do not multiply those entries by projects again. Record maximum configured retries separately from observed attempts.

Show the calculation behind each reported total. For each group, take the eligible projects after filtering, loop counts from the current input lists and operation calls per iteration. Compute the group subtotals, including one-off operations outside the loops, and check that they sum to the reported total. If an input count is unknown, report the known subtotal and the missing count.

Synthetic example, no retries:

| Group | Logical cases | Applicable projects | Inner work | Configured navigations |
|---|---|---|---|---|
| Basic behavior | 6 | 3 | One navigation | 18 |
| Localized layout | 2 | 2 | 3 locales × 2 viewport sizes per case/project | 24 |
| Engine-specific behavior | 1 | 1 | 3 page visits | 3 |

Discovery has 23 test/project entries. The navigation subtotals sum to 18 + 24 + 3 = 45. Increasing to 5 locales changes the layout subtotal to 40 and the total to 61. Discovery stays at 23 entries. If every navigation also makes an unused capture, count that separately. These source-derived counts show additional work. Measure elapsed time separately and check what distinct behavior the added cases cover.

Content can increase full-page image size, tiling, encoding, comparison and report transfer without changing YAML or test totals. Trace page geometry, selected widths/states and consumers. An asserted visual comparison or required retained review artifact has value; an unasserted successful capture excluded from upload needs a different justification. Preserve accessibility, focus, hydration, layout and engine-specific protection when removing incidental work.

## Separate recording, retention and upload

Report when recording runs and what survives teardown. In the same finding, state the upload trigger and paths together. Read the effective job and step conditions, then quote the guard and translate it into a run outcome. For a GitHub Actions step guarded by `if: failure()`, write “uploads `<path>` on failure.” Check that the paths match the retained files.

A capture can run on success and be discarded before upload. Playwright's `retain-on-failure` trace/video modes record passing runs before discarding them. The `on-first-retry` mode requires a retry to produce a recording. Select modes for the diagnostic contract. [Recording modes](https://playwright.dev/docs/test-use-options#recording-options)

For a concrete version-specific example, Playwright v1.58.2 calls `captureTemporary` when a browser context closes; its `only-on-failure` condition permits temporary successful screenshots, while persistence depends on final failure. This follows the pinned implementation and is not a timeless claim about every release. Inspect the repository's pinned source or a small lifecycle probe before estimating overhead or replacing the fixture. [Pinned recorder implementation](https://github.com/microsoft/playwright/blob/v1.58.2/packages/playwright/src/index.ts)

If modifying diagnostics, inject failures in the test body, afterEach and timeout paths, including manually created contexts/pages. Verify the real report/upload retains useful evidence. Closed pages or failures after context teardown can prevent image capture; disclose those limits and preserve text diagnostics. Do not delete meaningful visual assertions to eliminate capture cost.

## Model setup, workers and tails

Trace actual fixture dependencies before installing engines. Request-only HTTP/SSR checks may need no browser; a fixture using a page or browser does. Check app build mode, install/link/lifecycle work, engine/system packages, image extraction, startup, close and reporting. A package-store cache does not establish an installed tree. A shared producer can remove repeated builds while introducing upload/download and a serial barrier; include both effects.

Replay the actual shard assignments with compatible duration weights and the longest indivisible case/file. Equal case counts can hide long inner loops. Playwright's default file-level split and `fullyParallel` test-level allocation differ; test-level distribution still does not equalize case durations. [Sharding behavior](https://playwright.dev/docs/test-sharding)

Worker reduction can restore isolation or resource stability and lengthen a serial tail. Worker growth can overload the app server, browser, memory or quota. Preserve the stability evidence and compare whole-path latency, repeated setup and occupied demand. Wider fanout can buy latency while increasing demand; describe that tradeoff explicitly.

## Observe readiness and shutdown

Prefer the behavior's observable state: enabled controls and verified focus, event/first-frame state, actual server readiness or publication identity. A fixed wait applied to every case multiplies cost and may conceal a race. Keep deliberate delays used to test hydration distinct from synchronization sleeps. Qualify a repair with a realistic defect; a valid implementation may remove a closed panel rather than keep it mounted.

Timestamp assertion completion, context/browser close, server termination, artifact transfer and post actions. Tests finishing does not establish the job is done. Preserve native failure logs and exact engine/OS/tool revisions; do not force success or shorten close timeouts to hide a shutdown failure. Measure capacity checks and cleanup too: image/SDK removal can repair disk exhaustion while creating a latency regression. Use bounded owned-scratch cleanup and retain the failed/over-budget attempts in the [acceptance ledger](experiments.md#scenario-acceptance-ledger).
