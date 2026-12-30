# Game Performance Profiling

Profiles frame times, stutter, GPU/CPU bottlenecks and memory in games. Use for Framezeit, FPS-Einbrüche, Ruckler or frame pacing.

Scope — Private. Excludes web performance, static mesh inspection or game feel without timing issues.

## Invocation
In Claude Code use `/game-performance-profiling` followed by the request. In Codex use
`$game-performance-profiling`. In oh-my-pi ask `Use the game-performance-profiling skill`.

- Untersuche FPS-Einbrüche im Spiel mit Framezeitprofilen und grenze CPU, GPU und Shader-Ruckler ein.
- Profile frame pacing during a large enemy wave in a Rust game and isolate CPU and GPU costs.

## Direct tools
From this skill directory run `python3 scripts/check.py --help`.
Run `python3 scripts/check.py frames.json` with `{"target_fps":60,"frame_ms":[16,18,33]}` per capture. Percentiles use nearest rank. Short captures describe only those samples.
Use a separate output directory for captures. Check the verdict rules in
[SKILL.md](SKILL.md) before treating a measurement as approval.

## Interpreting the evidence
Use [Defold profiling](https://defold.com/manuals/profiling/) or the [Godot profiler](https://docs.godotengine.org/en/stable/tutorials/scripting/debug/the_profiler.html) for the corresponding engine. Keep renderer, simulation and presentation measurements separate. Never feed an aggregate percentile or a host resource polling interval into the raw frame array.

## Verify
From the repository root run `tools/verify.sh game-performance-profiling`.
Model probes use `skills/skill-orchestrator/scripts/skill-orchestrator eval --skill game-performance-profiling --triggers`
and `eval --skill game-performance-profiling --baseline` with the same executable.
