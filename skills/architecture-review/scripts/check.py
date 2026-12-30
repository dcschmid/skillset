"""Run python3 scripts/check.py input.json. Use {"imports":{"ui":["core"],"core":[]},"forbidden":[["core","ui"]]} per edge class. Include leaf nodes. The helper lists cycles and direct forbidden edges in the supplied graph. Inspect transitive coupling separately."""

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

    edges = graph(data["imports"])
    rules = data["forbidden"]
    require(
        isinstance(rules, list)
        and all(
            isinstance(pair, list) and len(pair) == 2 and all(n in edges for n in pair)
            for pair in rules
        ),
        "invalid rule",
    )
    # Iterative Kosaraju traversal keeps long import chains off the call stack.
    seen = set()
    order = []
    for root in edges:
        stack = [(root, False)]
        while stack:
            node, done = stack.pop()
            if done:
                order.append(node)
            elif node not in seen:
                seen.add(node)
                stack.append((node, True))
                stack.extend((n, False) for n in edges[node])
    back = reverse(edges)
    cycles = []
    for root in reversed(order):
        if root not in seen:
            continue
        component = []
        todo = [root]
        while todo:
            node = todo.pop()
            if node in seen:
                seen.remove(node)
                component.append(node)
                todo.extend(back[node])
        if len(component) > 1 or root in edges[root]:
            cycles.append(sorted(component))
    return {
        "cyclic_groups": sorted(cycles),
        "forbidden_direct": [[a, b] for a, b in rules if b in edges[a]],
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
