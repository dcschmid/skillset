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

    row = dict(
        build="b", target="linux", gate="launch", status="PASS", evidence="launch.log"
    )
    a = dict(build="b", required={"linux": ["launch"]}, results=[row])
    assert run(a)["status"] == "REVIEW_REQUIRED"
    (Path(tmp) / "launch.log").write_text("started")
    assert run(a)["status"] == "EVIDENCE_PRESENT"
    assert run(dict(a, results=[dict(row, build="old")]))["unverified"] == [
        ["linux", "launch"]
    ]
    assert run(dict(a, results=[dict(row, status="FAIL")]))["status"] == "FAIL"
    run(dict(a, results=[row, row]), bad=True)
    run(dict(a, results=[dict(row, evidence="../bad")]), bad=True)

print("PASS game-release-engineering CLI")
