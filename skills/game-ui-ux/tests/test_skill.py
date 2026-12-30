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

    a = dict(
        entry="play",
        controls={"play": {"down": "back"}, "back": {"up": "ghost"}, "extra": {}},
    )
    assert run(a) == dict(
        locked_dispatches=[],
        unreachable=["extra"],
        cannot_return=["back"],
        broken=[["back", "up", "ghost"]],
    )
    a["controls"]["back"]["up"] = "play"
    assert run(a)["cannot_return"] == []
    locked = dict(a, locked=["back"], activated=["play"])
    assert not run(locked)["locked_dispatches"]
    assert run(dict(locked, activated=["back"]))["locked_dispatches"] == ["back"]
    run(dict(a, locked=["ghost"]), bad=True)
    run(dict(a, entry="gone"), bad=True)

print("PASS game-ui-ux CLI")
