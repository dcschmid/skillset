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

    assert not run(["art/icon.png", "bin/game"])["issues"]
    for cases in (
        ["aux.txt"],
        ["COM¹.cfg"],
        ["A/b", "a/c"],
        ["ä", "a\u0308"],
        ["file", "file/child"],
        ["../file"],
        ["a."],
        ["a:b"],
    ):
        assert run(cases)["issues"], cases
    run([], bad=True)

print("PASS cross-platform-compatibility CLI")
