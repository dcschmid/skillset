# Game Release Engineering

Checks game release candidates, bundles, launcher updates and rollback readiness. Use for Spielveröffentlichung, Release-Freigabe or game packaging.

Scope — Private. Excludes publishing a website, general CI failures or upgrading libraries.

## Invocation
In Claude Code use `/game-release-engineering` followed by the request. In Codex use
`$game-release-engineering`. In oh-my-pi ask `Use the game-release-engineering skill`.

- Prüfe die Release-Freigabe für unser Spiel mit Launcher-Update, Paketprüfung und Rollback auf jeder Zielplattform.
- Review game release readiness for a packaged build, including upgrade, clean install and rollback evidence.

## Direct tools
From this skill directory run `python3 scripts/check.py --help`.
Run `python3 scripts/check.py input.json`. Use `{"build":"b1","required":{"linux":["launch"]},"results":[{"build":"b1","target":"linux","gate":"launch","status":"PASS","evidence":"launch.log"}]}`. Evidence paths are relative to the JSON folder. Use PASS, FAIL or UNTESTED. Review log contents and artifact identity manually.
Use a separate output directory for captures. Check the verdict rules in
[SKILL.md](SKILL.md) before treating a measurement as approval.

A nonempty evidence file establishes presence only. Check its contents, build identity and actual target. The helper never runs the supplied files. Keep the candidate matrix independent of the test results so a missing test cannot silently reduce scope.

## Verify
From the repository root run `tools/verify.sh game-release-engineering`.
Model probes use `skills/skill-orchestrator/scripts/skill-orchestrator eval --skill game-release-engineering --triggers`
and `eval --skill game-release-engineering --baseline` with the same executable.
