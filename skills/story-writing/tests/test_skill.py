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
