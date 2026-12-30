"""Run python3 scripts/check.py input.json. Use {"entry":"play","controls":{"play":{"down":"back"},"back":{"up":"play"}}} per active screen. List visible focusable controls. Optional arrays locked and activated identify focusable locked items and observed command dispatches. Return reachability uses modeled directional edges. Test cancel and restoration separately."""

import argparse
import json
from pathlib import Path


def reachable(edges, start, blocked=None):
    seen = set()
    todo = [start]
    while todo:
        node = todo.pop()
        if node != blocked and node not in seen:
            seen.add(node)
            todo.extend(edges[node])
    return seen


def reverse(edges):
    result = {k: [] for k in edges}
    for node, targets in edges.items():
        for target in targets:
            result[target].append(node)
    return result


def require(valid, message):
    if not valid:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check(data):

    controls = data["controls"]
    start = data["entry"]
    require(isinstance(controls, dict) and start in controls, "missing entry")
    edges = {}
    broken = []
    for node, actions in controls.items():
        require(isinstance(actions, dict) and node.strip(), "invalid control")
        edges[node] = []
        for action, target in actions.items():
            require(
                action.strip() and isinstance(target, str) and target.strip(),
                "invalid action or destination",
            )
            if target in controls:
                edges[node].append(target)
            else:
                broken.append([node, action, target])
    locked = data.get("locked", [])
    activated = data.get("activated", [])
    for values in (locked, activated):
        require(
            isinstance(values, list) and all(v in controls for v in values),
            "invalid control IDs",
        )
    visited = reachable(edges, start)
    return {
        "locked_dispatches": sorted(set(locked).intersection(activated)),
        "unreachable": sorted(set(edges) - visited),
        "cannot_return": sorted(visited - reachable(reverse(edges), start)),
        "broken": broken,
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
