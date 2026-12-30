# Game Design Balancing

Evaluates game balance, difficulty curves, progression and reward economies. Use for Balancing, Schwierigkeitskurve, Belohnungen or dominant strategies.

Scope — Private. Excludes controller feel, frame pacing or fixing a broken game state.

## Invocation
In Claude Code use `/game-design-balancing` followed by the request. In Codex use
`$game-design-balancing`. In oh-my-pi ask `Use the game-design-balancing skill`.

- Prüfe das Balancing der Belohnungen, die Schwierigkeitskurve und die Zeit bis zur ersten Freischaltung für Anfänger.
- Balance the game reward economy and progression curve for novice and expert cohorts, including failed attempts.

## Direct tools
From this skill directory run `python3 scripts/check.py --help`.
For combat, puzzles or survival run `python3 scripts/check.py encounters.json` with
`{"mode":"encounter","runs":[{"won":true,"seconds":40},{"won":false,"seconds":16}]}`.
Compare win rates and median durations for wins and losses separately. Missing groups return null.
Keep difficulty, player experience and scenario consistent within a cohort.

Run `python3 scripts/check.py economy.json` with `{"remaining":20,"runs":[{"earned":6,"spent":1,"seconds":60,"won":true}]}`. Use integer currency units and one cohort. Projection assumes repeating the observed average, with no caps or other costs.
Use a separate output directory for captures. Check the verdict rules in
[SKILL.md](SKILL.md) before treating a measurement as approval.

## Interpreting the evidence
If the measured cohort contains runs with different payouts, compare both guaranteed and average progression. An average projection can hide long losing streaks. Report the first unlock distribution from ordered traces when available. Model debt floors, caps and one-time rewards separately.

## Verify
From the repository root run `tools/verify.sh game-design-balancing`.
Model probes use `skills/skill-orchestrator/scripts/skill-orchestrator eval --skill game-design-balancing --triggers`
and `eval --skill game-design-balancing --baseline` with the same executable.
