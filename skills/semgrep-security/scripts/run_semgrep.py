#!/usr/bin/env python3
"""run_semgrep.py — run Semgrep with the project's own rules and report one
honest status line plus findings.

Exit codes: 0 PASS · 1 FINDINGS · 2 INCOMPLETE / NOT RUN (semgrep missing,
scan errors) · 3 NOT RUN (no rule configuration chosen).

Never defaults to `--config auto`: that needs metrics enabled and registry
rules come from the network. Rules must come from --config or from a project
file (.semgrep.yml, .semgrep/, ...). Semgrep metrics are always off.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

CONFIG_CANDIDATES = (".semgrep.yml", ".semgrep.yaml", ".semgrep",
                     "semgrep.yml", "semgrep.yaml")
CI_FILES = (".gitlab-ci.yml", ".pre-commit-config.yaml")
SEVERITY_ORDER = {"ERROR": 0, "WARNING": 1, "INFO": 2}


def detect_config(root: Path) -> list[str]:
    return [str(root / c) for c in CONFIG_CANDIDATES if (root / c).exists()]


def ci_hints(root: Path) -> list[str]:
    """Existing Semgrep invocations in CI files, as hints only (not parsed)."""
    files = [root / f for f in CI_FILES]
    workflows = root / ".github" / "workflows"
    if workflows.is_dir():
        files += sorted(workflows.glob("*.y*ml"))
    hints = []
    for f in files:
        try:
            lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for n, line in enumerate(lines, 1):
            if "semgrep" in line.lower():
                hints.append(f"{f.relative_to(root)}:{n}: {line.strip()[:160]}")
    return hints


def finding_key(r: dict) -> tuple:
    sev = r.get("extra", {}).get("severity", "INFO")
    return (SEVERITY_ORDER.get(sev, 3), r.get("path", ""),
            r.get("start", {}).get("line", 0))


def render(status: str, reason: str, meta: dict, findings: list[dict],
           errors: list[dict]) -> str:
    out = [f"STATUS: {status}" + (f" ({reason})" if reason else "")]
    for k in ("semgrep", "config", "scope", "baseline", "scanned"):
        if meta.get(k):
            out.append(f"{k}: {meta[k]}")
    if findings:
        out.append(f"findings: {len(findings)}")
        for r in sorted(findings, key=finding_key):
            ex = r.get("extra", {})
            msg = " ".join(str(ex.get("message", "")).split())[:200]
            out.append(f"  {ex.get('severity', '?'):<7} "
                       f"{r.get('path')}:{r.get('start', {}).get('line')}  "
                       f"{r.get('check_id')} — {msg}")
    if errors:
        out.append(f"scan errors: {len(errors)}")
        for e in errors[:10]:
            msg = " ".join(str(e.get("message", "")).split())[:200]
            out.append(f"  {e.get('type', 'error')} {e.get('path', '')}: {msg}")
    for h in meta.get("ci_hints", []):
        out.append(f"ci-hint: {h}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument("paths", nargs="*", default=["."],
                    help="files/directories to scan (default: .)")
    ap.add_argument("--config", action="append", default=[],
                    help="rule file/dir/ruleset; repeatable")
    ap.add_argument("--baseline-commit", help="report only findings new "
                    "relative to this commit")
    ap.add_argument("--json-out", help="write the raw Semgrep JSON here")
    ap.add_argument("--max-seconds", type=int, default=900,
                    help="overall limit; expiry is INCOMPLETE (default 900)")
    args = ap.parse_args(argv)

    root = Path.cwd()
    meta: dict = {"scope": " ".join(args.paths)}
    if args.baseline_commit:
        meta["baseline"] = args.baseline_commit

    exe = shutil.which("semgrep")
    if not exe:
        print(render("NOT RUN", "semgrep is not on PATH; this is a coverage gap",
                     meta, [], []))
        return 2

    configs = args.config or detect_config(root)
    if not configs:
        meta["ci_hints"] = ci_hints(root)
        print(render("NOT RUN", "no rule configuration found or given; ask "
                     "which rules to use, do not default to --config auto",
                     meta, [], []))
        return 3
    meta["config"] = ", ".join(configs)

    cmd = [exe, "scan", "--metrics=off", "--disable-version-check", "--quiet",
           "--json"]
    for c in configs:
        cmd += ["--config", c]
    if args.baseline_commit:
        cmd += ["--baseline-commit", args.baseline_commit]
    cmd += args.paths

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=args.max_seconds)
    except subprocess.TimeoutExpired:
        print(render("INCOMPLETE", f"timed out after {args.max_seconds}s",
                     meta, [], []))
        return 2

    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        tail = " ".join(proc.stderr.split())[-300:]
        print(render("INCOMPLETE", f"semgrep exit {proc.returncode}, no JSON "
                     f"result: {tail}", meta, [], []))
        return 2

    if args.json_out:
        Path(args.json_out).write_text(proc.stdout, encoding="utf-8")

    findings = data.get("results", [])
    errors = data.get("errors", [])
    meta["semgrep"] = data.get("version", "unknown")
    scanned = data.get("paths", {}).get("scanned")
    skipped = data.get("paths", {}).get("skipped")
    if scanned is not None:
        meta["scanned"] = f"{len(scanned)} files" + (
            f", {len(skipped)} skipped" if skipped else "")

    if errors:
        print(render("INCOMPLETE", f"{len(errors)} scan error(s); findings "
                     "may be missing", meta, findings, errors))
        return 2
    if findings:
        print(render("FINDINGS", "", meta, findings, errors))
        return 1
    print(render("PASS", "no findings from the configured rules in this "
                 "scope; not a statement that the code is secure",
                 meta, findings, errors))
    return 0


if __name__ == "__main__":
    sys.exit(main())
