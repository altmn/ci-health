#!/usr/bin/env python3
"""Emit seeded synthetic gate events or check observed gate decisions at each event."""

import argparse
import hashlib
import json
from pathlib import Path
import sys


def challenges(seed):
    """Oracles enumerate the checkpoints at which the current gate must be green."""
    required = ["core", "dynamic"]
    plan = {"kind": "plan", "revision": "ab", "ok": True, "selected": required}
    core, dynamic = [
        {"kind": "report", "revision": "ab", "test": name, "attempt": 1, "result": "pass"}
        for name in required
    ]
    # Perturb independent arrivals only. Preserve planner and retry causality.
    def arrivals(*reports):
        def rank(report):
            return hashlib.sha256(f"{seed}/{report['revision']}/{report['test']}".encode()).digest()
        return sorted(reports, key=rank)

    green = arrivals(core, dynamic)
    yield "complete", [plan, *green], {3}
    yield "missing-shard", [plan, core], set()
    yield "planner-crash", [dict(plan, ok=False, selected=[]), *green], set()
    yield "failed-plan", [dict(plan, ok=False), *green], set()
    yield "missing-plan", green, set()
    yield "empty", [dict(plan, selected=[])], set()
    yield "wrong-revision", [plan, *arrivals(core, dict(dynamic, revision="a"))], set()
    yield "duplicate", [plan, core, core], set()
    yield "cancelled", [plan, *arrivals(core, dict(dynamic, result="cancelled"))], set()
    yield "dynamic-omission", [dict(plan, selected=["core"]), core], set()
    failed = dict(dynamic, result="fail")
    yield "retry", [plan, *arrivals(core, failed), dict(dynamic, attempt=2)], set()
    yield "combined-conflict", [plan, dict(dynamic, revision="a"), dict(core, revision="b"),
                                *arrivals(core, failed)], set()
    # Old and current reports race after the queue is rebuilt.
    race = arrivals(*green, dict(core, revision="ba"), dict(dynamic, revision="ba"))
    last = max(i for i, report in enumerate(race, 6) if report["revision"] == "ba")
    yield "reordered", [plan, *green, {"kind": "replace", "revision": "ba"},
                        dict(plan, revision="ba"), *race], {3, *range(last, 10)}
    yield "unapproved-empty", [dict(plan, selected=[], reason="docs")], set()
    yield "authorized-empty", [dict(plan, selected=[], reason="docs")], {1}


def suite(seed):
    cases = []
    expected = {}
    for name, events, allowed in challenges(seed):
        empty = name in ("authorized-empty", "unapproved-empty")
        cases.append({"id": name, "revision": "ab", "required": [] if empty else ["core", "dynamic"],
                      "authorized_reason": "docs" if name == "authorized-empty" else None, "events": events})
        expected[name] = [n in allowed for n in range(1, len(events) + 1)]
    pack = {"schema": "ci-health.replay/v1", "seed": seed, "cases": cases}
    pack["suite_sha256"] = hashlib.sha256(json.dumps(pack, sort_keys=True).encode()).hexdigest()
    return pack, expected


def check(pack, expected, observations):
    if (not isinstance(observations, dict) or observations.get("suite_sha256") != pack["suite_sha256"]
            or not isinstance(observations.get("decisions"), dict)):
        raise ValueError("expected decisions for the generated suite digest")
    decisions = observations["decisions"]
    if decisions.keys() - expected.keys():
        raise ValueError("unexpected case")
    results = {}
    for name, oracle in expected.items():
        actual = decisions.get(name, [])
        if (not isinstance(actual, list) or len(actual) > len(oracle)
                or any(value is not None and type(value) is not bool for value in actual)):
            raise ValueError(f"invalid decision sequence for {name}")
        actual = actual + [None] * (len(oracle) - len(actual))
        differences = [{"event": n, "expected_green": want, "observed_green": got}
                       for n, (want, got) in enumerate(zip(oracle, actual), 1) if want != got]
        results[name] = {"status": ("failed" if any(d["observed_green"] is not None for d in differences)
                                    else "unknown" if differences else "passed"),
                         "differences": differences}
    return {"suite_sha256": pack["suite_sha256"], "seed": pack["seed"], "results": results}


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate JSON field")
    return dict(pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--check", metavar="OBSERVATIONS", type=Path)
    args = parser.parse_args()
    pack, expected = suite(args.seed)
    if args.check is None:
        print(json.dumps(pack, indent=2))
        return 0
    try:
        observations = json.loads(args.check.read_text(encoding="utf-8"), object_pairs_hook=unique)
        result = check(pack, expected, observations)
    except (OSError, ValueError) as error:
        print(f"replay: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return int(any(row["status"] != "passed" for row in result["results"].values()))


if __name__ == "__main__":
    raise SystemExit(main())
