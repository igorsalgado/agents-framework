"""Check test evidence for the current Git HEAD. This never grants human approval."""

import argparse
import json
from pathlib import Path
import subprocess
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_object(path):
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f"duplicate key: {key}")
            result[key] = value
        return result

    data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
    require(isinstance(data, dict), f"expected JSON object: {path}")
    return data


def identifier(value):
    return isinstance(value, str) and bool(value) and value.strip() == value


def check(unit, required, evidence):
    head = subprocess.check_output(
        ["git", "rev-parse", "--verify", "HEAD"], text=True, stderr=subprocess.PIPE
    ).strip()
    policy = load_object(required)
    report = load_object(evidence)
    require(identifier(unit) and policy.get("unit") == report.get("unit") == unit,
            "missing or mismatched unit")
    require(report.get("commit") == head, f"expected commit {head}")
    ids = policy.get("required")
    require(isinstance(ids, list) and ids and all(map(identifier, ids)),
            "expected a non-empty list of required scenario IDs")
    require(len(set(ids)) == len(ids), "duplicate required ID")
    rows = report.get("scenarios")
    require(isinstance(rows, list), "expected scenarios list")
    root = evidence.resolve().parent
    statuses = {}
    for row in rows:
        require(isinstance(row, dict), "expected scenario object")
        name = row.get("id")
        require(identifier(name) and name not in statuses, "invalid or duplicate scenario ID")
        status = row.get("status")
        require(status in ("pass", "fail", "blocked"), f"{name}: invalid status")
        ref = row.get("evidence")
        require(identifier(ref) and not Path(ref).anchor, f"{name}: expected relative path")
        log = (root / ref).resolve()
        require(root in log.parents and log.is_file() and log.stat().st_size > 0
                and log not in (required.resolve(), evidence.resolve()),
                f"{name}: missing, empty or invalid evidence")
        statuses[name] = status
    missing = set(ids) - statuses.keys()
    require(not missing, f"missing scenarios: {sorted(missing)}")
    for status in ("fail", "blocked"):
        affected = [name for name, result in statuses.items() if result == status]
        if affected:
            return status, ", ".join(affected)
    return "pass", f"{unit} {head} ({len(rows)} scenarios)"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--unit", required=True)
    parser.add_argument("--required", required=True, type=Path, help="trusted scenario policy JSON")
    parser.add_argument("--evidence", required=True, type=Path, help="test report JSON")
    args = parser.parse_args()
    try:
        status, detail = check(args.unit, args.required, args.evidence)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        status, detail = "blocked", str(error)
    print(f"{status}: {detail}")
    return {"pass": 0, "fail": 1, "blocked": 2}[status]


if __name__ == "__main__":
    sys.exit(main())
