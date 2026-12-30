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
        # Validate supplied cases without starting a client or claiming a live pass.
        for filename, loader in (("evals.json", load_cases), ("triggers.json", load_triggers)):
            if (Path(root) / "skills" / sid / "tests" / filename).is_file():
                cases, error = loader(root, sid)
                res.append(TestResult("static", f"{filename}:{sid}",
                                      "FAIL" if error else "PASS",
                                      error or f"{len(cases)} cases, schema only"))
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
                   name: str = "behavior",
                   baseline: bool = False,
                   expect_exact: list[str] | None = None) -> list[TestResult]:
    """Behavior eval through a real installed agent CLI. If neither
    claude nor codex is installed → UNAVAILABLE (documented, not fake).
    Without `expect` nothing is asserted, so the result is SKIPPED, not PASS.
    `baseline` runs the same prompt with every skill disabled (claude
    --disable-slash-commands): the control that shows whether the skill, and
    not the model's own knowledge, produced the expected answer.
    `expect` matches case-insensitively; `expect_exact` is case-sensitive, for
    vocabulary that is also ordinary English (DEPENDENCY, PERMISSION): lowercase
    prose then cannot satisfy it by accident."""
    label = f"{skill_id}:{name}" + (":baseline" if baseline else "")
    cli = agent_binary("claude") or agent_binary("codex")
    if not cli:
        return [TestResult("agent-eval", label, "UNAVAILABLE",
                           "no supported agent CLI on PATH; "
                           "install claude or codex to enable")]
    agent = "claude" if "claude" in cli else "codex"
    if baseline and agent != "claude":
        return [TestResult("agent-eval", label, "UNAVAILABLE",
                           "baseline needs the claude CLI (--disable-slash-commands)")]
    with tempfile.TemporaryDirectory(prefix="so-eval-") as td:
        workdir = Path(td)
        try:
            proc = subprocess.run(
                [cli, "-p", prompt, "--output-format", "json"]
                + (["--disable-slash-commands"] if baseline else [])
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
        if not expect and not expect_exact:
            return [TestResult("agent-eval", label, "SKIPPED",
                               f"agent={agent} ran, but no expectations were "
                               "given: behavior NOT asserted")]
        missing = ([e for e in (expect or []) if e.lower() not in out.lower()]
                   + [e for e in (expect_exact or []) if e not in out])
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
        lists = ([c.get(k) for k in ("expect", "expect_exact") if c.get(k) is not None]
                 if isinstance(c, dict) else [])
        ok = (isinstance(c, dict) and isinstance(c.get("name"), str)
              and isinstance(c.get("prompt"), str) and c["prompt"].strip()
              and bool(lists) and any(lists)
              and all(isinstance(x, list) and all(isinstance(e, str) and e.strip() for e in x)
                      for x in lists))
        if not ok:
            return [], (f"{f.name}: case {i} needs name, prompt and a non-empty "
                        "list of expect (case-insensitive) or expect_exact strings")
        if c["name"] in seen:
            return [], f"{f.name}: duplicate case name {c['name']!r}"
        seen.add(c["name"])
    return cases, None


def run_skill_evals(root, skill_id: str, baseline: bool = False) -> list[TestResult]:
    """Run a skill's cases. With `baseline`, every case also runs with skills
    disabled; the detail then says whether the case discriminates (passes with
    the skill, fails without) or not (passes either way: it proves nothing
    about the skill)."""
    cases, err = load_cases(root, skill_id)
    if err:
        return [TestResult("agent-eval", f"{skill_id}:evals.json", "FAIL", err)]
    res: list[TestResult] = []
    for c in cases:
        with_skill = run_agent_eval(root, skill_id, c["prompt"], c.get("expect"), c["name"],
                                    expect_exact=c.get("expect_exact"))
        res += with_skill
        if not baseline:
            continue
        control = run_agent_eval(root, skill_id, c["prompt"], c.get("expect"), c["name"],
                                 baseline=True, expect_exact=c.get("expect_exact"))[0]
        w = with_skill[0]
        if control.status in ("UNAVAILABLE", "FAIL") and "expected_missing" not in control.detail:
            res.append(control)          # the control itself did not run
        elif w.status == "PASS":
            verdict = ("DISCRIMINATING: fails without the skill" if control.status == "FAIL"
                       else "NON-DISCRIMINATING: passes without the skill too")
            res.append(TestResult("agent-eval", f"{skill_id}:{c['name']}:control",
                                  "PASS" if control.status == "FAIL" else "SKIPPED", verdict))
        else:
            res.append(TestResult("agent-eval", f"{skill_id}:{c['name']}:control",
                                  "SKIPPED", f"with-skill run {w.status}; control not interpreted"))
    return res


# -- trigger evals: does the installed description make the agent load the skill?

def detect_trigger(events, skill_id: str, window: int = 3) -> bool | None:
    """True if the Skill tool naming `skill_id` is among the first `window` tool
    calls of a claude stream-json event stream; False when the agent answers or
    uses `window` tools without it; None if the stream ends inconclusively.
    A window of 3 reflects real routing: a framework skill (astro) or a quick
    `ls` often comes first and the design skill second. A run that ends in an error
    result (API failure, rate limit) is inconclusive, never "did not trigger"."""
    seen = 0
    for ev in events:
        if ev.get("type") == "assistant":
            for item in ev.get("message", {}).get("content", []):
                if item.get("type") == "tool_use":
                    inp = item.get("input") or {}
                    if item.get("name") == "Skill" and str(inp.get("skill", "")).split(":")[-1] == skill_id:
                        return True
                    seen += 1
                    if seen >= window:
                        return False
        elif ev.get("type") == "result":
            return None if ev.get("is_error") else False
    return None


def _traced(events, trace: list):
    """Pass events through, keeping what a failed case needs to be explained."""
    for ev in events:
        if ev.get("type") == "system" and ev.get("subtype") == "init":
            trace.append(f"model={ev.get('model')}")
        elif ev.get("type") == "assistant":
            for item in ev.get("message", {}).get("content", []):
                if item.get("type") == "tool_use":
                    inp = item.get("input") or {}
                    arg = inp.get("skill") or inp.get("command") or inp.get("file_path") or inp.get("pattern") or ""
                    trace.append(f"{item.get('name')}({str(arg)[:40]})")
        elif ev.get("type") == "result":
            trace.append(("error: " if ev.get("is_error") else "answered: ")
                         + " ".join(str(ev.get("result")).split())[:100])
        yield ev


def _stream_events(proc):
    for line in proc.stdout:
        try:
            yield json.loads(line)
        except json.JSONDecodeError:
            continue


def _write_case_files(root: Path, files: dict) -> None:
    for rel, content in files.items():
        dest = (root / rel).resolve()
        if root.resolve() not in dest.parents:
            raise ValueError(f"case file outside the sandbox: {rel}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")


def run_trigger_query(query: str, skill_id: str, timeout: int = 120,
                      trace: list | None = None, files: dict | None = None,
                      settings: str | None = None) -> bool | None:
    """One claude -p run in a temp dir (empty unless the case ships `files`); stopped
    once the first tool calls decide the verdict. A request that names a file the
    agent cannot find sends it searching instead of routing, so such cases bring
    the files they mention."""
    import os
    import threading
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    with tempfile.TemporaryDirectory(prefix="so-trigger-") as td:
        if files:
            _write_case_files(Path(td), files)
        proc = subprocess.Popen(
            ["claude", "-p", query, "--output-format", "stream-json", "--verbose",
             *(["--settings", str(settings)] if settings else [])],
            cwd=td, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=env)
        timer = threading.Timer(timeout, proc.kill)
        timer.start()
        try:
            events = _stream_events(proc)
            if trace is not None:
                events = _traced(events, trace)
            return detect_trigger(events, skill_id)
        finally:
            timer.cancel()
            if proc.poll() is None:
                proc.kill()
            proc.wait()


def load_triggers(root, skill_id: str) -> tuple[list[dict], str | None]:
    f = Path(root) / "skills" / skill_id / "tests" / "triggers.json"
    if not f.is_file():
        return [], None
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [], f"cannot read {f.name}: {exc}"
    if not isinstance(data, list) or not data:
        return [], f"{f.name}: expected a non-empty list"
    for i, c in enumerate(data):
        if not (isinstance(c, dict) and isinstance(c.get("query"), str) and c["query"].strip()
                and isinstance(c.get("should_trigger"), bool)):
            return [], f"{f.name}: item {i} needs a query string and a boolean should_trigger"
        if c.get("known_gap") is not None and not (isinstance(c["known_gap"], str) and c["known_gap"].strip()):
            return [], f"{f.name}: item {i} `known_gap` must be a non-empty reason"
        files = c.get("files")
        if files is not None and not (isinstance(files, dict) and all(
                isinstance(k, str) and isinstance(v, str) and not Path(k).is_absolute() and ".." not in Path(k).parts
                for k, v in files.items())):
            return [], f"{f.name}: item {i} `files` must map relative paths to text"
    if not any(c["should_trigger"] for c in data) or all(c["should_trigger"] for c in data):
        return [], f"{f.name}: needs both should-trigger and should-not-trigger queries"
    return data, None


def skills_with_triggers(root) -> list[str]:
    base = Path(root) / "skills"
    if not base.is_dir():
        return []
    return sorted(d.name for d in base.iterdir() if (d / "tests" / "triggers.json").is_file())


def _project_files(root, skill_id: str) -> dict:
    """Text files of `tests/trigger-project/`, written into every case's sandbox so a
    request about "our API" finds an API instead of an empty directory."""
    base = Path(root) / "skills" / skill_id / "tests" / "trigger-project"
    out = {}
    if base.is_dir():
        for f in sorted(base.rglob("*")):
            if f.is_file():
                try:
                    out[f.relative_to(base).as_posix()] = f.read_text(encoding="utf-8")
                except (OSError, UnicodeDecodeError):
                    continue
    return out


def run_trigger_evals(root, skill_id: str, runs: int = 1, settings: str | None = None) -> list[TestResult]:
    cases, err = load_triggers(root, skill_id)
    if err:
        return [TestResult("trigger-eval", f"{skill_id}:triggers.json", "FAIL", err)]
    if not agent_binary("claude"):
        return [TestResult("trigger-eval", f"{skill_id}:triggers", "UNAVAILABLE",
                           "needs the claude CLI (stream-json tool events)")]
    res: list[TestResult] = []
    shared = _project_files(root, skill_id)
    for i, c in enumerate(cases, 1):
        case_files = {**shared, **(c.get("files") or {})} or None
        outcomes, unexpected = [], ""
        for _ in range(max(1, runs)):
            trace: list = []
            o = run_trigger_query(c["query"], skill_id, trace=trace, files=case_files,
                                  settings=settings)
            outcomes.append(o)
            if o is not c["should_trigger"] and not unexpected:
                unexpected = " → ".join(trace)
        known = [o for o in outcomes if o is not None]
        label = f"{skill_id}:{'should' if c['should_trigger'] else 'should-not'}-trigger-{i}"
        if not known:
            res.append(TestResult("trigger-eval", label, "FAIL",
                                  f"inconclusive (no tool event or result): {c['query'][:60]}"))
            continue
        rate = sum(known) / len(known)
        ok = (rate >= 0.5) == c["should_trigger"]
        gap = c.get("known_gap")
        detail = f"triggered {sum(known)}/{len(known)}: {c['query'][:70]}"
        if len(known) < len(outcomes):
            detail += f" ({len(outcomes) - len(known)} inconclusive run(s) not counted)"
        if not ok and unexpected:
            detail += f" | one failing run: {unexpected}"
        if gap:   # a documented limitation: reported, not failing; a closed gap must be promoted
            res.append(TestResult("trigger-eval", label, "FAIL" if ok else "SKIPPED",
                                  (f"KNOWN GAP CLOSED, remove `known_gap`: {detail}" if ok
                                   else f"KNOWN GAP ({gap}): {detail}")))
            continue
        res.append(TestResult("trigger-eval", label, "PASS" if ok else "FAIL", detail))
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
    ("Check game audio mixer settings for Godot", ["godot", "game-audio-sound-design"]),
    ("Entwirf ein Plattformer-Level mit sicheren Landezonen", ["game-level-design"]),
    ("Review a dungeon layout with two exits", ["game-level-design"]),
    ("Block out a combat arena with cover", ["game-level-design"]),
    ("Diagnose NPC decision oscillation and recovery when an overtaking maneuver gets blocked.", ["game-ai-behavior"]),
    ("Review the racing line and level layout for shortcut bypasses, trapped branches and readable junctions.", ["game-level-design"]),
    ("Audit gamepad focus traps in the pause menu and HUD readability during combat.", ["game-ui-ux"]),
    ("Review game release readiness for a packaged build, including upgrade, clean install and rollback evidence.", ["game-release-engineering"]),
    ("Review module boundaries and dependency cycles before splitting the persistence layer.", ["architecture-review"]),
    ("Audit OS portability for case collisions, Windows filenames and native launch coverage.", ["cross-platform-compatibility"]),
    ("Isolate the root cause of intermittent duplicate saves with a minimal reproducer and a controlled regression test.", ["systematic-debugging"]),
    ("Tune game feel for floaty steering and delayed camera feedback using paired controller trials.", ["game-feel-polish"]),
    ("Design a gameplay playtest with a scripted replay, save reload and recovery checkpoints after controller disconnect.", ["game-qa-playtesting"]),
    ("Balance the game reward economy and progression curve for novice and expert cohorts, including failed attempts.", ["game-design-balancing"]),
    ("Profile game frame pacing and isolate GPU versus CPU bottlenecks from repeatable race captures.", ["game-performance-profiling"]),
    ("Run visual regression QA on responsive screenshots and isolate a shifted checkout button against the approved baseline.", ["visual-regression-qa"]),
    ("Audit art direction consistency across game characters and props against approved concept art at gameplay scale.", ["art-direction-consistency"]),
    ("Plan safe dependency upgrades across a workspace, checking lockfile drift, runtime floors and peer ranges.", ["dependency-maintenance"]),
    ("Erstelle eine barrierefreie Astro-Website",
     ["astro", "accessibility"]),
    ("Optimiere die Performance eines Godot-Spiels",
     ["godot"]),
    ("Audit the security of our Next.js dashboard",
     ["ultimate-security-hardening", "react-nextjs"]),
    ("Produce Riff Racers driver 04 and their kart from the approved reference sheet",
     ["forma-character-production"]),
    ("check triangle count, materials and draw calls of the driver and kart GLB",
     ["game-asset-pipeline-shaders"]),
]
