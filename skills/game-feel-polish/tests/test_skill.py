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

    a = dict(input=3, simulation=9, visible=20)
    r = run([a, dict(a, visible=None)])
    assert r["incomplete"] == 1 and r["median_ms"] == {
        "input_to_sim": 6,
        "sim_to_visible": 11,
        "total": 17,
    }
    assert run([dict(a, simulation=None, visible=None)])["median_ms"]["total"] is None
    run([dict(a, visible=0)], bad=True)

print("PASS game-feel-polish CLI")
