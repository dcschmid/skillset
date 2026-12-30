"""Run python3 scripts/check.py runs.json with a list of paired trial objects, e.g. [{"case":"save","before":"fail","after":"pass"}]. Use unique case IDs including seed and repetition. Outcomes are pass or fail."""

import argparse
import json
from pathlib import Path


def require(valid, message):
    if not valid:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(data):
    require(isinstance(data, list) and data, "expected paired trials")
    groups = {k: [] for k in ("fixed", "regressed", "stable", "persistent")}
    seen = set()
    for row in data:
        key = row["case"]
        require(
            isinstance(key, str) and key.strip() and key not in seen,
            "missing or duplicate case ID",
        )
        seen.add(key)
        a, b = row["before"], row["after"]
        require(a in ("pass", "fail") and b in ("pass", "fail"), "invalid outcome")
        label = {
            ("fail", "pass"): "fixed",
            ("pass", "fail"): "regressed",
            ("pass", "pass"): "stable",
            ("fail", "fail"): "persistent",
        }[a, b]
        groups[label].append(key)
    return {
        "pairs": len(data),
        "before_failures": len(groups["fixed"]) + len(groups["persistent"]),
        "after_failures": len(groups["regressed"]) + len(groups["persistent"]),
        **groups,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs=1)
    args = parser.parse_args()
    try:
        print(json.dumps(check(*(load(p) for p in args.files)), allow_nan=False))
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        ImportError,
        ArithmeticError,
    ) as error:
        parser.error(str(error))
