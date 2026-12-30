"""Run python3 scripts/check.py frames.json with {"target_fps":60,"frame_ms":[16,18,33]} per capture. Percentiles use nearest rank. Short captures describe only those samples."""

import argparse
import json
from pathlib import Path
from math import isfinite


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

    fps = number(data["target_fps"])
    frames = data["frame_ms"]
    require(
        fps > 0 and isinstance(frames, list) and frames,
        "need positive FPS and frame samples",
    )
    budget = 1000 / fps
    streak = worst = late = 0
    for ms in frames:
        require(number(ms) > 0, "frame durations must be positive")
        streak = streak + 1 if ms > budget else 0
        worst = max(worst, streak)
        late += ms > budget
    ordered = sorted(frames)
    n = len(frames)
    return {
        "samples": n,
        "budget_ms": budget,
        "over_budget": late,
        "longest_streak": worst,
        "mean_fps": 1000 * n / sum(frames),
        "worst_ms": ordered[-1],
        **{f"p{p}_ms": ordered[(p * n + 99) // 100 - 1] for p in (50, 95, 99)},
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
