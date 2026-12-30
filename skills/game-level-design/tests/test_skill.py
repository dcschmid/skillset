"""Exercise the installed CLI with disposable fixtures."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile

cli = Path(__file__).resolve().parents[1] / "scripts/check.py"

with tempfile.TemporaryDirectory() as tmp:

    def run(value, bad=False):
        path = Path(tmp) / "input.json"
        path.write_text(json.dumps(value))
        proc = subprocess.run(
            [sys.executable, cli, path], capture_output=True, text=True, timeout=20
        )
        assert proc.returncode == (2 if bad else 0), proc.stderr
        if not bad:
            return json.loads(proc.stdout)

    a = dict(
        edges={"a": ["b", "c", "d"], "b": ["c"], "c": [], "d": ["d"]},
        start="a",
        finish="c",
        required=["b"],
    )
    r = run(a)
    assert r["bypassable"] == ["b"] and r["trapped"] == ["d"] and r["finish_reachable"]
    a["edges"]["a"] = ["b"]
    assert run(a)["bypassable"] == []
    a["edges"]["a"] = ["d"]
    assert not run(a)["finish_reachable"]
    run(dict(a, required=["x"]), bad=True)

    hub = dict(
        edges={
            "hub": ["key", "forest", "pit"],
            "key": ["vault"],
            "vault": ["hub"],
            "forest": ["hub"],
            "pit": ["pit"],
            "island": [],
        },
        start="hub",
        goals=["vault", "forest", "island"],
        required=["key"],
    )
    r = run(hub)
    assert r["reachable_goals"] == ["forest", "vault"]
    assert r["unreachable_goals"] == ["island"] and r["trapped"] == ["pit"]
    assert r["bypassable_by_goal"] == {"forest": ["key"], "vault": [], "island": []}
    assert (
        run(dict(edges={"a": ["b"], "b": ["a"]}, start="a", goals=["a"]))["trapped"]
        == []
    )
    for invalid in ([], ["unknown"], "vault"):
        run(dict(hub, goals=invalid), bad=True)
    run(dict(hub, finish="vault"), bad=True)
    run(dict(a, finish="b"), bad=True)

print("PASS game-level-design CLI")
