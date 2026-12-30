# Cross Platform Compatibility

Checks OS portability, filenames, platform assumptions and runtime coverage. Use for Plattformkompatibilität, Windows-Pfade or Linux and Windows differences.

Scope — Private and Working. Excludes release coordination alone, browser layout or package upgrades.

## Invocation
In Claude Code use `/cross-platform-compatibility` followed by the request. In Codex use
`$cross-platform-compatibility`. In oh-my-pi ask `Use the cross-platform-compatibility skill`.

- Prüfe die Plattformkompatibilität zwischen Linux und Windows auf Dateinamenkonflikte und Probleme beim nativen Start.
- Audit OS portability for case collisions, Windows filenames and native launch coverage.

## Direct tools
From this skill directory run `python3 scripts/check.py --help`.
Run `python3 scripts/check.py input.json`. Use `["assets/Kart.png","assets/kart.png"]` with forward-slash relative paths. The helper flags potential Unicode, case and Windows naming conflicts. Confirm findings on the actual filesystem.
Use a separate output directory for captures. Check the verdict rules in
[SKILL.md](SKILL.md) before treating a measurement as approval.

Review [Windows filename rules](https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file) on the supported OS. The helper is a conservative portability check. It cannot infer filesystem case policy or path length limits.

## Verify
From the repository root run `tools/verify.sh cross-platform-compatibility`.
Model probes use `skills/skill-orchestrator/scripts/skill-orchestrator eval --skill cross-platform-compatibility --triggers`
and `eval --skill cross-platform-compatibility --baseline` with the same executable.
