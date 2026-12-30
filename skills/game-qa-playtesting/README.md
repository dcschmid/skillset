# Game QA Playtesting

Plans and verifies gameplay playtests, scripted replays and end-to-end game scenarios. Use for Spieltests, Spielabläufe, save/reload and multiplayer regression checks.

Scope — Private. Excludes browser-only testing, isolated unit tests or tuning a reward curve.

## Invocation
In Claude Code use `/game-qa-playtesting` followed by the request. In Codex use
`$game-qa-playtesting`. In oh-my-pi ask `Use the game-qa-playtesting skill`.

- Prüfe per Replay, ob ein gespeicherter Dungeon nach dem Neustart Inventar und geöffnete Türen korrekt wiederherstellt.
- Design a gameplay playtest with a scripted replay, save reload and recovery checkpoints after controller disconnect.

## Direct tools
From this skill directory run `python3 scripts/check.py --help`.
Run `python3 scripts/check.py replay.json` with `{"required":["start","finish"],"observed":["start","interact","finish"]}`. Use one ordered trace per run. Extra events are allowed. Inspect forbidden transitions and values separately.
Use a separate output directory for captures. Check the verdict rules in
[SKILL.md](SKILL.md) before treating a measurement as approval.

## Interpreting the evidence
Before each replay define the completion oracle. For example, after a checkpoint reload compare the item ID set, quantities and equipped item to the pre-exit state. Record absence of duplicate rewards after a second reload. A screenshot of the menu alone cannot establish persistence.

## Verify
From the repository root run `tools/verify.sh game-qa-playtesting`.
Model probes use `skills/skill-orchestrator/scripts/skill-orchestrator eval --skill game-qa-playtesting --triggers`
and `eval --skill game-qa-playtesting --baseline` with the same executable.
