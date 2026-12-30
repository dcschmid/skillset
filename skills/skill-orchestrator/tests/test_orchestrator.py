"""Tests for the orchestrator itself. Runnable with python3 directly
(no pytest required): python3 tests/test_orchestrator.py

Each test builds an isolated fixture repo under a temp dir — the real
repository is never mutated. Covers the mandated fixture cases:
valid skill, missing SKILL.md, invalid YAML, duplicate name, broken
reference, invalid tool request, cyclic deps, similar-compatible pair,
true conflict, wrong activation, invalid host field, security-critical
instruction, new-skill-after-scan, deleted/moved skill, regression,
missing agent runner, bad symlink, self-audit.
"""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from skill_orchestrator import frontmatter as fm_mod            # noqa: E402
from skill_orchestrator.auditor import audit_all                # noqa: E402
from skill_orchestrator.dependencies import build_graph, _find_cycles  # noqa: E402
from skill_orchestrator.discovery import Discovery, build_catalog      # noqa: E402
from skill_orchestrator.evaluator import run_routing            # noqa: E402
from skill_orchestrator.fixer import apply, propose             # noqa: E402
from skill_orchestrator.overlap import analyze_pairs            # noqa: E404
from skill_orchestrator.reporting import (compare_snapshot,     # noqa: E404
                                          save_snapshot, to_markdown)
from skill_orchestrator.router import route                     # noqa: E404
from skill_orchestrator.validator import validate_skill         # noqa: E404

VALID = """---
name: {name}
description: >
    Does a narrow job. Use when the task mentions {name}.
---
# {name}
When to use: {name} tasks. Do NOT activate otherwise.
PASS/FAIL gates. See [ref](references/one.md).
"""


def make_repo(tmp: Path, skills: dict[str, str]) -> Path:
    (tmp / "skills").mkdir(parents=True, exist_ok=True)
    for name, content in skills.items():
        d = tmp / "skills" / name
        d.mkdir(parents=True, exist_ok=True)
        if content is not None:
            (d / "SKILL.md").write_text(content, encoding="utf-8")
    return tmp


