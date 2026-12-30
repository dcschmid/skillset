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

    a = Image.new("RGBA", (3, 1))
    a.putpixel((1, 0), (255, 0, 0, 100))
    a.putpixel((2, 0), (0, 0, 255, 50))
    r = run(a, a)
    assert r["candidate"]["visible_bounds"] == [1, 0, 3, 1] and r["reference"][
        "mean_rgb"
    ] == [170, 0, 85]
    assert r["status"] == "VISUAL_REVIEW_REQUIRED"
    run(a, Image.new("RGBA", (1, 1)), bad=True)

print("PASS art-direction-consistency CLI")
