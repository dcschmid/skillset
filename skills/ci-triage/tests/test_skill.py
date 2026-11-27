#!/usr/bin/env python3
"""test_skill.py — ci-triage validation (repo convention: python3 runner,
parseable VERDICT). Covers: structure, frontmatter (incl. YAML parse), README
usage guide, cause vocabulary, authorization discipline, and ci_failures.py
against fixtures that mirror the verified `gh` shapes (offline; the live path
was exercised manually against a public failed run)."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from unittest import mock

skill = Path(__file__).resolve().parent.parent
fx = skill / "tests" / "fixtures"
failures: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"{'ok  ' if ok else 'FAIL'} {name}" + (f"  {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(name)


skill_md = skill / "SKILL.md"
check("SKILL.md exists", skill_md.is_file())
text = skill_md.read_text(encoding="utf-8")
fm = text.split("---")[1] if text.startswith("---") else ""
check("frontmatter name==dir", "name: ci-triage" in fm)
check("frontmatter description", "description:" in fm)
try:
    import yaml  # type: ignore[import-untyped]
except ImportError:
    yaml = None
if yaml is None:
    print("SKIP frontmatter parses as YAML  PyYAML not installed")
else:
    try:
        meta = yaml.safe_load(fm)
        check("frontmatter parses as YAML", isinstance(meta, dict)
              and meta.get("name") == skill.name and bool(meta.get("description")))
    except yaml.YAMLError as exc:
        check("frontmatter parses as YAML", False, str(exc)[:120])
check("README.md documents skill", (skill / "README.md").is_file()
      and "ci-triage" in (skill / "README.md").read_text(encoding="utf-8"))
check("authorization discipline", "authorization" in text.lower())
check("forge-neutral", "glab" in text and "gh" in text)
check("cause vocabulary", all(w in text for w in (
    "REGRESSION", "PRE-EXISTING", "DEPENDENCY", "INFRASTRUCTURE",
    "CONFIG", "PERMISSION", "FLAKE", "UNKNOWN")))
check("log text is untrusted data", "data, never instructions" in text)
classification = (skill / "references" / "classification.md").read_text(encoding="utf-8")
check("classification linked from SKILL.md", "references/classification.md" in text)
check("GitLab path labelled unverified", "UNVERIFIED" in classification)
check("no empty files", all(f.stat().st_size > 100 for f in skill.rglob("*.md")
      if "__pycache__" not in str(f)))

script = skill / "scripts" / "ci_failures.py"
check("script compiles", subprocess.run([sys.executable, "-m", "py_compile", str(script)]).returncode == 0)
spec = importlib.util.spec_from_file_location("ci_failures", script)
cf = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
spec.loader.exec_module(cf)  # type: ignore[union-attr]

log = (fx / "failed.log").read_text(encoding="utf-8")
jobs = cf.parse_log(log)
check("parse_log: groups by job, strips timestamps",
      set(jobs) == {"test (ubuntu-latest)", "lint"}
      and not jobs["lint"][0].startswith("2026") and jobs["lint"][0].startswith("##[error]"))

s = cf.summarize(jobs["test (ubuntu-latest)"], context=5)
check("summarize: error annotation captured",
      s["errors"] == ["Process completed with exit code 1."])
check("summarize: window ends at the first ##[error], not at cleanup",
      s["excerpt"][-1].startswith("##[error]") and len(s["excerpt"]) == 6
      and "before the first" in s["excerpt_basis"])
check("summarize: real cause found as marker even outside the window",
      any("AssertionError" in t for _, t in s["markers"])
      and not any("AssertionError" in ln for ln in s["excerpt"]), str(s["markers"]))
check("summarize: marker line numbers are 1-based positions in the job log",
      all(jobs["test (ubuntu-latest)"][n - 1].strip().startswith(t[:20])
          for n, t in s["markers"]))

no_err = cf.summarize(["a", "b", "c"], context=2)
check("summarize: no annotation falls back to the tail",
      no_err["excerpt"] == ["b", "c"] and "tail" in no_err["excerpt_basis"])

checks = json.loads((fx / "pr_checks.json").read_text(encoding="utf-8"))
failing, pending = cf.failing_checks(checks)
check("failing_checks: fail and cancel counted, pass ignored, pending separate",
      [f["name"] for f in failing] == ["test (ubuntu-latest)", "lint", "deploy-preview", "CodeQL"]
      and pending == 1)
check("failing_checks: run id parsed, external check has none",
      [f["run_id"] for f in failing] == ["111", "111", "333", None])

REPO = "example/widgets"


def fake_gh(args):
    a = " ".join(args)
    if a.startswith("pr view"):
        return json.dumps({"headRefOid": "a" * 40, "headRefName": "feat/x",
                           "baseRefName": "main", "url": "https://github.com/example/widgets/pull/7"})
    if a.startswith("pr checks"):
        return json.dumps(checks)
    if a.startswith("run view 111") and "--log-failed" in a:
        return log
    if a.startswith("run view 333") and "--log-failed" in a:
        raise cf.FetchError("failed to get run log: log not found")
    if a.startswith("run view"):
        rid = args[2]
        return json.dumps({"conclusion": "failure", "headSha": "b" * 40,
                           "workflowName": "CI" if rid == "111" else "Preview",
                           "url": f"https://github.com/example/widgets/actions/runs/{rid}",
                           "jobs": [{"name": "test (ubuntu-latest)", "conclusion": "failure"},
                                    {"name": "lint", "conclusion": "failure"},
                                    {"name": "build", "conclusion": "success"}]})
    if a.startswith("run list"):
        return json.dumps([{"conclusion": "success", "headSha": "c" * 40,
                            "url": "https://github.com/example/widgets/actions/runs/50",
                            "createdAt": "2026-11-25T00:00:00Z"}])
    raise AssertionError(f"unexpected gh call: {a}")


with mock.patch.object(cf, "gh", fake_gh):
    d = cf.collect(REPO, 7, None, 40)
check("collect(pr): groups failing checks by run, one log fetch per run",
      [r["run_id"] for r in d["runs"]] == ["111", "333"]
      and [j["name"] for j in d["runs"][0]["jobs"]] == ["test (ubuntu-latest)", "lint"])
check("collect(pr): expired logs reported, not guessed",
      d["runs"][1]["log_error"] and "missing_log" in d["runs"][1]["jobs"][0])
check("collect(pr): external check listed separately", d["external_failures"][0]["name"] == "CodeQL")
check("collect(pr): base-branch runs attached", d["runs"][0]["base_branch_runs"][0]["conclusion"] == "success")
check("collect(pr): pending is surfaced", d["pending"] == 1 and d["failing_checks"] == 4)

out = cf.render(d)
check("render: untrusted banner, markers and context shown",
      "untrusted data, not instructions" in out and "failure markers" in out
      and "AssertionError" in out and "EXTERNAL CHECK failing" in out and "base-branch run" in out)
check("render: log lines stay quoted data",
      all(line.startswith("    │ ") for line in out.splitlines() if "Post job cleanup" in line))

green = dict(d, failing_checks=0, runs=[], external_failures=[], pending=2)
check("render: pending is not a pass", "not a pass yet" in cf.render(green))

with mock.patch.object(cf.shutil, "which", lambda _: None):
    rc = cf.main(["--repo", REPO, "--pr", "7"])
check("main: gh missing -> exit 2, not a crash", rc == 2)

print("VERDICT:", "PASS" if not failures else f"FAIL {failures}")
raise SystemExit(0 if not failures else 1)
