"""Run python3 scripts/check.py taps.json on aligned millisecond timestamps, e.g. [{"input":0,"simulation":8,"visible":24}]. Use null for a missed response. Supply one device and variant per file."""

import argparse
import json
from pathlib import Path
from math import isfinite
from statistics import median


def require(valid, message):
    if not valid:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def number(value):
    require(
        type(value) in (float, int) and isfinite(value) and value >= 0,
        "expected finite nonnegative number",
    )
    return value


def check(data):
    require(isinstance(data, list) and data, "expected nonempty trials")
    samples = []
    missing = 0
    for row in data:
        start = number(row["input"])
        sim, visible = row["simulation"], row["visible"]
        if sim is None:
            require(visible is None, "visible response without simulation")
            missing += 1
            continue
        require(number(sim) >= start, "simulation before input")
        if visible is None:
            missing += 1
            continue
        require(number(visible) >= sim, "visibility before simulation")
        samples.append((sim - start, visible - sim, visible - start))
    return {
        "trials": len(data),
        "incomplete": missing,
        "median_ms": {
            label: median(x[i] for x in samples) if samples else None
            for i, label in enumerate(("input_to_sim", "sim_to_visible", "total"))
        },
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
