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

    a = dict(dependencies={"lib": "^1"}, engines={"node": "22"})
    b = dict(devDependencies={"lib": "^1"}, engines={"node": "24"})
    r = run(a, b)
    assert (
        len(r) == 3
        and r[0]["after"] is None
        and r[1]["before"] is None
        and r[2]["after"] == "24"
    )
    assert run(a, a) == []
    run(a, dict(dependencies=[]), bad=True)

print("PASS dependency-maintenance CLI")
