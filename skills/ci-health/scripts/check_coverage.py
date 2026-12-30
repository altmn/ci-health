#!/usr/bin/env python3
"""Check category accounting for one inspection. Evidence still needs substantive review."""

import argparse
from pathlib import Path
import re
import sys


REFERENCES = Path(__file__).resolve().parents[1] / "references"
SOURCES = (
    ("orchestration.md", [f"O{i}" for i in range(1, 19)], r"^## ([A-Za-z]+[0-9]+)\. (.*)$"),
    ("execution.md", [f"E{i:02}" for i in range(1, 49)], r"^\| \*\*([A-Za-z]+[0-9]+) (.*?)\*\* \|"),
    ("categories.md", [f"X{i}" for i in range(1, 8)], r"^\| ([A-Za-z]+[0-9]+) \| ([^|\n]*) \|"),
)


def inventory(root=REFERENCES):
    titles = {}
    for name, expected, pattern in SOURCES:
        text = (root / name).read_text(encoding="utf-8")
        for key, title in re.findall(pattern, text, re.MULTILINE):
            if key not in expected or key in titles or not title.strip():
                raise ValueError(f"{name} has an unexpected, duplicate or untitled category")
            titles[key] = title.strip()
        missing = [key for key in expected if key not in titles]
        if missing:
            raise ValueError(f"{name} is missing {', '.join(missing)}")
    return {key: titles[key] for _, expected, _ in SOURCES for key in expected}


def check(lines, keys):
    """Expand only endpoints present in the bounded, canonical inventory."""
    statuses = {}
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        fields = [part.strip() for part in line.split("|")]
        if len(fields) != 3 or not fields[2]:
            raise ValueError(f"line {number} needs IDs | status | evidence or reason")
        group, status, _ = fields
        if status not in {"clear", "finding", "excluded", "open"}:
            raise ValueError(f"line {number} needs clear, finding, excluded or open")
        for term in group.split(","):
            first, separator, last = term.strip().partition("-")
            last = last if separator else first
            if (first not in keys or last not in keys or first[0] != last[0]
                    or keys.index(first) > keys.index(last)):
                raise ValueError(f"line {number} has an invalid ID or range (use --list)")
            for key in keys[keys.index(first):keys.index(last) + 1]:
                if key in statuses:
                    raise ValueError(f"line {number} repeats {key}")
                statuses[key] = status
    incomplete = False
    for status, label in ((None, "missing"), ("open", "open")):
        group = [key for key in keys if statuses.get(key) == status]
        if group:
            incomplete = True
            print(f"{label}: {', '.join(group)}", file=sys.stderr)
    if incomplete:
        return 1
    print(f"All {len(keys)} categories accounted for. Evidence requires review.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog="stdin example: O1,O3-O5 | clear | workflow lines 1-7")
    parser.add_argument("--list", action="store_true", help="list the bundled categories and exit")
    args = parser.parse_args()
    try:
        titles = inventory()
        if args.list:
            for key, title in titles.items():
                print(key, title)
            return 0
        return check(sys.stdin, list(titles))
    except (OSError, UnicodeError):
        print("Could not read coverage inputs. Check the bundled references and stdin.", file=sys.stderr)
    except ValueError as error:
        print(error, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
