"""Exercise the installed CLI with disposable fixtures."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile

cli = Path(__file__).resolve().parents[1] / "scripts/check.py"

try:
    from PIL import Image
except ImportError:
    print("SKIP Pillow unavailable")
    sys.exit(0)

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

    a = Image.new("RGBA", (4, 3), "red")
    b = a.copy()
    assert run(a, b)["box"] is None
    b.putpixel((3, 1), (255, 0, 0, 128))
    b.putpixel((1, 2), (254, 0, 0, 255))
    r = run(a, b)
    assert (
        r["box"] == [1, 1, 4, 3]
        and r["changed_pixels"] == 2
        and r["max_channel_delta"] == 127
    )
    run(a, b.resize((2, 2)), bad=True)

print("PASS visual-regression-qa CLI")
