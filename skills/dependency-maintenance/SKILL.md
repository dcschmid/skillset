---
name: dependency-maintenance
description: >
  Plans and verifies dependency upgrades, lockfile drift and compatibility. Use for Paketupdates, Abhängigkeiten aktualisieren, peer ranges or breaking changes.
---

# Dependency Maintenance

## When to use
Plan safe dependency upgrades across a workspace, checking lockfile drift, runtime floors and peer ranges.

Do not use for general code cleanup, vulnerability triage alone or changing global toolchains.

## Workflow
Load a profile only for an explicitly named project. Run project commands from its root.
[brimframe](profiles/brimframe.md), [thunderwake](profiles/thunderwake.md)

1. Identify the ecosystem, workspace root, package manager pin, runtime, registry and lockfile. Inspect existing scripts and CI. Start with a clean baseline test or record pre-existing failures. Respect project version constraints.
2. Inventory direct and transitive packages separately. Inspect resolved versions using the native locked dependency graph. Check official release notes, runtime floors, peer ranges, deprecations, migrations and support windows before choosing a candidate.
3. Group tightly coupled packages. For authorized changes use the project package manager and smallest compatible update. Review sources, install scripts, new transitives and lockfile churn. Keep credentials local. Avoid force flags and blanket lockfile deletion.
4. Verify a frozen install in isolation and run relevant build, tests and smoke paths. Compare bundle or binary size where material. Report old, candidate, selected, blockers, evidence and rollback files.

## Evidence and verdict
For the evidence gap below always report both codes, even in a short answer. Use
`REVIEW_REQUIRED — RUNTIME_BLOCKED` followed by the reason and the next check.

Use RUNTIME_BLOCKED when the candidate excludes the pinned runtime. Preserve the pin and defer approval until a compatible candidate or authorized migration is verified.
Report PASS for tested criteria met, FAIL for a demonstrated breach, and REVIEW_REQUIRED
for missing evidence. Separate observations, inferences and remaining risks.
Cite the build, inputs and reproduction command. Preserve originals and use a fresh
directory for each run. Keep credentials and personal data out of reports.

## Local check
Use Python 3 to run [scripts/check.py](scripts/check.py) from this skill directory.
Run `python3 scripts/check.py before/package.json after/package.json` for a section-aware direct dependency diff. Inspect the lockfile separately for resolved versions. For Rust use cargo tree --locked and review Cargo.lock alongside Cargo.toml.
The helper reads local data only. Exit 0 means the calculation completed, 2 means
input or tooling was unavailable or invalid. Evaluate the result against the project criteria.
