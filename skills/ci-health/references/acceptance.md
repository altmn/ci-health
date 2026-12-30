# Check a scenario acceptance ledger

Use [the experiment contract](experiments.md#scenario-acceptance-ledger) to choose required rows before collecting observations. Freeze the plan separately so a missing run cannot silently shrink the objective. From the CI Health skill directory, run the offline checker on a private JSON file.

```bash
python3 scripts/acceptance.py "$EVIDENCE/ledger.json" --plan "$EVIDENCE/original.json"
```

Save the original `schema` and `scenarios` together before the trial. With `--plan`, a dropped or edited scenario invalidates the comparison. Omit the option to check a single ledger without verifying plan stability. This example has 25 seconds of margin on actual publication and a separate successful rejection at the protected resolver.

```json
{
  "schema": "ci-health.acceptance/v1",
  "scenarios": {
    "cold": {
      "candidate": "tree-A", "policy": "v3", "event": "push",
      "consumer": "release-api", "endpoint": "published", "artifact": "digest-A",
      "route": "fallback", "proof": "missing", "cache": {"store": "miss", "engine": "miss"},
      "inventory": ["login@webkit", "cart@webkit"], "under_seconds": 300
    },
    "negative": {
      "candidate": "tree-A", "policy": "v3", "event": "push",
      "consumer": "resolver", "endpoint": "decision", "cache": {},
      "route": "block", "proof": "stale", "reason": "expired-anchor"
    }
  },
  "observations": {
    "cold": [{
      "attempt": 1, "candidate": "tree-A", "policy": "v3", "event": "push",
      "consumer": "release-api", "endpoint": "published", "artifact": "digest-A",
      "route": "fallback", "proof": "missing", "cache": {"store": "miss", "engine": "miss"},
      "inventory": ["cart@webkit", "login@webkit"], "outcome": "success",
      "published": true, "elapsed_seconds": 275, "runner_seconds": null, "evidence": "receipt-1"
    }],
    "negative": [{
      "attempt": 1, "candidate": "tree-A", "policy": "v3", "event": "push",
      "consumer": "resolver", "endpoint": "decision", "cache": {},
      "route": "block", "proof": "stale", "reason": "expired-anchor",
      "outcome": "blocked", "evidence": "receipt-2"
    }]
  }
}
```

- Use stable identities for the exact candidate, policy, consumer and actual terminal event. Reserve `published` for verified publication. Time from the declared event to that endpoint. Choose `under_seconds` for a strict bound, `max_seconds` for an inclusive bound or neither for a functional check.
- Bind each relevant cache layer to its receipt. Use `{}` for unconstrained cache state. Give each independent trial its own scenario and preserve all attempts in order from 1. Keep extra metadata in the referenced receipts. Missing runner demand stays null.
- For `execute` or `fallback`, supply the reconciled successful logical IDs including configurations. A simple execution can use `proof: "none"`. Fallback exercises `missing`, `stale`, `invalid` or `partial` proof. For an expected `block`, use the actual protected decision and reason. A generic failure cannot demonstrate the intended rejection.
- For `reuse` of a full contract, use `proof: "valid-full"`, put `ttl_seconds` in the plan and supply the original anchor in the observation in place of executed inventory, for example `"anchor": {"candidate":"tree-A","policy":"v3","authenticated":true,"age_seconds":90,"inventory":["login@webkit","cart@webkit"]}`. Age must be below the TTL. Keep required newly executed checks in their own rows.

Exit 0 accepts only the declared observations. Exit 1 leaves at least one row open. Inspect each attempt's missing fields, mismatches and margin, then record the next check and owner. An absent row observation remains unknown and a passing retry preserves the earlier failure. Exit 2 indicates an invalid file or contract.

The checker compares supplied records. Independently establish completeness, actual wiring, artifact identity and [anchor trust](selection-and-reuse.md#preserve-the-full-qualification-anchor) from the referenced receipts. A synthetic ledger cannot prove live protection or grant release authority.
