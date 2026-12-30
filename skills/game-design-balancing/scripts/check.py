"""Summarize one encounter cohort or project unlock time from economy runs. See README.md."""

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

    require(isinstance(data, dict), "expected an object")
    runs = data["runs"]
    require(isinstance(runs, list) and runs, "empty cohort")
    for trial in runs:
        require(
            number(trial["seconds"]) > 0 and type(trial["won"]) is bool,
            "invalid duration or outcome",
        )
    count = len(runs)
    wins = sum(r["won"] for r in runs)
    mode = data.get("mode", "economy")
    if mode == "encounter":
        require(
            "remaining" not in data
            and not any("earned" in r or "spent" in r for r in runs),
            "mixed encounter and economy data",
        )
        durations = {}
        for label, outcome in (("win", True), ("loss", False)):
            samples = [r["seconds"] for r in runs if r["won"] is outcome]
            durations[label] = median(samples) if samples else None
        return {
            "runs": count,
            "wins": wins,
            "win_rate": wins / count,
            "median_seconds": durations,
        }
    require(mode == "economy", "unknown mode")
    cost = data["remaining"]
    require(type(cost) is int and cost >= 0, "invalid remaining cost")
    net = seconds = 0
    for r in runs:
        for key in ("earned", "spent"):
            require(
                type(r[key]) is int and r[key] >= 0,
                "expected unsigned integer currency",
            )
        seconds += r["seconds"]
        net += r["earned"] - r["spent"]
    attempts = (
        0 if cost == 0 else ((cost * count + net - 1) // net if net > 0 else None)
    )
    return {
        "runs": count,
        "win_rate": wins / count,
        "net_per_minute": 60 * net / seconds,
        "projected_runs": attempts,
        "projected_seconds": attempts * seconds / count
        if attempts is not None
        else None,
        "status": "NO_FINITE_UNLOCK" if attempts is None else "PROJECTED",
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
