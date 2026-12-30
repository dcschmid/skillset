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

    trace = dict(
        required=["start", "lap", "lap", "finish"], observed=["start", "lap", "finish"]
    )
    assert run(trace)["unconfirmed_suffix"] == ["lap", "finish"]
    assert run(dict(trace, observed=["start", "lap", "pit", "lap", "finish"]))[
        "matched_indices"
    ] == [0, 1, 3, 4]
    run(dict(trace, required=[]), bad=True)

print("PASS game-qa-playtesting CLI")
