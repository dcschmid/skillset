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
        self.assertEqual(len(set(references)), 8)
        self.assertTrue(all((SKILL / path).is_file() for path in references))

    def test_source_policy_entries_state_scope_and_never_promote_press(self):
        import json
        policy = json.loads((SKILL / "assets/source-policy.json").read_text())
        for domain, rule in policy["origins"].items():
            self.assertTrue(rule["scope"].strip(), domain)
            self.assertIn(rule["kind"], ("official", "specialist", "primary", "community"), domain)
            if rule["kind"] in ("specialist", "community"):
                self.assertFalse(rule["primary"], domain)

    def test_history_as_subject_remains_an_article(self):
        route = subprocess.check_output([ROUTER, "route",
            "Schreibe einen recherchierten Artikel über die Geschichte des Heavy Metal."], text=True)
        self.assertIn("article-writing", route)
        self.assertIn("human-writing", route)
        self.assertNotIn("story-writing", route)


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
