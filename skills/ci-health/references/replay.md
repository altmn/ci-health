# Replay a required gate offline

Use [replay.py](../scripts/replay.py) when changing an aggregate, selector or queue consumer. It generates synthetic events and checks a recorded decision after **each** event, including the instant a previously green candidate is replaced. It runs no candidate code.

From the CI Health skill directory, choose a private evidence directory outside Git and a seed before the trial.

```bash
python3 scripts/replay.py --seed 17 > "$EVIDENCE/events.json"
# Drive an isolated copy of the candidate gate and retain its observations.
python3 scripts/replay.py --seed 17 --check "$EVIDENCE/observed.json"
```

Use an adapter for the actual consumer. Start each case with fresh state, the given revision, independently required inventory and authorized exception reason. Map events to the consumer's normal inputs in order. A plan supplies the selector result. A report supplies a logical test outcome. Replacement switches the target immediately while old reports may still arrive. Read the gate's current decision after processing each event. For an asynchronous consumer, advance a controlled clock to each decision boundary and record any transient green. Keep unsupported observations unknown.

```python
observed = {"suite_sha256": pack["suite_sha256"], "decisions": {}}
for case in pack["cases"]:
    gate = new_isolated_gate(case["revision"], case["required"], case["authorized_reason"])
    decisions = observed["decisions"][case["id"]] = []
    for event in case["events"]:
        gate.deliver(event)
        decisions.append(gate.is_green())  # true, false or null in JSON
```

The synthetic contract requires a successful plan and every current first attempt to pass. Only the independently authorized docs case permits zero work. This deliberately strict retry policy tests whether later green can conceal first failure. Adapt the oracle separately for a different approved policy. A duplicate cannot replace another test. The dynamic case represents a dependency known to independent discovery and missed by the plan. Also inject a real dynamic import through the project's selector and compare with full discovery. The combined case supplies individual successes and an integration failure. Exercise the underlying conflict on the combined tree too.

The checker reports the one-based event for each mismatch or missing decision. Exit 0 means agreement on this suite, 1 means disagreement or missing evidence, and 2 means malformed or mismatched input. Keep the original seed, event bytes, digest, adapter and tested revision, initial state, decisions and first divergence. Replay that order first, then vary the seed to change independent report order. Reduce a failing trace while preserving its prerequisites and the first divergent decision. Turn the smallest reproducer into a regression test with a nearby passing control. Preserve the original failure even when another order passes.

A seed controls only these event permutations. For a real concurrency defect also capture scheduling decisions, workers, virtual time, random sources and external responses. Uncontrolled nondeterminism limits replayability. Offline agreement leaves live protection, timing and test coverage open.
