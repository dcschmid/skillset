"""Run python3 scripts/check.py replay.json with {"required":["start","finish"],"observed":["start","lap","finish"]}. Use one ordered trace per run. Extra events are allowed. Inspect forbidden transitions and values separately."""

import argparse
import json
from pathlib import Path


def require(valid, message):
    if not valid:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(data):

    required, observed = data["required"], data["observed"]
    require(
        isinstance(required, list) and required and isinstance(observed, list),
        "expected required and observed lists",
    )
    require(
        all(isinstance(e, str) and e.strip() for e in required + observed),
        "invalid event",
    )
    matched = []
    for i, event in enumerate(observed):
        if len(matched) < len(required) and event == required[len(matched)]:
            matched.append(i)
    remaining = required[len(matched) :]
    return {
        "matched_indices": matched,
        "unconfirmed_suffix": remaining,
        "ordered": not remaining,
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
