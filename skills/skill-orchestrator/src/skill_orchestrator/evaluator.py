"""Testing tiers. Every result reflects an execution that actually
happened; nothing is reported PASS that was not run.

Tiers: static | routing | conflict | integration | agent-eval.
Agent evals run ONLY through a real agent CLI (claude/codex) when present;
otherwise SKIPPED / UNAVAILABLE — never fabricated.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from .auditor import audit_all
from .router import route
from .dependencies import build_graph

RESULTS = ("PASS", "FAIL", "SKIPPED", "UNAVAILABLE")


@dataclass
class TestResult:
    tier: str
    name: str
    status: str
    detail: str = ""

    def to_dict(self):
        return {"tier": self.tier, "name": self.name,
                "status": self.status, "detail": self.detail[:300]}


def run_static(root, profile: str = "portable") -> list[TestResult]:
    res: list[TestResult] = []
    audit = audit_all(root, profile)
    for sid, a in sorted(audit["audits"].items()):
        errs = [f for f in a["validation"]["findings"]
                if f["severity"] == "error"]
        res.append(TestResult(
            "static", f"validate:{sid}",
            "PASS" if not errs else "FAIL",
            "; ".join(f"{f['check']}" for f in errs)[:280] or
            f"score={a['score']['score']}"))
    return res


def run_routing(root, probes: list[tuple[str, list[str]]]) -> list[TestResult]:
    """probes: (task_text, expected_skill_ids). Deterministic."""
    from .discovery import Discovery, build_catalog
    disc = Discovery(root)
    cat = build_catalog(disc)
    g = build_graph(cat)
    out = []
    for task, expected in probes:
        plan = route(task, cat, g)
        got = {c.skill for c in plan.selected}
        missing = [e for e in expected if e not in got]
        out.append(TestResult(
            "routing", task[:40], "PASS" if not missing else "FAIL",
            f"missing={missing or '-'} got={sorted(got)}"))
    return out


def run_conflicts(root) -> list[TestResult]:
    audit = audit_all(root)
    res = []
    for cyc in audit["cycles"]:
        res.append(TestResult("conflict", "cycles:" + "→".join(cyc),
                              "FAIL", "cyclic explicit dependencies"))
    if not audit["cycles"]:
        res.append(TestResult("conflict", "cycles", "PASS",
                              "no explicit dependency cycles"))
    for c in audit["conflicts"]:
        res.append(TestResult("conflict", c["type"],
                              "PASS" if c["severity"] == "none" else "FAIL",
                              c["resolution"]))
    return res


def run_integration(root) -> list[TestResult]:
    """End-to-end: scan → catalog json round-trip → audit stable."""
    res: list[TestResult] = []
    try:
        a1 = audit_all(root)
        text = json.dumps(a1)
        a2 = json.loads(text)
        ok = (a2["catalog"]["skill_count"] == a1["catalog"]["skill_count"]
              and set(a2["audits"]) == set(a1["audits"]))
        res.append(TestResult("integration", "scan→catalog→audit",
                              "PASS" if ok else "FAIL",
                              f"skills={a1['catalog']['skill_count']}"))
    except Exception as exc:
        res.append(TestResult("integration", "scan→catalog→audit", "FAIL",
                              repr(exc)[:280]))
    return res


# -- agent-eval tier: honest gating ------------------------------------------

def agent_binary(which: str) -> str | None:
    return shutil.which(which)


def run_agent_eval(root, skill_id: str, prompt: str,
                   expect: list[str] | None = None,
                   name: str = "behavior") -> list[TestResult]:
    """Behavior eval through a real installed agent CLI. If neither
    claude nor codex is installed → UNAVAILABLE (documented, not fake).
    Without `expect` nothing is asserted, so the result is SKIPPED, not PASS."""
    label = f"{skill_id}:{name}"
    cli = agent_binary("claude") or agent_binary("codex")
    if not cli:
        return [TestResult("agent-eval", label, "UNAVAILABLE",
                           "no supported agent CLI on PATH; "
                           "install claude or codex to enable")]
    agent = "claude" if "claude" in cli else "codex"
    with tempfile.TemporaryDirectory(prefix="so-eval-") as td:
        workdir = Path(td)
        try:
            proc = subprocess.run(
                [cli, "-p", prompt, "--output-format", "json"]
                if agent == "claude" else [cli, "exec", prompt],
                cwd=workdir, capture_output=True, text=True, timeout=300)
        except (subprocess.TimeoutExpired, OSError) as exc:
            return [TestResult("agent-eval", label, "FAIL",
                               f"{agent}: {exc}")]
        if proc.returncode != 0:
            return [TestResult("agent-eval", label, "FAIL",
                               f"{agent} exit {proc.returncode}: "
                               f"{proc.stderr[:200]}")]
        out = _answer_text(proc.stdout)
        touched = [p for p in workdir.iterdir()]
        if not expect:
            return [TestResult("agent-eval", label, "SKIPPED",
                               f"agent={agent} ran, but no expectations were "
                               "given: behavior NOT asserted")]
        missing = [e for e in expect if e.lower() not in out.lower()]
        return [TestResult("agent-eval", label,
                           "PASS" if not missing else "FAIL",
                           f"agent={agent} expected_missing={missing or '-'} "
                           f"files_created={len(touched)}")]


def _answer_text(stdout: str) -> str:
    """claude -p --output-format json wraps the answer in a `result` field;
    match expectations against the answer, not against run metadata."""
    try:
        data = json.loads(stdout)
    except json.JSONDecodeError:
        return stdout
    if isinstance(data, dict) and isinstance(data.get("result"), str):
        return data["result"]
    return stdout


def _evals_file(root, skill_id: str) -> Path:
    return Path(root) / "skills" / skill_id / "tests" / "evals.json"


def skills_with_evals(root) -> list[str]:
    base = Path(root) / "skills"
    if not base.is_dir():
        return []
    return sorted(d.name for d in base.iterdir()
                  if (d / "tests" / "evals.json").is_file())


def load_cases(root, skill_id: str) -> tuple[list[dict], str | None]:
    """Cases from skills/<id>/tests/evals.json: a list of
    {"name", "prompt", "expect": [non-empty strings]}. Returns (cases, error)."""
    f = _evals_file(root, skill_id)
    if not f.is_file():
        return [], None
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [], f"cannot read {f.name}: {exc}"
    cases = data.get("cases") if isinstance(data, dict) else data
    if not isinstance(cases, list) or not cases:
        return [], f"{f.name}: expected a non-empty list of cases"
    seen = set()
    for i, c in enumerate(cases):
        ok = (isinstance(c, dict) and isinstance(c.get("name"), str)
              and isinstance(c.get("prompt"), str) and c["prompt"].strip()
              and isinstance(c.get("expect"), list) and c["expect"]
              and all(isinstance(e, str) and e.strip() for e in c["expect"]))
        if not ok:
            return [], (f"{f.name}: case {i} needs name, prompt and a "
                        "non-empty list of expect strings")
        if c["name"] in seen:
            return [], f"{f.name}: duplicate case name {c['name']!r}"
        seen.add(c["name"])
    return cases, None


def run_skill_evals(root, skill_id: str) -> list[TestResult]:
    cases, err = load_cases(root, skill_id)
    if err:
        return [TestResult("agent-eval", f"{skill_id}:evals.json", "FAIL", err)]
    res: list[TestResult] = []
    for c in cases:
        res += run_agent_eval(root, skill_id, c["prompt"], c["expect"], c["name"])
    return res


def run_all(root, profile="portable") -> dict:
    from .router import route as _  # noqa
    tiers = {
        "static": run_static(root, profile),
        "routing": run_routing(root, DEFAULT_ROUTING_PROBES),
        "conflict": run_conflicts(root),
        "integration": run_integration(root),
    }
    flat = [r for lst in tiers.values() for r in lst]
    summary = {s: sum(1 for r in flat if r.status == s)
               for s in RESULTS}
    return {"tiers": {k: [r.to_dict() for r in v] for k, v in tiers.items()},
            "summary": summary,
            "agent_evals": "gated: run `eval --skill <id>` when an agent "
                           "CLI is installed"}


DEFAULT_ROUTING_PROBES = [
    ("Erstelle eine barrierefreie Astro-Website",
     ["astro", "accessibility"]),
    ("Optimiere die Performance eines Godot-Spiels",
     ["godot"]),
    ("Audit the security of our Next.js dashboard",
     ["ultimate-security-hardening", "react-nextjs"]),
]
