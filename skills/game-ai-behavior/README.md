# Game AI Behavior

Designs and diagnoses NPC decisions, pursuit, patrols, overtaking and recovery. Use for Gegner-KI, Überholverhalten, enemy behavior or broken state transitions in games.

Scope — Private. Excludes player controls, difficulty rewards or model inference.

## Invocation
In Claude Code use `/game-ai-behavior` followed by the request. In Codex use
`$game-ai-behavior`. In oh-my-pi ask `Use the game-ai-behavior skill`.

- Die Gegner-KI wechselt ständig zwischen Verfolgen und Ausweichen. Analysiere die Zustandswechsel und plane einen Gegenversuch.
- Investigate a guard switching repeatedly between patrol and search after losing sight of the player.

## Direct tools
From this skill directory run `python3 scripts/check.py --help`.
Run `python3 scripts/check.py input.json`. Use `{"allowed":{"follow":["pass"],"pass":["follow"]},"trace":["follow","pass","follow"]}` for one agent in tick order. Consecutive identical states are dwell samples. A return pattern is a lead to inspect, never proof of a fault.
Use a separate output directory for captures. Check the verdict rules in
[SKILL.md](SKILL.md) before treating a measurement as approval.

Sample indices start at zero. Inspect repeated returns around the same threshold before adding hysteresis. A valid escape maneuver can also return to pursuit after two changes.

## Verify
From the repository root run `tools/verify.sh game-ai-behavior`.
Model probes use `skills/skill-orchestrator/scripts/skill-orchestrator eval --skill game-ai-behavior --triggers`
and `eval --skill game-ai-behavior --baseline` with the same executable.
