"""Validate routing and publishing references independently of any studio."""
import re
import subprocess
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
ROUTER = SKILL.parent / "skill-orchestrator/scripts/skill-orchestrator"


class ArticleSkillTests(unittest.TestCase):
    def test_references_are_packaged(self):
        body = (SKILL / "SKILL.md").read_text()
        references = re.findall(r"\((references/[^)]+)\)", body)
        self.assertEqual(len(set(references)), 7)
        self.assertTrue(all((SKILL / path).is_file() for path in references))

    def test_history_as_subject_remains_an_article(self):
        route = subprocess.check_output([ROUTER, "route",
            "Schreibe einen recherchierten Artikel über die Geschichte des Heavy Metal."], text=True)
        self.assertIn("article-writing", route)
        self.assertIn("human-writing", route)
        self.assertNotIn("story-writing", route)
