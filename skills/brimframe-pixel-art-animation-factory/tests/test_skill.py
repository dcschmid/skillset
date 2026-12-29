"""Exercise the installed validator CLI without touching production assets."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


class AssetTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        frame = self.root / "pilot__idle__s__000.png"
        image = Image.new("RGBA", (2, 2))
        image.putpixel((1, 1), (255, 255, 255, 255))
        image.save(frame)
        self.data = json.loads((ROOT / "templates/asset-manifest.json").read_text())
        self.data.update(asset_id="pilot", canvas=[2, 2], anchor=[1, 1],
                         master=frame.name, required_directions=["s"],
                         master_sha256=hashlib.sha256(frame.read_bytes()).hexdigest(),
                         provenance=dict(creator="test", license="fixture",
                                         source="generated", commercial_use_reviewed=True))
        self.data["clips"][0]["frames"] = [frame.name]

    def check_cli(self, code, message):
        path = self.root / "manifest.json"
        path.write_text(json.dumps(self.data))
        result = subprocess.run([sys.executable, ROOT / "scripts/validate_asset.py", path],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        self.assertIn(message, result.stdout)

    def test_valid(self):
        self.check_cli(0, "PASS: structural checks only")

    def test_incomplete(self):
        self.data["required_directions"].append("n")
        self.check_cli(1, "missing required clip")

    def test_master(self):
        self.data["master_sha256"] = "0" * 64
        self.check_cli(1, "SHA-256 mismatch")

    def test_escape(self):
        self.data["clips"][0]["frames"] = ["../outside.png"]
        self.check_cli(1, "path outside asset folder")

    def test_unreviewed(self):
        self.data["provenance"]["commercial_use_reviewed"] = False
        self.check_cli(1, "provenance not documented")


if __name__ == "__main__":
    unittest.main()