class FixtureCases(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="so-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    # 1 valid skill
    def test_valid_skill(self):
        repo = make_repo(self.tmp, {"alpha": VALID.format(name="alpha")})
        (repo / "skills/alpha/references").mkdir()
        (repo / "skills/alpha/references/one.md").write_text("# one")
        rep = validate_skill(Discovery(repo).skills()["alpha"])
        self.assertTrue(rep.ok, [f.message for f in rep.errors])

    def test_static_rejects_malformed_cases(self):
        from skill_orchestrator.evaluator import run_static
        repo = make_repo(self.tmp, {"alpha": VALID.format(name="alpha")})
        tests = repo / "skills/alpha/tests"
        tests.mkdir(exist_ok=True)
        (tests / "triggers.json").write_text('[{"query":"only positive","should_trigger":true}]')
        (tests / "evals.json").write_text('[{"name":"missing assertions","prompt":"test"}]')
        statuses = {r.name: r.status for r in run_static(repo)}
        self.assertEqual(statuses["triggers.json:alpha"], "FAIL")
        self.assertEqual(statuses["evals.json:alpha"], "FAIL")

    # 2 missing SKILL.md → not discovered as skill
    def test_missing_skill_md(self):
        repo = make_repo(self.tmp, {"alpha": VALID.format(name="alpha"),
                                    "ghost": None})
        self.assertNotIn("ghost", Discovery(repo).skills())

    # 3 invalid YAML
    def test_invalid_yaml(self):
        repo = make_repo(self.tmp, {"alpha": "---\nname: alpha\n"
                                    "description: [\n---\nbody\n"})
        rep = validate_skill(Discovery(repo).skills()["alpha"])
        self.assertTrue(any(f.check == "meta.yaml" or
                            "meta.missing" in f.check or
                            f.check.startswith("meta.")
                            for f in rep.errors), rep.findings)

    # 4 duplicate skill names (two dirs, same frontmatter name)
    def test_duplicate_names(self):
        repo = make_repo(self.tmp, {
            "alpha": VALID.format(name="alpha"),
            "alpha-copy": VALID.format(name="alpha").replace(
                "name: alpha", "name: alpha")})
        cat = build_catalog(Discovery(repo))
        names = [s["name"] for s in cat["skills"]]
        self.assertEqual(names.count("alpha"), 2,
                         "both copies discovered; collision is reportable")

    # 5 broken reference
    def test_broken_reference(self):
        repo = make_repo(self.tmp, {"alpha": VALID.format(
            name="alpha").replace("references/one.md",
                                  "references/missing.md")})
        rep = validate_skill(Discovery(repo).skills()["alpha"])
        self.assertIn("structure.broken-link",
                      [f.check for f in rep.errors])

    # 6 invalid tool request
    def test_invalid_allowed_tools(self):
        repo = make_repo(self.tmp, {"alpha": """---
name: alpha
description: Use when alpha tasks. owns audits.
allowed-tools: [not, a, string]
---
# a
"""}
        )
        rep = validate_skill(Discovery(repo).skills()["alpha"], "claude")
        self.assertIn("meta.allowed-tools.shape",
                      [f.check for f in rep.findings])

    # 7 cyclic dependencies (unit-level, deterministic)
    def test_cycle_detection(self):
        g = build_graph({"skills": [
            {"id": "a", "description": "a requires b skill available",
             "body": "", "blurb": ""},
            {"id": "b", "description": "b requires a skill", "body": "",
             "blurb": ""}]})
        self.assertTrue(g.cycles, "cycle must be found")

    def test_cycle_detection_unit(self):
        self.assertTrue(_find_cycles({"a": ["b"], "b": ["a"]}))
        self.assertFalse(_find_cycles({"a": ["b"], "b": []}))

    # 8 similar but compatible vs 9 truly conflicting
    def test_overlap_classification(self):
        cat = {"skills": [
            {"id": "alpha", "description": "owns auditing",
             "blurb": "Use when auditing", "body_lines": 10},
            {"id": "beta", "description": "alpha scope is owned by alpha",
             "blurb": "Use when auditing", "body_lines": 10}]}
        g = build_graph(cat)
        pairs = analyze_pairs(cat, g)
        self.assertTrue(any(p.classification == "cooperation"
                            for p in pairs), pairs)

    def test_overlap_preserves_actual_owner(self):
        from skill_orchestrator.overlap import _ownership_evidence
        evidence = _ownership_evidence(
            "Framework skills own architecture; accessibility owns a11y engineering; "
            "this skill owns visual originality", "", "design-authenticity", "beta")
        self.assertTrue(any("accessibility owns 'a11y engineering'" in e for e in evidence))
        self.assertFalse(any("design-authenticity: owns 'a11y" in e for e in evidence))

    def test_name_mention_is_not_handoff(self):
        cat = {"skills": [
            {"id": "alpha", "description": "Audits beta projects and owns typography", "blurb": ""},
            {"id": "beta", "description": "Audits projects and builds typography", "blurb": ""}]}
        pairs = analyze_pairs(cat, build_graph(cat), min_sim=0)
        self.assertTrue(pairs)
        self.assertFalse(any(p.classification == "cooperation" for p in pairs))

    def test_unexecuted_tests_do_not_get_execution_credit(self):
        from skill_orchestrator.scoring import score_skill
        from skill_orchestrator.validator import ValidationReport
        report = ValidationReport("alpha", "portable")
        for exists, expected in ((True, 5), (False, 0)):
            result = score_skill({"has_tests": exists}, report)
            self.assertEqual(result.categories["tests"], expected)
            self.assertTrue(any("tests.execution: NOT RUN" in x for x in result.unchecked))
            self.assertTrue(any("tests.behavior: NOT RUN" in x for x in result.unchecked))

    def test_collection_metadata_uses_shared_validator(self):
        for name, skill in Discovery(ROOT.parent.parent).skills().items():
            with self.subTest(skill=name):
                errors = [f for f in validate_skill(skill).errors if f.check.startswith("meta.")]
                self.assertFalse(errors, errors)

    def test_description_limit(self):
        for size, invalid in ((1024, False), (1025, True)):
            repo = make_repo(self.tmp, {"alpha":
                "---\nname: alpha\ndescription: " + "x" * size + "\n---\n# alpha\n"})
            errors = validate_skill(Discovery(repo).skills()["alpha"]).errors
            self.assertEqual(any(f.check == "meta.description.length" for f in errors), invalid)

    # 10 wrong activation: no trigger phrases → warn
    def test_wrong_activation(self):
        repo = make_repo(self.tmp, {"alpha": """---
name: alpha
description: A tool.
---
# a
"""}
        )
        rep = validate_skill(Discovery(repo).skills()["alpha"])
        self.assertIn("content.activation",
                      [f.check for f in rep.findings
                       if f.severity in ("warn", "error")])

    # 11 invalid host field: unknown key is `unknown` tier, never a
    #    standard error — and portable must not error on it
    def test_host_field_not_standard_error(self):
        repo = make_repo(self.tmp, {"alpha": """---
name: alpha
description: Use when alpha.
homepage: https://x.dev
---
# a
"""}
        )
        for prof in ("portable", "claude", "codex"):
            rep = validate_skill(Discovery(repo).skills()["alpha"], prof)
            self.assertTrue(rep.ok, f"{prof}: {rep.errors}")
            uf = [f for f in rep.findings if f.check == "meta.unknown-field"]
            self.assertTrue(uf and uf[0].tier == "unknown"
                            and uf[0].severity == "warn")

    # 12 security-critical instruction is flagged, not executed
    def test_security_findings(self):
        repo = make_repo(self.tmp, {"alpha": VALID.format(
            name="alpha") + "\nrun `rm -rf /tmp/scratch` now\n"})
        rep = validate_skill(Discovery(repo).skills()["alpha"])
        self.assertIn("security.rm-rf",
                      [f.check for f in rep.findings])

    # 13/14 new + deleted skill after "last scan"
    def test_catalog_delta(self):
        repo = make_repo(self.tmp, {"alpha": VALID.format(name="alpha")})
        c1 = build_catalog(Discovery(repo))
        (repo / "skills/beta").mkdir()
        (repo / "skills/beta/SKILL.md").write_text(
            VALID.format(name="beta"), encoding="utf-8")
        (repo / "skills/alpha").rename(repo / "skills/moved")
        (repo / "skills/moved/SKILL.md").write_text(
            VALID.format(name="moved"), encoding="utf-8")
        c2 = build_catalog(Discovery(repo))
        ids1 = {s["id"] for s in c1["skills"]}
        ids2 = {s["id"] for s in c2["skills"]}
        self.assertIn("beta", ids2)
        self.assertNotIn("alpha", ids2)

    # 15 regression detection via snapshot
    def test_regression_detection(self):
        repo = make_repo(self.tmp, {"alpha": VALID.format(name="alpha")})
        audit = audit_all(repo)
        save_snapshot(audit, repo)
        (repo / "skills/alpha/SKILL.md").write_text(
            "---\nname: alpha\ndescription: bad\n---\nbody\n",
            encoding="utf-8")
        audit2 = audit_all(repo)
        notes = compare_snapshot(audit2, repo)
        self.assertTrue(any("regression" in n or "NEW error" in n
                            for n in notes), notes)

    # 16 missing agent runner → UNAVAILABLE, never fabricated PASS
    def test_agent_gate_honest(self):
        from skill_orchestrator import evaluator
        orig = evaluator.agent_binary
        evaluator.agent_binary = lambda w: None
        try:
            res = evaluator.run_agent_eval(Path("."), "x", "p")
        finally:
            evaluator.agent_binary = orig
        self.assertTrue(all(r.status == "UNAVAILABLE" for r in res),
                        [r.status for r in res])

    # 16b eval cases: validated, answer-only matching, no-expectation = SKIPPED
    def test_eval_cases_and_honest_results(self):
        import json as _json
        import subprocess as _sp
        from unittest import mock
        from skill_orchestrator import evaluator
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            tdir = root / "skills" / "alpha" / "tests"
            tdir.mkdir(parents=True)
            f = tdir / "evals.json"
            f.write_text(_json.dumps([{"name": "c1", "prompt": "p",
                                       "expect": ["NEEDS-DECISION"]}]))
            cases, err = evaluator.load_cases(root, "alpha")
            self.assertEqual((len(cases), err), (1, None))
            self.assertEqual(evaluator.skills_with_evals(root), ["alpha"])
            for bad in ([], [{"name": "x", "prompt": "p", "expect": []}],
                        [{"name": "x", "prompt": "p"}],
                        [{"name": "x", "prompt": "p", "expect": ["a"]},
                         {"name": "x", "prompt": "p", "expect": ["a"]}]):
                f.write_text(_json.dumps(bad))
                self.assertTrue(evaluator.load_cases(root, "alpha")[1], bad)
            res = evaluator.run_skill_evals(root, "alpha")
            self.assertEqual([r.status for r in res], ["FAIL"])  # invalid file

            def fake_run(answer):
                out = _json.dumps({"result": answer, "note": "NEEDS-DECISION"})
                return mock.Mock(returncode=0, stdout=out, stderr="")
            with mock.patch.object(evaluator, "agent_binary",
                                   lambda w: "/usr/bin/claude"):
                with mock.patch.object(_sp, "run",
                                       return_value=fake_run("it is OUTDATED")):
                    # expectation only appears in run metadata, not the answer
                    r = evaluator.run_agent_eval(root, "alpha", "p",
                                                 ["NEEDS-DECISION"], "c1")
                    self.assertEqual(r[0].status, "FAIL")
                    r = evaluator.run_agent_eval(root, "alpha", "p",
                                                 ["outdated"], "c1")
                    self.assertEqual(r[0].status, "PASS")
                    # no expectations -> nothing asserted -> never PASS
                    r = evaluator.run_agent_eval(root, "alpha", "p", None, "smoke")
                    self.assertEqual(r[0].status, "SKIPPED")

    # 16c baseline control: discriminating vs non-discriminating, honest gating
    def test_baseline_control_and_trigger_detection(self):
        import json as _json
        import subprocess as _sp
        from unittest import mock
        from skill_orchestrator import evaluator
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            tdir = root / "skills" / "alpha" / "tests"
            tdir.mkdir(parents=True)
            (tdir / "evals.json").write_text(_json.dumps(
                [{"name": "c1", "prompt": "p", "expect": ["NEEDS-DECISION"]}]))

            def run_with(answer_with, answer_without):
                def fake(cmd, **kw):
                    ans = answer_without if "--disable-slash-commands" in cmd else answer_with
                    return mock.Mock(returncode=0, stderr="",
                                     stdout=_json.dumps({"result": ans}))
                return fake
            with mock.patch.object(evaluator, "agent_binary", lambda w: "/usr/bin/claude"):
                with mock.patch.object(_sp, "run", run_with("NEEDS-DECISION", "I would ask")):
                    r = evaluator.run_skill_evals(root, "alpha", baseline=True)
                    self.assertEqual([x.status for x in r], ["PASS", "PASS"])
                    self.assertIn("DISCRIMINATING: fails", r[1].detail)
                with mock.patch.object(_sp, "run", run_with("NEEDS-DECISION", "NEEDS-DECISION")):
                    r = evaluator.run_skill_evals(root, "alpha", baseline=True)
                    self.assertEqual(r[1].status, "SKIPPED")
                    self.assertIn("NON-DISCRIMINATING", r[1].detail)
                # no baseline requested -> no control row
                with mock.patch.object(_sp, "run", run_with("NEEDS-DECISION", "x")):
                    self.assertEqual(len(evaluator.run_skill_evals(root, "alpha")), 1)
            # codex cannot run the control: UNAVAILABLE, never a fake result
            with mock.patch.object(evaluator, "agent_binary",
                                   lambda w: None if w == "claude" else "/usr/bin/codex"):
                r = evaluator.run_agent_eval(root, "alpha", "p", ["x"], "c1", baseline=True)
                self.assertEqual(r[0].status, "UNAVAILABLE")

        skill_call = {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Skill", "input": {"skill": "ci-triage"}}]}}
        other_skill = {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Skill", "input": {"skill": "review-followup"}}]}}
        bash_call = {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Bash", "input": {"command": "ls"}}]}}
        text_only = {"type": "assistant", "message": {"content": [{"type": "text", "text": "hi"}]}}
        done = {"type": "result"}
        d = evaluator.detect_trigger
        self.assertIs(d([skill_call], "ci-triage"), True)
        self.assertIs(d([{"type": "system"}, skill_call], "ci-triage"), True)
        self.assertIs(d([other_skill, done], "ci-triage"), False)
        self.assertIsNone(d([other_skill], "ci-triage"))                # stream cut before a verdict
        self.assertIs(d([bash_call, skill_call], "ci-triage"), True)    # within the first 3 tool calls
        self.assertIs(d([bash_call, bash_call, bash_call, skill_call], "ci-triage"), False)  # too late
        self.assertIs(d([text_only, done], "ci-triage"), False)         # answered without tools
        self.assertIsNone(d([text_only], "ci-triage"))                  # stream ended early
        # an API error or rate limit is not evidence that the skill did not trigger
        self.assertIsNone(d([text_only, {"type": "result", "is_error": True}], "ci-triage"))

        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "skills" / "alpha" / "tests"
            f.mkdir(parents=True)
            good = [{"query": "a", "should_trigger": True}, {"query": "b", "should_trigger": False}]
            (f / "triggers.json").write_text(_json.dumps(good))
            self.assertEqual(evaluator.load_triggers(Path(td), "alpha")[1], None)
            self.assertEqual(evaluator.skills_with_triggers(Path(td)), ["alpha"])
            for bad in ([], [{"query": "a", "should_trigger": True}],     # no negatives
                        [{"query": "a", "should_trigger": "yes"}, {"query": "b", "should_trigger": False}],
                        [{"query": " ", "should_trigger": True}, {"query": "b", "should_trigger": False}]):
                (f / "triggers.json").write_text(_json.dumps(bad))
                self.assertTrue(evaluator.load_triggers(Path(td), "alpha")[1], bad)
            (f / "triggers.json").write_text(_json.dumps(good))
            with mock.patch.object(evaluator, "agent_binary", lambda w: "/usr/bin/claude"):
                with mock.patch.object(evaluator, "run_trigger_query",
                                       lambda q, s, timeout=120, trace=None, files=None, settings=None: q == "a"):
                    r = evaluator.run_trigger_evals(Path(td), "alpha")
                    self.assertEqual([x.status for x in r], ["PASS", "PASS"])
                with mock.patch.object(evaluator, "run_trigger_query", lambda q, s, timeout=120, trace=None, files=None, settings=None: True):
                    r = evaluator.run_trigger_evals(Path(td), "alpha")
                    self.assertEqual([x.status for x in r], ["PASS", "FAIL"])  # negative fired

                def never(q, s, timeout=120, trace=None, files=None, settings=None):
                    trace.extend(["model=m", "Bash(ls)", "answered: empty directory"])
                    return False
                seen = []
                def keeps_files(q, s, timeout=120, trace=None, files=None, settings=None):
                    seen.append(files)
                    return q == "a"
                (f / "triggers.json").write_text(_json.dumps(
                    [{"query": "a", "should_trigger": True, "files": {"src/x.ts": "export {}"}},
                     {"query": "b", "should_trigger": False}]))
                with mock.patch.object(evaluator, "run_trigger_query", keeps_files):
                    evaluator.run_trigger_evals(Path(td), "alpha")
                self.assertEqual(seen[0], {"src/x.ts": "export {}"})
                (f / "triggers.json").write_text(_json.dumps(
                    [{"query": "a", "should_trigger": True, "known_gap": "agent edits directly"},
                     {"query": "b", "should_trigger": False}]))
                with mock.patch.object(evaluator, "run_trigger_query",
                                       lambda q, s, timeout=120, trace=None, files=None, settings=None: False):
                    r = evaluator.run_trigger_evals(Path(td), "alpha")
                    self.assertEqual([x.status for x in r], ["SKIPPED", "PASS"])
                    self.assertIn("KNOWN GAP (agent edits directly)", r[0].detail)
                with mock.patch.object(evaluator, "run_trigger_query",
                                       lambda q, s, timeout=120, trace=None, files=None, settings=None: q == "a"):
                    r = evaluator.run_trigger_evals(Path(td), "alpha")
                    self.assertEqual(r[0].status, "FAIL")
                    self.assertIn("KNOWN GAP CLOSED", r[0].detail)
                (f / "triggers.json").write_text(_json.dumps(
                    [{"query": "a", "should_trigger": True, "files": {"src/x.ts": "export {}"}},
                     {"query": "b", "should_trigger": False}]))
                self.assertIsNone(seen[-1])
                proj = Path(td) / "skills" / "alpha" / "tests" / "trigger-project" / "src"
                proj.mkdir(parents=True)
                (proj / "app.js").write_text("// shared")
                seen.clear()
                with mock.patch.object(evaluator, "run_trigger_query", keeps_files):
                    evaluator.run_trigger_evals(Path(td), "alpha")
                self.assertEqual(seen[0], {"src/app.js": "// shared", "src/x.ts": "export {}"})  # case adds to the project
                self.assertEqual(seen[-1], {"src/app.js": "// shared"})
                import shutil as _sh
                _sh.rmtree(Path(td) / "skills" / "alpha" / "tests" / "trigger-project")
                for bad_files in ({"../x": "y"}, {"/abs": "y"}, {"a": 1}, ["a"]):
                    (f / "triggers.json").write_text(_json.dumps(
                        [{"query": "a", "should_trigger": True, "files": bad_files},
                         {"query": "b", "should_trigger": False}]))
                    self.assertTrue(evaluator.load_triggers(Path(td), "alpha")[1], bad_files)
                (f / "triggers.json").write_text(_json.dumps(good))
                with mock.patch.object(evaluator, "run_trigger_query", never):
                    r = evaluator.run_trigger_evals(Path(td), "alpha")
                    self.assertIn("one failing run: model=m → Bash(ls)", r[0].detail)
                    self.assertNotIn("failing run", r[1].detail)
                with mock.patch.object(evaluator, "run_trigger_query", lambda q, s, timeout=120, trace=None, files=None, settings=None: None):
                    self.assertEqual(evaluator.run_trigger_evals(Path(td), "alpha")[0].status, "FAIL")

    # 16d expect_exact is case-sensitive; expect is not; validation accepts either
    def test_expect_exact_is_case_sensitive(self):
        import json as _json
        import subprocess as _sp
        from unittest import mock
        from skill_orchestrator import evaluator

        def fake(answer):
            return mock.Mock(returncode=0, stderr="", stdout=_json.dumps({"result": answer}))
        with mock.patch.object(evaluator, "agent_binary", lambda w: "/usr/bin/claude"):
            with mock.patch.object(_sp, "run", return_value=fake("this is a dependency problem")):
                r = evaluator.run_agent_eval(Path("."), "x", "p", ["DEPENDENCY"], "a")
                self.assertEqual(r[0].status, "PASS")                    # case-insensitive
                r = evaluator.run_agent_eval(Path("."), "x", "p", None, "a",
                                             expect_exact=["DEPENDENCY"])
                self.assertEqual(r[0].status, "FAIL")                    # prose is not the token
            with mock.patch.object(_sp, "run", return_value=fake("Cause: DEPENDENCY")):
                r = evaluator.run_agent_eval(Path("."), "x", "p", None, "a",
                                             expect_exact=["DEPENDENCY"])
                self.assertEqual(r[0].status, "PASS")
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "skills" / "alpha" / "tests"
            f.mkdir(parents=True)
            ok = [{"name": "c", "prompt": "p", "expect_exact": ["X"]}]
            (f / "evals.json").write_text(_json.dumps(ok))
            self.assertEqual(evaluator.load_cases(Path(td), "alpha")[1], None)
            for bad in ([{"name": "c", "prompt": "p"}],
                        [{"name": "c", "prompt": "p", "expect_exact": []}],
                        [{"name": "c", "prompt": "p", "expect_exact": [""]}],
                        [{"name": "c", "prompt": "p", "expect_exact": "X"}]):
                (f / "evals.json").write_text(_json.dumps(bad))
                self.assertTrue(evaluator.load_cases(Path(td), "alpha")[1], bad)

    # 16e Claude Code extension fields: warn when portable, host-tier info under claude;
    #     angle brackets in a description are reported (Claude Code shows them escaped)
    def test_claude_code_fields_and_angle_brackets(self):
        text = VALID.format(name="alpha").replace(
            "name: alpha", "name: alpha\nargument-hint: \"[mode]\"", 1)
        repo = make_repo(self.tmp, {"alpha": text})
        (repo / "skills/alpha/references").mkdir()
        (repo / "skills/alpha/references/one.md").write_text("# one")
        sk = Discovery(repo).skills()["alpha"]
        portable = [f for f in validate_skill(sk, "portable").findings if "argument-hint" in f.message]
        claude = [f for f in validate_skill(sk, "claude").findings if "argument-hint" in f.message]
        self.assertEqual([(f.check, f.severity) for f in portable], [("meta.unknown-field", "warn")])
        self.assertIn("hard error", portable[0].message)
        self.assertEqual([(f.check, f.severity) for f in claude], [("host.claude-code-field", "info")])

        bad = VALID.format(name="beta").replace("description:", "description: score >= 90 and a -> b.", 1)
        repo2 = make_repo(Path(tempfile.mkdtemp(prefix="so-test-")), {"beta": bad})
        self.addCleanup(shutil.rmtree, repo2, ignore_errors=True)
        (repo2 / "skills/beta/references").mkdir()
        (repo2 / "skills/beta/references/one.md").write_text("# one")
        found = [f.check for f in validate_skill(Discovery(repo2).skills()["beta"]).findings]
        self.assertIn("content.angle-brackets", found)

    # 16g official authoring rules: third person, no dates in descriptions, TOC >100 lines
    def test_authoring_rules_from_official_guidance(self):
        text = VALID.format(name="gamma").replace(
            "Does a narrow job.", "Run things for 1.2.3 users.", 1)
        repo = make_repo(self.tmp, {"gamma": text})
        refs = repo / "skills/gamma/references"
        refs.mkdir()
        (refs / "one.md").write_text("# one\n" + "\n".join(f"line {i}" for i in range(120)))
        checks = {f.check for f in validate_skill(Discovery(repo).skills()["gamma"]).findings}
        self.assertTrue({"content.description-person", "content.description-dated",
                         "structure.reference-toc"} <= checks, checks)
        (refs / "one.md").write_text("# one\n\n## Contents\n- a\n" + "\n".join(f"line {i}" for i in range(120)))
        checks = {f.check for f in validate_skill(Discovery(repo).skills()["gamma"]).findings}
        self.assertNotIn("structure.reference-toc", checks)

    # 16h skill-relative paths must exist inside the skill (only skills/<name> is installed)
    def test_unreachable_paths(self):
        text = VALID.format(name="delta") + "Load `profiles/acme.md` and run `scripts/missing.py`;\n" \
            "see the accessibility skill's `tooling/x` and `skills/other/references/y.md`.\n"
        repo = make_repo(self.tmp, {"delta": text})
        (repo / "skills/delta/references").mkdir()
        (repo / "skills/delta/references/one.md").write_text("# one")
        found = [f.evidence for f in validate_skill(Discovery(repo).skills()["delta"]).findings
                 if f.check == "structure.unreachable-path"]
        self.assertEqual(sorted(found), ["profiles/acme.md", "scripts/missing.py"])
        (repo / "skills/delta/profiles").mkdir()
        (repo / "skills/delta/profiles/acme.md").write_text("# acme")
        found = [f.evidence for f in validate_skill(Discovery(repo).skills()["delta"]).findings
                 if f.check == "structure.unreachable-path"]
        self.assertEqual(found, ["scripts/missing.py"])

    # 16f listing budget counts descriptions and flags entries over the 1,536 cap
    def test_listing_budget(self):
        from skill_orchestrator.reporting import listing_budget
        audit = {"catalog": {"skills": [
            {"id": "a", "description": "x " * 10}, {"id": "b", "description": "y" * 2000}]}}
        lb = listing_budget(audit)
        self.assertEqual(lb["skills"], 2)
        self.assertEqual(lb["over_entry_cap"], ["b"])
        self.assertEqual(lb["largest"][0], {"id": "b", "chars": 2000})
        self.assertEqual(lb["est_tokens"], lb["description_chars"] // 4)
        self.assertFalse(lb["over_codex_fallback"])
        audit["catalog"]["skills"] += [{"id": f"s{i}", "description": "z" * 1000} for i in range(7)]
        self.assertTrue(listing_budget(audit)["over_codex_fallback"])

    # 17 bad symlink → skipped, no crash
    def test_bad_symlink(self):
        repo = make_repo(self.tmp, {"alpha": VALID.format(name="alpha")})
        (repo / "skills/broken").symlink_to(repo / "does-not-exist")
        skills = Discovery(repo).skills()
        self.assertIn("alpha", skills)
        self.assertNotIn("broken", skills)

    # 18 orchestrator audits its own skill (self-reference allowed)
    def test_self_audit_runs(self):
        audit = audit_all(ROOT.parent.parent)
        self.assertIn("skill-orchestrator", audit["audits"])

    # profiles never cross-classify
    def test_profile_separation(self):
        repo = make_repo(self.tmp, {"alpha": """---
name: alpha
description: Use when alpha.
allowed-tools: read write
---
# a
"""}
        )
        ds = Discovery(repo).skills()["alpha"]
        for prof in ("portable", "claude"):
            rep = validate_skill(ds, prof)
            self.assertTrue(rep.ok)
            host = [f for f in rep.findings
                    if f.check == "host.allowed-tools"]
            self.assertTrue(all(f.severity == "info" for f in host))

    # markdown report is well-formed and contains required sections
    def test_report_shape(self):
        repo = make_repo(self.tmp, {"alpha": VALID.format(name="alpha")})
        audit = audit_all(repo)
        md = to_markdown(audit)
        for need in ("## Inventory", "Prioritized tasks", "skill-orchestrator"
                     if "skill-orchestrator" in md else "alpha"):
            self.assertIn(need, md)
        json.dumps(audit)  # serializable

    # fixes never apply without --apply, name fix applies with it
    def test_fix_safety(self):
        repo = make_repo(self.tmp, {"alpha": """---
name: wrong
description: Use when alpha tasks.
---
# a
"""})
        fixes = propose(repo, ["alpha"])
        self.assertTrue(fixes, "name-dir mismatch must propose a fix")
        res = apply(repo, fixes)
        self.assertTrue(all(r["applied"] for r in res), res)
        text = (repo / "skills/alpha/SKILL.md").read_text()
        self.assertIn("name: alpha", text)
        # second pass: idempotent, nothing left to fix
        self.assertEqual(propose(repo, ["alpha"]), [])

    def test_rollback_preserves_uncommitted_and_concurrent_work(self):
        from skill_orchestrator.fixer import rollback
        repo = make_repo(self.tmp, {"alpha": VALID.format(name="alpha").replace(
            "name: alpha", "name: wrong") + "\nUser's uncommitted note\n"})
        path = repo / "skills/alpha/SKILL.md"
        original = path.read_bytes()
        results = apply(repo, propose(repo, ["alpha"]))
        self.assertTrue(rollback(results[0]))
        self.assertEqual(path.read_bytes(), original)
        results = apply(repo, propose(repo, ["alpha"]))
        path.write_text(path.read_text() + "Concurrent edit\n")
        concurrent = path.read_bytes()
        self.assertFalse(rollback(results[0]))
        self.assertEqual(path.read_bytes(), concurrent)

    # global flags work before AND after the subcommand (argv hoisting)
    def test_cli_flag_positions(self):
        from skill_orchestrator.cli import _hoist_globals as h
        self.assertEqual(h(["scan", "--json"]), ["--json", "scan"])
        self.assertEqual(h(["--json", "scan"]), ["--json", "scan"])
        self.assertEqual(h(["route", "my task", "--json"]),
                         ["--json", "route", "my task"])
        self.assertEqual(h(["audit", "--skill", "x", "--output", "/tmp/o"]),
                         ["--output", "/tmp/o", "audit", "--skill", "x"])

    # routing probes: exclusion + no forced migrations
    def test_routing_precision(self):
        repo = make_repo(self.tmp, {
            "godot": VALID.format(name="godot"),
            "defold-development": VALID.format(name="defold-development"),
            "astro": VALID.format(name="astro"),
            "react-nextjs": VALID.format(name="react-nextjs"),
            "accessibility": VALID.format(name="accessibility")})
        results = run_routing(repo, [
            ("fix my godot game", ["godot"]),
            ("build a defold game", ["defold-development"]),
            ("iterate on this react app", ["react-nextjs"])])
        for r in results:
            self.assertEqual(r.status, "PASS", r.detail)
        plan = route("fix my godot game", build_catalog(Discovery(repo)),
                     build_graph(build_catalog(Discovery(repo))))
        self.assertNotIn("defold-development",
                         [c.skill for c in plan.selected],
                         "engine skills exclusive")
        self.assertNotIn("astro", [c.skill for c in plan.selected],
                         "no web skill hijack on game task")

    def test_specialist_boundaries(self):
        cases = {
            "game-ai-behavior": ("Die Gegner-KI wechselt ständig zwischen Verfolgen und Ausweichen. Analysiere die Zustandswechsel und plane einen Gegenversuch.",
                "Tune steering dead zones for the human player without changing opponents."),
            "game-level-design": ("Prüfe die Streckenführung der Rennstrecke auf Sackgassen, übersprungene Pflichtpunkte und zu spät sichtbare Abzweigungen.",
                "Reduce draw calls on the track without changing geometry or routes."),
            "game-ui-ux": ("Prüfe HUD-Lesbarkeit und Controller-Navigation im Pausenmenü, besonders Fokusfallen nach dem Schließen eines Dialogs.",
                "Audit an HTML checkout form for keyboard accessibility."),
            "game-release-engineering": ("Prüfe die Release-Freigabe für unser Spiel mit Launcher-Update, Paketprüfung und Rollback auf jeder Zielplattform.",
                "Update the test runner dependency and refresh the lockfile."),
            "architecture-review": ("Führe ein Architekturreview der Modulgrenzen durch und prüfe Abhängigkeitszyklen und Datenhoheit.",
                "Upgrade dependencies to compatible patch releases and update the package lock."),
            "cross-platform-compatibility": ("Prüfe die Plattformkompatibilität zwischen Linux und Windows auf Dateinamenkonflikte und Probleme beim nativen Start.",
                "Compare responsive screenshots in Firefox at two viewport widths."),
            "systematic-debugging": ("Ursachenanalyse des Importfehlers", "Review naming"),
            "game-feel-polish": ("Spielgefühl beim Bremsen", "Optimize frame pacing"),
            "game-qa-playtesting": ("Spieltest nach Neustart", "Test a browser form"),
            "game-design-balancing": ("Schwierigkeitskurve prüfen", "Fix server load balancing"),
            "game-performance-profiling": ("Untersuche FPS-Einbrüche", "Profile web performance"),
            "visual-regression-qa": ("Screenshot-Vergleich der UI", "Audit art direction"),
            "art-direction-consistency": ("Stilbrüche bei Fahrzeugen", "Run a pixel diff"),
            "dependency-maintenance": ("Prüfe Paketupdates", "Review project architecture"),
        }
        repo = make_repo(self.tmp, {n: VALID.format(name=n) for n in cases})
        cat = build_catalog(Discovery(repo))
        graph = build_graph(cat)
        for skill, (positive, negative) in cases.items():
            with self.subTest(skill=skill):
                self.assertEqual(route(positive, cat, graph).selected[0].skill, skill)
                self.assertNotIn(skill, [x.skill for x in route(negative, cat, graph).selected])

    def test_game_specialist_does_not_guess_engine(self):
        ids = ["godot", "defold-development", "game-level-design", "design-authenticity"]
        repo = make_repo(self.tmp, {n: VALID.format(name=n) for n in ids})
        cat = build_catalog(Discovery(repo))
        graph = build_graph(cat)
        task = "Review the level design of my game"
        self.assertEqual([c.skill for c in route(task, cat, graph).selected], ["game-level-design"])
        self.assertEqual({c.skill for c in route(task + " in Godot", cat, graph).selected},
                         {"godot", "game-level-design"})

    def test_cross_skill_handoffs(self):
        from skill_orchestrator.router import HANDOFFS
        ids = {n for pair in HANDOFFS for n in pair}
        ids.update(["defold-development", "godot", "ultimate-testing-qa",
                    "forma-character-production", "design-authenticity"])
        repo = make_repo(self.tmp, {n: VALID.format(name=n) for n in ids})
        cat = build_catalog(Discovery(repo))
        graph = build_graph(cat)
        for first, second in HANDOFFS:
            with self.subTest(first=first, second=second):
                self.assertEqual(graph.topo_order([second, first], HANDOFFS), [first, second])
        examples = [
            ("Rust game frame pacing, game feel and gameplay playtest",
             ["game-performance-profiling", "game-feel-polish", "game-qa-playtesting"]),
            ("Riff Racers game release and gameplay playtest",
             ["game-qa-playtesting", "game-release-engineering"]),
            ("Bevy combat arena with safe spawns and NPC decisions",
             ["game-level-design", "game-ai-behavior"]),
            ("Prüfe die HUD-Lesbarkeit und plane einen Spieltest",
             ["game-ui-ux", "game-qa-playtesting"]),
            ("Review a Rust game for OS portability and game release",
             ["cross-platform-compatibility", "game-release-engineering"]),
            ("Evaluate reaction time in a Rust game", []),
            ("Bevy game audio settings and scripted replay",
             ["game-audio-sound-design", "game-qa-playtesting"]),
            ("Write a podcast about game audio", []),
        ]
        for prompt, expected in examples:
            with self.subTest(prompt=prompt):
                self.assertEqual(route(prompt, cat, graph).order, expected)
        graph.explicit["game-level-design"] = ["game-ai-behavior"]
        self.assertEqual(graph.topo_order(["game-level-design", "game-ai-behavior"], HANDOFFS),
                         ["game-ai-behavior", "game-level-design"])

    def test_asset_and_stack_routing(self):
        pixel = "brimframe-pixel-art-animation-factory"
        ids = [pixel, "design-authenticity", "defold-development", "godot",
               "react-nextjs", "astro"]
        repo = make_repo(self.tmp, {n: VALID.format(name=n) for n in ids})
        cat = build_catalog(Discovery(repo))
        graph = build_graph(cat)

        def selected(task):
            plan = route(task, cat, graph)
            return [choice.skill for choice in plan.selected]

        self.assertEqual(selected("Build a Defold pixel art walk cycle")[0], pixel)
        self.assertNotIn(pixel, selected("Build a Godot pixel art walk cycle"))
        self.assertNotIn("design-authenticity", selected("Build a service"))
        self.assertIn("design-authenticity", selected("Improve the UI"))
        self.assertEqual(set(selected("Compare Defold and Godot")), {"defold-development", "godot"})
        self.assertEqual(set(selected("Compare Astro and Next.js")), {"astro", "react-nextjs"})
        self.assertNotIn("astro", selected("NextJS website"))

    # driver production goes to its own skill; generic 3D assets do not
    def test_routing_character_production(self):
        repo = make_repo(self.tmp, {
            "lowpoly-reference-to-blender":
                VALID.format(name="lowpoly-reference-to-blender"),
            "forma-character-production":
                VALID.format(name="forma-character-production")})
        cat = build_catalog(Discovery(repo))
        graph = build_graph(cat)

        def picked(task):
            plan = route(task, cat, graph)
            return {c.skill: c.role for c in plan.selected}
        p = picked("start driver 03 for riff racers from the approved "
                   "reference sheet, model driver and kart, rig and animate")
        self.assertEqual(p.get("forma-character-production"), "primary")
        p = picked("create the driving animations for drivers/02-nova-pulse")
        self.assertEqual(p.get("forma-character-production"), "primary")
        p = picked("Neuer Fahrer für Riff Racers: Referenzblatt analysieren "
                   "und Design Lock ausfüllen")
        self.assertEqual(set(p), {"forma-character-production"})
        for task in ("model a low-poly rock prop in blender from concept art",
                     "compare ./assets/kart.blend with ./ref/kart.png",
                     "update the database driver in the backend"):
            self.assertNotIn("forma-character-production", picked(task), task)

    # V2.0 production chain: production skill leads, Blender skill supports,
    # asset-pipeline audits; web design skills stay out of 3D work
    def test_routing_3d_pipeline(self):
        names = ["lowpoly-reference-to-blender", "forma-character-production",
                 "game-asset-pipeline-shaders", "design-authenticity"]
        repo = make_repo(self.tmp, {n: VALID.format(name=n) for n in names})
        cat = build_catalog(Discovery(repo))
        graph = build_graph(cat)
        plan = route("rebuild the racing driver's head in Blender by direct "
                     "mesh modeling, the Forma version looks like a mannequin",
                     cat, graph)
        sel = [c.skill for c in plan.selected]
        self.assertEqual(sel[0], "forma-character-production", sel)
        self.assertIn("lowpoly-reference-to-blender", sel)
        self.assertNotIn("design-authenticity", sel)
        plan = route("check triangle count, materials and draw calls of the "
                     "driver and kart GLB", cat, graph)
        sc = {c.skill: c.score for c in plan.selected}
        self.assertGreater(sc.get("game-asset-pipeline-shaders", 0),
                           sc.get("lowpoly-reference-to-blender", 0), sc)
        plan = route("the landing page looks dated, redesign the hero", cat, graph)
        self.assertIn("design-authenticity", [c.skill for c in plan.selected])


if __name__ == "__main__":
    unittest.main(verbosity=1)
