"""Read-only checks of selected active baselines and known advice conflicts."""
import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1] / "skills"
POLICY = "react-nextjs/references/version-policy.md"
QA = "ultimate-testing-qa/references/standards.md"
# First entry is authoritative offline. Only match designated baseline declarations.
BASELINES = {
    "astro": [
        ("astro/references/versions.md", r"^BASELINE += astro "),
        ("astro/SKILL.md", r"^Target baseline: \*\*Astro "),
        ("astro/references/fundamentals.md", r"^data\. Baseline: "),
        ("seo-performance/references/astro.md", r"Baseline verified: Astro "),
        ("ultimate-i18n-localization/adapters/astro/NOTES.md", r"^# .*routing \(astro "),
        (QA, r"^Framework context .*: astro "),
    ],
    "node-lts": [(POLICY, r"^NODE_LTS += "), ("react-nextjs/SKILL.md", r"\*\*Node LTS ")],
    "react": [(POLICY, r"^REACT += "), ("react-nextjs/SKILL.md", r"\*\*React ")],
    "next": [(POLICY, r"^NEXT += "), ("react-nextjs/SKILL.md", r"\*\*Next\.js ")],
    "typescript": [(POLICY, r"^TYPESCRIPT += ")],
    "godot": [("godot/SKILL.md", r"^Target baseline: \*\*Godot "),
              ("game-audio-sound-design/SKILL.md", r"Godot ")],
    "defold": [("defold-development/SKILL.md", r"^Target baseline: \*\*Defold "),
              ("game-audio-sound-design/SKILL.md", r"Defold ")],
    "cwe": [("ultimate-security-hardening/references/security-standards.md", r"^\| CWE Top 25 \| ")],
    **{pkg: [(QA, rf"^\| {pkg}(?: / [^|]+)? \| ")] for pkg in
       ("playwright", "vitest", "axe-core", "msw", "@vitest/coverage-v8")},
}
CONFLICTS = {
    "seo-performance": r"INP (?:is )?(?:field.only|not lab.reproducible)",
    "ultimate-testing-qa": r"Vitest major (?:MUST match|follows)|matching Vitest major|matching vitest minor",
    "game-audio-sound-design": r"audioop (?:is )?(?:gone|removed) (?:in|since) 3\.14",
}


def fetch(url):
    with urlopen(url, timeout=12) as response:
        return response.read().decode()


def latest(key):
    if key == "node-lts":
        releases = json.loads(fetch("https://nodejs.org/dist/index.json"))
        return str(max(int(row["version"][1:].split(".")[0]) for row in releases if row["lts"]))
    if key == "cwe":
        page = fetch("https://cwe.mitre.org/top25/")
        return max(re.findall(r"\b(20\d\d) CWE Top 25", page))
    if key in ("godot", "defold"):
        owner = "godotengine" if key == "godot" else key
        url = f"https://api.github.com/repos/{owner}/{key}/releases/latest"
        return json.loads(fetch(url))["tag_name"].removeprefix("v").removesuffix("-stable")
    return json.loads(fetch(f"https://registry.npmjs.org/{key}/latest"))["version"]


def check(root=ROOT, online=False, rules=BASELINES, probe=latest):
    status = 0
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs = {k: pool.submit(probe, k) for k in rules} if online else {}
        for key, entries in rules.items():
            expected = None
            if online:
                try:
                    expected = jobs[key].result()
                    print(f"UPSTREAM {key} {expected}")
                except (OSError, ValueError, KeyError, TypeError) as err:
                    print(f"SKIP {key} {err}")
                    status = 2
            for path, prefix in entries:
                file = root / path
                data = file.read_text() if file.is_file() else ""
                matches = list(re.finditer(prefix + r"(\d+(?:\.\d+)*)", data, re.M))
                if len(matches) != 1:
                    print(f"CHECK {path} expected one {key} baseline, found {len(matches)}")
                    status = max(status, 1)
                    continue
                match = matches[0]
                expected = expected or match[1]
                if match[1] != expected:
                    line = data.count("\n", 0, match.start()) + 1
                    print(f"CHECK {path}:{line} {key} {match[1]} expected {expected}")
                    status = max(status, 1)
    for skill, pattern in CONFLICTS.items():
        folder = root / skill
        for path in [folder / "SKILL.md", *(folder / "references").glob("*.md")]:
            if path.exists():
                for n, line in enumerate(path.read_text().splitlines(), 1):
                    if re.search(pattern, line, re.I):
                        print(f"CHECK {path.relative_to(root)}:{n} {line.strip()}")
                        status = max(status, 1)
    return status


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true")
    args = parser.parse_args()
    result = check(online=args.online)
    print(("PASS", "REVIEW", "INCOMPLETE")[result], len(BASELINES), "baselines",
          "online" if args.online else "offline")
    raise SystemExit(result)
