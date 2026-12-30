import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from check_freshness import check, check_profiles, check_compatibility


class FreshnessTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.skill = self.root / "seo-performance/SKILL.md"
        self.skill.parent.mkdir()
        self.skill.write_text("Active 7.5.5\nHistorical 7.5.4\nPinned 6.0.0\n")
        self.adapter = self.root / "adapter.md"
        self.adapter.write_text("Active 7.5.5")
        self.rules = {"astro": [("seo-performance/SKILL.md", "^Active "), ("adapter.md", "^Active ")]}

    def result(self, probe=None):
        with contextlib.redirect_stdout(io.StringIO()):
            return check(self.root, probe is not None, self.rules, probe)

    def test_history_and_pins(self):
        self.assertEqual(self.result(), 0)
        self.assertEqual(self.result(lambda _: "7.5.5"), 0)

    def test_drift_and_missing_declarations(self):
        for text in ("Active 7.5.4", "", "Active 7.5.5\nActive 7.5.5"):
            self.adapter.write_text(text)
            self.assertEqual(self.result(), 1)

    def test_compatibility_metadata(self):
        rules = [("package", "engines", "node", "adapter.md", r"^Active ([\d.]+) (.+)$")]
        def probe(url):
            self.assertEqual(url, "https://registry.npmjs.org/package/7.5.5")
            return '{"engines":{"node":"^22 || ^24"}}'
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check_compatibility(self.root, False, probe, rules), 1)
            self.adapter.write_text(r"Active 7.5.5 ^22 \|\| ^24")
            self.assertEqual(check_compatibility(self.root, True, probe, rules), 0)
            self.assertEqual(check_compatibility(self.root, True, lambda _: "{}", rules), 2)
            self.adapter.write_text("Active 7.5.5 ^22")
            self.assertEqual(check_compatibility(self.root, True, probe, rules), 1)

    def test_project_inputs(self):
        profile = self.root / "example/profiles/app.md"
        profile.parent.mkdir(parents=True)
        profile.write_text("# Example\nLocal inputs\n\n- `manifest`\n")
        project = self.root / "app"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check_profiles(self.root, self.root), 2)
            project.mkdir()
            self.assertEqual(check_profiles(self.root, self.root), 1)
            (project / "manifest").touch()
            self.assertEqual(check_profiles(self.root, self.root), 0)
            profile.write_text("X\nLocal inputs\n- `../adapter.md`\n")
            self.assertEqual(check_profiles(self.root, self.root), 1)

    def test_advice(self):
        self.skill.write_text("Active 7.5.5\nINP is field-only")
        self.assertEqual(self.result(), 1)

    def test_upstream_change_and_outage(self):
        self.assertEqual(self.result(lambda _: "7.6.0"), 1)

        def offline(_):
            raise TimeoutError()

        self.assertEqual(self.result(offline), 2)


if __name__ == "__main__":
    unittest.main()
