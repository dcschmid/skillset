# Game Feel Polish

Tunes game feel, jump timing, controller response, camera lag and hit feedback. Use for Spielgefühl, schwammige Steuerung, Kameraruckeln or impact timing.

Scope — Private. Excludes economy tuning, asset generation or low FPS diagnosis alone.

## Invocation
In Claude Code use `/game-feel-polish` followed by the request. In Codex use
`$game-feel-polish`. In oh-my-pi ask `Use the game-feel-polish skill`.

- Die Kamera zieht nach einer Rolle zu lange nach. Wie lässt sich die Verzögerung vom Eingabeverhalten trennen?
- Tune jump buffering and landing feedback using paired input trials.

## Direct tools
From this skill directory run `python3 scripts/check.py --help`.
Run `python3 scripts/check.py taps.json` on aligned millisecond timestamps, e.g. `[{"input":0,"simulation":8,"visible":24}]`. Use null for a missed response. Supply one device and variant per file.
Use a separate output directory for captures. Check the verdict rules in
[SKILL.md](SKILL.md) before treating a measurement as approval.

## Interpreting the evidence
Keep remapped controls available during trials. Check [configurable input guidance](https://gameaccessibilityguidelines.com/allow-controls-to-be-remapped-reconfigured/). Report the observation point for each timing. A browser animation callback provides a scheduling proxy. Measuring physical latency needs synchronized observation of the device and display.

## Verify
From the repository root run `tools/verify.sh game-feel-polish`.
Model probes use `skills/skill-orchestrator/scripts/skill-orchestrator eval --skill game-feel-polish --triggers`
and `eval --skill game-feel-polish --baseline` with the same executable.
