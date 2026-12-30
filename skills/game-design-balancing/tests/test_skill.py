"""Exercise the installed CLI with disposable fixtures."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile

cli = Path(__file__).resolve().parents[1] / "scripts/check.py"

with tempfile.TemporaryDirectory() as tmp:

    def run(*values, bad=False):
        paths = []
        for idx, value in enumerate(values):
            p = Path(tmp) / str(idx)
            if hasattr(value, "save"):
                value.save(p, format="PNG")
            else:
                p.write_text(json.dumps(value))
            paths.append(p)
        proc = subprocess.run(
            [sys.executable, cli, *paths], capture_output=True, text=True, timeout=20
        )
        assert proc.returncode == (2 if bad else 0), proc.stderr
        if not bad:
            return json.loads(proc.stdout)

    win = dict(seconds=12, won=True)
    loss = dict(seconds=8, won=False)
    r = run(dict(mode="encounter", runs=[win, loss, dict(win, seconds=20)]))
    assert r["win_rate"] == 2 / 3 and r["median_seconds"] == {"win": 16, "loss": 8}
    assert run(dict(mode="encounter", runs=[loss]))["median_seconds"]["win"] is None
    run(dict(mode="encounter", runs=[win], remaining=1), bad=True)
    run(dict(mode="unknown", runs=[win]), bad=True)
    a = dict(earned=8, spent=2, seconds=60, won=True)
    b = dict(earned=0, spent=2, seconds=30, won=False)
    r = run(dict(remaining=7, runs=[a, b]))
    assert (
        r["projected_runs"] == 4
        and r["win_rate"] == 0.5
        and r["projected_seconds"] == 180
    )
    assert run(dict(remaining=1, runs=[b]))["status"] == "NO_FINITE_UNLOCK"
    assert run(dict(remaining=0, runs=[b]))["projected_runs"] == 0
    run(dict(remaining=1, runs=[dict(a, seconds=0)]), bad=True)

print("PASS game-design-balancing CLI")
