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

    a = {
        "imports": {"ui": ["core"], "core": ["ui", "db"], "db": ["db"]},
        "forbidden": [["core", "ui"]],
    }
    assert run(a) == dict(
        cyclic_groups=[["core", "ui"], ["db"]], forbidden_direct=[["core", "ui"]]
    )
    a["imports"].update(core=["db"], db=[])
    assert not run(a)["cyclic_groups"]
    run(dict(a, forbidden=[["unknown", "db"]]), bad=True)

print("PASS architecture-review CLI")
