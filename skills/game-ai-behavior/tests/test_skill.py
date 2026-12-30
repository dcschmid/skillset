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

    a = dict(allowed={"A": ["B"], "B": []}, trace=["A", "A", "B", "B", "A"])
    r = run(a)
    assert (
        r["transitions"] == 2
        and r["returns_at"] == [4]
        and r["illegal"] == [dict(sample=4, to="A", **{"from": "B"})]
    )
    assert not run(dict(a, trace=["A", "B"]))["illegal"]
    run(dict(a, trace=[]), bad=True)
    run(dict(a, trace=["X"]), bad=True)

print("PASS game-ai-behavior CLI")
