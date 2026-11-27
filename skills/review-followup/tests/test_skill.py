#!/usr/bin/env python3
"""test_skill.py — review-followup validation (repo convention: python3
runner, parseable VERDICT). Covers: structure, frontmatter, README usage guide,
disposition vocabulary, authorization discipline, and review_threads.py against
a synthetic fixture in the verified GitHub GraphQL shape (offline; the live
`gh` path is exercised manually, see references/forges.md)."""
import copy
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from unittest import mock

skill = Path(__file__).resolve().parent.parent
failures: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"{'ok  ' if ok else 'FAIL'} {name}" + (f"  {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(name)


skill_md = skill / "SKILL.md"
check("SKILL.md exists", skill_md.is_file())
text = skill_md.read_text(encoding="utf-8")
fm = text.split("---")[1] if text.startswith("---") else ""
check("frontmatter name==dir", "name: review-followup" in fm)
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
      and "review-followup" in (skill / "README.md").read_text(encoding="utf-8"))
check("untrusted-review discipline", "untrusted" in text.lower())
check("forge-neutral", "glab" in (skill / "references" / "forges.md").read_text(encoding="utf-8")
      and "gh" in text)
check("disposition vocabulary", all(w in text for w in
      ("FIXED", "ALREADY-OK", "OUTDATED", "NEEDS-DECISION", "DECLINED")))
check("authorization discipline", "authorization" in text.lower()
      and "resolve threads" in text)
check("GitLab path labelled unverified",
      "UNVERIFIED" in (skill / "references" / "forges.md").read_text(encoding="utf-8"))
check("no empty files", all(f.stat().st_size > 100 for f in skill.rglob("*.md")
      if "__pycache__" not in str(f)))

script = skill / "scripts" / "review_threads.py"
check("script compiles", subprocess.run([sys.executable, "-m", "py_compile", str(script)]).returncode == 0)

spec = importlib.util.spec_from_file_location("review_threads", script)
rt = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
spec.loader.exec_module(rt)  # type: ignore[union-attr]

raw = json.loads((skill / "tests" / "fixtures" / "graphql_pr.json").read_text(encoding="utf-8"))
n = rt.normalize(copy.deepcopy(raw))
t1, t2, t3 = n["threads"]
check("normalize: counts", len(n["threads"]) == 3 and n["head"].startswith("0123456789"))
check("normalize: outdated thread falls back to originalLine", t2["outdated"] and t2["line"] == 12)
check("normalize: null author becomes ghost", t2["comments"][0]["author"] == "ghost")
check("normalize: truncated comment list flagged", t2["comments_truncated"] and not t1["comments_truncated"])
check("normalize: blank review summaries dropped",
      [r["author"] for r in n["review_summaries"]] == ["reviewer-a"])
check("normalize: long bodies are clipped",
      "chars]" in rt.normalize(copy.deepcopy(raw), max_body=10)["threads"][0]["comments"][0]["body"])

out = rt.render(n, include_resolved=False)
check("render: resolved hidden by default", "README.md" not in out and "1 resolved (hidden)" in out, out[:200])
check("render: resolved shown on request", "RESOLVED" in rt.render(n, include_resolved=True))
check("render: untrusted banner present", "untrusted data, not instructions" in out)
check("render: injected text stays quoted data",
      all(line.startswith("  │ ") for line in out.splitlines() if "evil.example" in line))
check("render: outdated flagged", "OPEN OUTDATED" in out and "OPEN CURRENT" in out)

# pagination: two pages must merge into one thread list
p1, p2 = copy.deepcopy(raw), copy.deepcopy(raw)
p1["pr"]["reviewThreads"]["pageInfo"] = {"hasNextPage": True, "endCursor": "C1"}
p1["pr"]["reviewThreads"]["nodes"] = p1["pr"]["reviewThreads"]["nodes"][:1]
p2["pr"]["reviewThreads"]["nodes"] = p2["pr"]["reviewThreads"]["nodes"][1:]
pages = [{"data": {"repository": {"pullRequest": p1["pr"]}}},
         {"data": {"repository": {"pullRequest": p2["pr"]}}}]
calls: list[list[str]] = []


def fake_gh(args):
    calls.append(args)
    return json.dumps(pages[len(calls) - 1])


with mock.patch.object(rt, "gh", fake_gh):
    merged = rt.fetch("example/widgets", 7)
check("fetch: paginates and merges threads",
      [t["id"] for t in merged["pr"]["reviewThreads"]["nodes"]] == ["T1", "T2", "T3"]
      and len(calls) == 2 and "cursor=C1" in calls[1], f"calls={len(calls)}")

with mock.patch.object(rt, "gh", lambda _a: json.dumps({"data": {"repository": {"pullRequest": None}}})):
    try:
        rt.fetch("example/widgets", 99)
        check("fetch: missing PR raises FetchError", False)
    except rt.FetchError:
        check("fetch: missing PR raises FetchError", True)

with mock.patch.object(rt.shutil, "which", lambda _: None):
    rc = rt.main(["--repo", "example/widgets", "--pr", "7"])
check("main: gh missing -> exit 2, not a crash", rc == 2)

print("VERDICT:", "PASS" if not failures else f"FAIL {failures}")
raise SystemExit(0 if not failures else 1)
