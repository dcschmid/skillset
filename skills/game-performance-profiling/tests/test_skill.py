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

    r = run(dict(target_fps=50, frame_ms=[20, 21, 30, 10, 35]))
    assert r["over_budget"] == 3 and r["longest_streak"] == 2 and r["p50_ms"] == 21
    assert run(dict(target_fps=60, frame_ms=list(range(1, 101))))["p99_ms"] == 99
    for ms in ([], [0], [True], [float("nan")]):
        run(dict(target_fps=60, frame_ms=ms), bad=True)

print("PASS game-performance-profiling CLI")
