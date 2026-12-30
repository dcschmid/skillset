"""Run python3 scripts/check.py input.json. Use {"allowed":{"follow":["pass"],"pass":["follow"]},"trace":["follow","pass","follow"]} for one agent in tick order. Consecutive identical states are dwell samples. A return pattern is a lead to inspect, never proof of a fault."""

import argparse
import json
from pathlib import Path


def graph(raw):
    require(isinstance(raw, dict) and raw, "expected nonempty adjacency map")
    for node, targets in raw.items():
        require(
            node.strip() and isinstance(targets, list), "invalid node or adjacency list"
        )
        require(all(isinstance(t, str) and t in raw for t in targets), "unknown target")
    return raw


def require(valid, message):
    if not valid:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(data):

    allowed = graph(data["allowed"])
    trace = data["trace"]
    require(
        isinstance(trace, list) and trace and all(x in allowed for x in trace),
        "invalid or empty trace",
    )
    illegal = []
    returns = []
    changes = [trace[0]]
    for i, state in enumerate(trace[1:], 1):
        previous = changes[-1]
        if state == previous:
            continue
        if state not in allowed[previous]:
            illegal.append({"sample": i, "from": previous, "to": state})
        if len(changes) > 1 and changes[-2] == state:
            returns.append(i)
        changes.append(state)
    return {
        "samples": len(trace),
        "transitions": len(changes) - 1,
        "illegal": illegal,
        "returns_at": returns,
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
