"""Read-only checks of selected active baselines and known advice conflicts."""
import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1] / "skills"
ASSETS = "game-asset-pipeline-shaders/SKILL.md"
QA_MAIN = "ultimate-testing-qa/SKILL.md"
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
              ("game-audio-sound-design/SKILL.md", r"Godot "), (ASSETS, r"^\*\*Godot ")],
    "defold": [("defold-development/SKILL.md", r"^Target baseline: \*\*Defold "),
              ("game-audio-sound-design/SKILL.md", r"Defold "), (ASSETS, r"^Adapter targets: \*\*Defold ")],
    "cwe": [("ultimate-security-hardening/references/security-standards.md", r"^\| CWE Top 25 \| ")],
    **{pkg: [(QA, rf"^\| {pkg}(?: / [^|]+)? \| ")] for pkg in
       ("playwright", "vitest", "axe-core", "msw", "@vitest/coverage-v8")},
}
for package, label in (("playwright", "Playwright"), ("vitest", "Vitest"),
                       ("axe-core", "axe-core"), ("msw", "MSW")):
    BASELINES[package].append((QA_MAIN, rf"\*\*{label} "))
BASELINES.update({
    "lighthouse": [(QA, r"^\| lighthouse / @lhci/cli \| "), (QA_MAIN, r"\*\*Lighthouse ")],
    "@lhci/cli": [(QA, r"^\| lighthouse / @lhci/cli \| [\d.]+ / "), (QA_MAIN, r" / @lhci/cli ")],
    "vite": [(QA, r"^nuxt [\d.]+, svelte [\d.]+, vite ")],
})
BASELINES["vitest"].append((QA, r"^\| @vitest/coverage-v8 \| [\d.]+ \| coverage \| requires vitest "))

# Read declared compatibility for the documented versions, independent of npm latest.
COMPATIBILITY = (
    ("astro", "engines", "node", "astro/references/versions.md",
     r"^\(([\d.]+) declares `([^`]+)`"),
    ("vitest", "peerDependencies", "vite", QA,
     r"^\| vitest \| ([\d.]+) \| unit/integration \| peer `vite ([^`]+)`"),
    ("@vitest/coverage-v8", "peerDependencies", "vitest", QA,
     r"^\| @vitest/coverage-v8 \| ([\d.]+) \| coverage \| requires vitest ([\d.]+)"),
)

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


def check_compatibility(root=ROOT, online=False, get=fetch, rules=COMPATIBILITY):
    status = 0
    for package, field, peer, path, pattern in rules:
        file = root / path
        matches = re.findall(pattern, file.read_text() if file.is_file() else "", re.M)
        if len(matches) != 1:
            print(f"CHECK {path} expected one {package} compatibility declaration")
            status = max(status, 1)
            continue
        version, declared = matches[0]
        declared = declared.replace(r"\|", "|")
        if not online:
            continue
        try:
            meta = json.loads(get(f"https://registry.npmjs.org/{package}/{version}"))
            actual = meta[field][peer]
        except (OSError, ValueError, TypeError, KeyError) as err:
            print(f"SKIP {package}@{version} {peer} metadata unavailable: {err}")
            status = 2
            continue
        if declared != actual:
            print(f"CHECK {path} {package}@{version} {peer} {declared} expected {actual}")
            status = max(status, 1)
        else:
            print(f"COMPAT {package}@{version} {peer} {actual}")
    return status


def check_profiles(root, projects):
    """Check declared project inputs without running project code."""
    status = 0
    checked = 0
    for profile in sorted(root.glob("*/profiles/*.md")):
        _, marker, inputs = profile.read_text().partition("\nLocal inputs\n")
        if not marker:
            continue
        paths = re.findall(r"^- `([^`]+)`$", inputs, re.M)
        if not paths:
            print(f"CHECK {profile.relative_to(root)} missing input list")
            status = max(status, 1)
        project = projects / profile.stem
        if not project.is_dir():
            print(f"SKIP {profile.relative_to(root)} project unavailable")
            status = 2
            continue
        for path in paths:
            checked += 1
            if ".." in Path(path).parts or Path(path).is_absolute() or not (project / path).is_file():
                print(f"CHECK {profile.relative_to(root)} missing or invalid {path}")
                status = max(status, 1)
    print(f"Checked {checked} project input references")
    return status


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
    parser.add_argument("--projects", type=Path, help="parent of local project checkouts")
    args = parser.parse_args()
    result = max(check(online=args.online), check_compatibility(online=args.online))
    if args.projects:
        result = max(result, check_profiles(ROOT, args.projects))
    print(("PASS", "REVIEW", "INCOMPLETE")[result], len(BASELINES), "baselines",
          "online" if args.online else "offline")
    raise SystemExit(result)
