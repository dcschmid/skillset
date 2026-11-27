"""Validate routing and story workflow evidence independently of any studio."""
import re
import subprocess
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
ROUTER = SKILL.parent / "skill-orchestrator/scripts/skill-orchestrator"


class StorySkillTests(unittest.TestCase):
    def test_references_are_packaged(self):
        body = (SKILL / "SKILL.md").read_text()
        references = re.findall(r"\((references/[^)]+)\)", body)
        self.assertEqual(len(set(references)), 9)
        self.assertTrue(all((SKILL / path).is_file() for path in references))

    def test_route_composes_or_selects_the_narrative_lane(self):
        draft = subprocess.check_output([ROUTER, "route", "Schreibe einen Roman über eine Wüstenfähre."], text=True)
        audit = subprocess.check_output([ROUTER, "route", "Check the chapter for continuity."], text=True)
        self.assertIn("story-writing", draft)
        self.assertIn("human-writing", draft)
        self.assertIn("story-writing", audit)
        self.assertNotIn("human-writing", audit)
        self.assertNotIn("article-writing", draft)


class SkillContractTests(unittest.TestCase):
    def test_frontmatter_is_valid_and_names_the_directory(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        block = re.match(r"---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(block)
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed")
        meta = yaml.safe_load(block.group(1))
        self.assertEqual(meta["name"], SKILL.name)
        self.assertTrue(meta["description"].strip())

    def test_every_reference_is_linked_from_skill_md(self):
        body = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        orphans = [f.name for f in (SKILL / "references").glob("*.md")
                   if f"references/{f.name}" not in body]
        self.assertEqual(orphans, [])

    def test_when_to_use_names_what_it_is_not_for(self):
        body = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("## When to use", body)
        self.assertIn("Do not use", body)


if __name__ == "__main__":
    unittest.main()
