# Dependency Maintenance

Plans and verifies dependency upgrades, lockfile drift and compatibility. Use for Paketupdates, Abhängigkeiten aktualisieren, peer ranges or breaking changes.

Scope — Private and Working. Excludes general code cleanup, vulnerability triage alone or changing global toolchains.

## Invocation
In Claude Code use `/dependency-maintenance` followed by the request. In Codex use
`$dependency-maintenance`. In oh-my-pi ask `Use the dependency-maintenance skill`.

- Welche Abhängigkeiten können wir aktualisieren? Prüfe Paketupdates, Peer-Konflikte und Lockfile vor der Migration.
- Plan safe dependency upgrades across a workspace, checking lockfile drift, runtime floors and peer ranges.

## Direct tools
From this skill directory run `python3 scripts/check.py --help`.
Run `python3 scripts/check.py before/package.json after/package.json` for a section-aware direct dependency diff. Inspect the lockfile separately for resolved versions. For Rust use cargo tree --locked and review Cargo.lock alongside Cargo.toml.
Use a separate output directory for captures. Check the verdict rules in
[SKILL.md](SKILL.md) before treating a measurement as approval.

## Interpreting the evidence
Consult the package manager matching the lockfile. [pnpm outdated](https://pnpm.io/cli/outdated) reports available versions and [cargo tree](https://doc.rust-lang.org/cargo/commands/cargo-tree.html) shows dependency paths. A direct manifest diff cannot establish the installed graph.

## Verify
From the repository root run `tools/verify.sh dependency-maintenance`.
Model probes use `skills/skill-orchestrator/scripts/skill-orchestrator eval --skill dependency-maintenance --triggers`
and `eval --skill dependency-maintenance --baseline` with the same executable.
