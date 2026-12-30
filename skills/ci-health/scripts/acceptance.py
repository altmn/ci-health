#!/usr/bin/env python3
"""Check a CI Health scenario ledger offline. No CI calls or evidence collection."""

import argparse
import json
import math
from pathlib import Path
import sys


SCHEMA = "ci-health.acceptance/v1"
IDENTITY = ("candidate", "policy", "event", "consumer", "endpoint", "route", "proof")
INVALID_PROOFS = ("missing", "stale", "partial", "invalid")
BUDGETS = {"under_seconds", "max_seconds"}
ATTEMPT = set(IDENTITY) | {"attempt", "outcome", "cache", "evidence", "artifact", "published",
                           "reason", "inventory", "anchor", "elapsed_seconds", "runner_seconds"}
ANCHOR = {"candidate", "policy", "authenticated", "age_seconds", "inventory"}


def known(value):
    return isinstance(value, str) and value.strip().lower() not in ("", "unknown")


def seconds(value):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError("Expected finite nonnegative seconds")
    return value


def inventory(value):
    return (isinstance(value, list) and bool(value) and all(map(known, value))
            and len(set(value)) == len(value))


def check_plan(plan):
    if not isinstance(plan, dict) or not all(known(plan.get(k)) for k in IDENTITY):
        raise ValueError("Incomplete scenario identity")
    route, proof = plan["route"], plan["proof"]
    if proof not in (*INVALID_PROOFS, "none", "valid-full"):
        raise ValueError("Invalid proof state")
    if route not in ("execute", "fallback", "reuse", "block"):
        raise ValueError("Invalid route")
    if route == "fallback" and proof not in INVALID_PROOFS:
        raise ValueError("Fallback needs missing or unusable proof")
    fields = set(IDENTITY) | {"cache"}
    cache = plan.get("cache")
    if not isinstance(cache, dict) or not all(known(k) and known(v) for k, v in cache.items()):
        raise ValueError("Specify cache layers or {} for no cache constraint")
    if route == "block":
        fields.add("reason")
        if not known(plan.get("reason")) or plan["endpoint"] == "published":
            raise ValueError("Specify the expected denial reason at the gate")
    else:
        fields.add("inventory")
        if not inventory(plan.get("inventory")):
            raise ValueError("Expected a nonempty unique inventory")
        if route == "reuse":
            fields.add("ttl_seconds")
            if proof != "valid-full" or not seconds(plan.get("ttl_seconds")):
                raise ValueError("Reuse needs a valid full anchor and positive TTL")
        if plan["endpoint"] == "published":
            fields.add("artifact")
            if not known(plan.get("artifact")):
                raise ValueError("Publication needs an artifact identity")
    budgets = BUDGETS.intersection(plan)
    if len(budgets) > 1 or plan.keys() - fields - budgets:
        raise ValueError("Conflicting budgets or unsupported scenario fields")
    for key in budgets:
        seconds(plan[key])


