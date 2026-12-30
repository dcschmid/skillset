"""Check directed level connectivity from one start to a finish or multiple goals. See README.md for JSON examples."""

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

    edges = graph(data["edges"])
    start = data["start"]
    require(start in edges, "unknown start")
    require(("finish" in data) != ("goals" in data), "supply either finish or goals")
    legacy = "finish" in data
    goals = [data["finish"]] if legacy else data["goals"]
    require(
        isinstance(goals, list) and goals and all(g in edges for g in goals),
        "invalid goals",
    )
    if legacy:
        require(
            start != goals[0] and not edges[goals[0]],
            "need distinct start and terminal finish",
        )
    gates = data.get("required", [])
    require(
        isinstance(gates, list) and all(g in edges for g in gates),
        "unknown required node",
    )

    visited = reachable(edges, start)
    backward = reverse(edges)
    good = set()
    for goal in goals:
        if goal not in good:
            good.update(reachable(backward, goal))
    result = {
        "trapped": sorted(visited - good),
        "unreachable": sorted(set(edges) - visited),
    }
    bypass = {goal: [] for goal in goals}
    for gate in gates:
        without = reachable(edges, start, gate)
        for goal in bypass:
            if goal in without:
                bypass[goal].append(gate)
    if legacy:
        result.update(finish_reachable=goals[0] in visited, bypassable=bypass[goals[0]])
    else:
        result.update(
            reachable_goals=sorted(set(goals) & visited),
            unreachable_goals=sorted(set(goals) - visited),
            bypassable_by_goal=bypass,
        )
    return result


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
