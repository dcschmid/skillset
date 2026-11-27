#!/usr/bin/env python3
"""test_skill.py — semgrep-security validation (repo convention: python3
runner, parseable VERDICT). Covers: structure, frontmatter, README usage guide,
evidence discipline, status vocabulary, and the run_semgrep.py exit-code
contract against local fixtures (scan checks SKIP, never pass, without
semgrep installed)."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

skill = Path(__file__).resolve().parent.parent
fx = skill / "tests" / "fixtures"
script = skill / "scripts" / "run_semgrep.py"
failures: list[str] = []
skipped: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"{'ok  ' if ok else 'FAIL'} {name}" + (f"  {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(name)


def skip(name: str, why: str) -> None:
    print(f"SKIP {name}  {why}")
    skipped.append(name)


def run(args: list[str], cwd: Path, path_env: str | None = None):
    env = dict(os.environ)
    if path_env is not None:
        env["PATH"] = path_env
    p = subprocess.run([sys.executable, str(script), *args], cwd=cwd,
                       capture_output=True, text=True, env=env, timeout=300)
    return p.returncode, p.stdout


skill_md = skill / "SKILL.md"
check("SKILL.md exists", skill_md.is_file())
text = skill_md.read_text(encoding="utf-8")
fm = text.split("---")[1] if text.startswith("---") else ""
check("frontmatter name==dir", "name: semgrep-security" in fm)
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
      and "semgrep-security" in (skill / "README.md").read_text(encoding="utf-8"))
check("repo-config precedence", "repository" in text.lower())
check("status vocabulary", all(w in text for w in ("PASS", "FINDINGS", "INCOMPLETE", "NOT RUN")))
check("never defaults to auto config", "--config auto" in text and "never" in text.lower())
check("findings-as-evidence discipline", "evidence" in text.lower()
      and "FALSE-POSITIVE" in text)
check("triage reference exists and is linked",
      (skill / "references" / "triage.md").is_file() and "references/triage.md" in text)
check("no empty files", all(f.stat().st_size > 100 for f in skill.rglob("*.md")
      if "__pycache__" not in str(f)))
check("script compiles", subprocess.run([sys.executable, "-m", "py_compile", str(script)]).returncode == 0)

# --- contract that needs no semgrep -----------------------------------------
with tempfile.TemporaryDirectory() as empty_path, tempfile.TemporaryDirectory() as work:
    rc, out = run([], Path(work), path_env=empty_path)
    check("missing semgrep -> NOT RUN, exit 2", rc == 2 and "STATUS: NOT RUN" in out, f"rc={rc} {out[:120]}")

# --- contract that needs semgrep --------------------------------------------
if not shutil.which("semgrep"):
    for n in ("no config -> NOT RUN exit 3", "vulnerable -> FINDINGS exit 1",
              "clean -> PASS exit 0", "bad config -> INCOMPLETE exit 2",
              "project .semgrep.yml is auto-detected"):
        skip(n, "semgrep not installed")
else:
    with tempfile.TemporaryDirectory() as work:
        w = Path(work)
        shutil.copy(fx / "clean.py", w / "clean.py")
        rc, out = run([], w)
        check("no config -> NOT RUN exit 3", rc == 3 and "STATUS: NOT RUN" in out
              and "--config auto" in out, f"rc={rc} {out[:160]}")

        rc, out = run(["--config", str(fx / "rules.yml"), str(fx / "vulnerable.py")], w)
        check("vulnerable -> FINDINGS exit 1",
              rc == 1 and "STATUS: FINDINGS" in out and "fixture.no-eval" in out,
              f"rc={rc} {out[:200]}")

        rc, out = run(["--config", str(fx / "rules.yml"), str(fx / "clean.py")], w)
        check("clean -> PASS exit 0", rc == 0 and "STATUS: PASS" in out
              and "not a statement that the code is secure" in out, f"rc={rc} {out[:200]}")

        rc, out = run(["--config", str(w / "does-not-exist.yml"), "clean.py"], w)
        check("bad config -> INCOMPLETE exit 2",
              rc == 2 and "STATUS: INCOMPLETE" in out, f"rc={rc} {out[:200]}")

        shutil.copy(fx / "rules.yml", w / ".semgrep.yml")
        shutil.copy(fx / "vulnerable.py", w / "vulnerable.py")
        rc, out = run(["vulnerable.py"], w)
        check("project .semgrep.yml is auto-detected",
              rc == 1 and "STATUS: FINDINGS" in out, f"rc={rc} {out[:200]}")

print("VERDICT:", "PASS" if not failures else f"FAIL {failures}"
      + (f" (skipped: {len(skipped)})" if skipped else ""))
if not failures and skipped:
    print(f"NOTE: {len(skipped)} scan check(s) skipped — semgrep not installed")
raise SystemExit(0 if not failures else 1)
