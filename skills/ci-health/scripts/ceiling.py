#!/usr/bin/env python3
"""Bound latency savings by replaying a fixed dependency graph with selected durations zeroed."""

import argparse
from decimal import Decimal
from graphlib import TopologicalSorter
import json
import math
from pathlib import Path
import sys


def duration(value):
    if value is not None and (type(value) not in (int, float) or not math.isfinite(value) or value < 0):
        raise ValueError("expected nonnegative finite seconds or null")
    return None if value is None else Decimal(str(value))


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("duplicate JSON field")
    return data


def names(values):
    if (not isinstance(values, list) or not all(isinstance(v, str) and v.strip() for v in values)
            or len(set(values)) != len(values)):
        raise ValueError("expected a list of distinct node names")
    return set(values)


def ceiling(data):
    if not isinstance(data, dict) or not isinstance(data.get("nodes"), dict):
        raise ValueError("expected a nodes object")
    nodes = data["nodes"]
    targets = names(data.get("accelerate"))
    endpoint = data.get("endpoint")
    claim = duration(data.get("claimed_saving_seconds"))
    if (not isinstance(endpoint, str) or endpoint not in nodes
            or not targets or not targets.issubset(nodes)):
        raise ValueError("identify the endpoint and at least one existing node to accelerate")
    dependencies = {}
    seconds = {}
    for name, node in nodes.items():
        if not name.strip() or not isinstance(node, dict):
            raise ValueError("expected named node objects")
        dependencies[name] = names(node.get("needs"))
        if not dependencies[name].issubset(nodes):
            raise ValueError("unresolved dependency")
        seconds[name] = duration(node.get("seconds"))
    order = tuple(TopologicalSorter(dependencies).static_order())
    required = {endpoint}
    for name in reversed(order):
        if name in required:
            required.update(dependencies[name])

    def finish(zeroed):
        times = {}
        for name in order:
            if name not in required:
                continue
            elapsed = 0 if name in zeroed else seconds[name]
            if elapsed is None:
                return None
            start = max((times[p] for p in dependencies[name]), default=0)
            times[name] = start + elapsed
            if not math.isfinite(times[name]):
                raise ValueError("path duration overflow")
        return times[endpoint]

    before, floor = finish(set()), finish(targets)
    limit = None if before is None else before - floor
    return {"endpoint": endpoint, "baseline_seconds": float(before) if before is not None else None,
            "floor_seconds": float(floor) if floor is not None else None,
            "max_saving_seconds": float(limit) if limit is not None else None, "off_path": sorted(targets - required),
            "claim_exceeds_bound": None if claim is None or limit is None else claim > limit}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path)
    args = parser.parse_args()
    try:
        result = ceiling(json.loads(args.graph.read_text(encoding="utf-8"), object_pairs_hook=unique))
    except (OSError, ValueError, OverflowError) as error:
        print(f"ceiling: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return int(result["max_saving_seconds"] is None or result["claim_exceeds_bound"] is True)


if __name__ == "__main__":
    raise SystemExit(main())