def assess(plan, obs):
    if obs.keys() - ATTEMPT:
        raise ValueError("Unexpected attempt fields")
    if obs.get("published") is not None and type(obs["published"]) is not bool:
        raise ValueError("Expected a boolean publication receipt")
    missing, failures = [], []

    def compare(key, actual, expected):
        if actual is None or isinstance(actual, str) and not known(actual):
            missing.append(key)
        elif type(actual) is not type(expected) or actual != expected:
            failures.append(key)

    for key in IDENTITY:
        compare(key, obs.get(key), plan[key])
    for layer, state in plan["cache"].items():
        cache = obs.get("cache")
        compare("cache." + layer, cache.get(layer) if isinstance(cache, dict) else None, state)
    if not known(obs.get("evidence")):
        missing.append("evidence")

    blocked = plan["route"] == "block"
    outcome = obs.get("outcome")
    expected = "blocked" if blocked else "success"
    if outcome in ("pending", "in_progress", "queued"):
        missing.append("terminal outcome")
    else:
        compare("outcome", outcome, expected)

    if blocked:
        compare("reason", obs.get("reason"), plan["reason"])
        if obs.get("published") is True:
            failures.append("unexpected publication")
    else:
        source = obs
        if plan["route"] == "reuse":
            source = obs.get("anchor")
            if source is None:
                source = {}
            if not isinstance(source, dict) or source.keys() - ANCHOR:
                raise ValueError("Invalid anchor object")
            for key in ("candidate", "policy"):
                compare("anchor." + key, source.get(key), plan[key])
            compare("anchor.authenticated", source.get("authenticated"), True)
            age = source.get("age_seconds")
            if age is None:
                missing.append("anchor.age_seconds")
            elif seconds(age) >= plan["ttl_seconds"]:
                failures.append("expired anchor")
        actual = source.get("inventory")
        if actual is None:
            missing.append("inventory")
        elif not inventory(actual) or set(actual) != set(plan["inventory"]):
            failures.append("inventory")
        if plan["endpoint"] == "published":
            compare("published", obs.get("published"), True)
            compare("artifact", obs.get("artifact"), plan["artifact"])

    elapsed, demand = obs.get("elapsed_seconds"), obs.get("runner_seconds")
    if demand is not None:
        seconds(demand)
    if elapsed is not None:
        seconds(elapsed)
    margin = None
    for key in BUDGETS.intersection(plan):
        if elapsed is None:
            missing.append("elapsed_seconds")
        elif not failures and not missing:
            margin = plan[key] - elapsed
    if failures:
        status = "failed"
    elif missing:
        status = "unknown"
    elif margin is not None and (margin < 0 or margin == 0 and "under_seconds" in plan):
        status = "over_target"
    else:
        status = "accepted"
    return {"status": status, "outcome": outcome, "missing": missing, "mismatches": failures,
            "margin_seconds": margin, "runner_seconds": demand}


def evaluate(ledger, frozen=None):
    if not isinstance(ledger, dict) or ledger.get("schema") != SCHEMA:
        raise ValueError("Unsupported acceptance schema")
    plans, observations = ledger.get("scenarios"), ledger.get("observations", {})
    if not isinstance(plans, dict) or not plans or not all(map(known, plans)):
        raise ValueError("Declare at least one named scenario")
    if frozen is not None and (not isinstance(frozen, dict) or frozen.get("schema") != SCHEMA
                               or frozen.get("scenarios") != plans):
        raise ValueError("Ledger differs from the frozen scenario contract")
    if (ledger.keys() - {"schema", "scenarios", "observations"}
            or not isinstance(observations, dict) or observations.keys() - plans.keys()):
        raise ValueError("Unexpected fields or unplanned observations")
    rows = {}
    for name, plan in plans.items():
        check_plan(plan)
        entries = observations.get(name, [])
        if not isinstance(entries, list):
            raise ValueError("Expected a list of attempts")
        attempts = []
        for number, obs in enumerate(entries, 1):
            if (not isinstance(obs, dict) or type(obs.get("attempt")) is not int
                    or obs["attempt"] != number):
                raise ValueError("Attempts must be numbered consecutively from one")
            attempts.append(assess(plan, obs))
        states = {attempt["status"] for attempt in attempts} or {"unknown"}
        status = next(s for s in ("failed", "over_target", "unknown", "accepted") if s in states)
        rows[name] = {"status": status, "attempts": attempts}
    return {"accepted": all(row["status"] == "accepted" for row in rows.values()), "rows": rows}


def unique_object(items):
    data = dict(items)
    if len(data) != len(items):
        raise ValueError("Duplicate JSON key")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--plan", type=Path, help="Original ledger with frozen scenarios")
    args = parser.parse_args()
    try:
        ledger = json.loads(args.ledger.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        frozen = None
        if args.plan:
            frozen = json.loads(args.plan.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
            if not isinstance(frozen, dict):
                raise ValueError("Expected a frozen scenario contract")
        result = evaluate(ledger, frozen)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc))
    return 0 if result["accepted"] else 1


if __name__ == "__main__":
    sys.exit(main())
