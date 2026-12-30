---
name: game-performance-profiling
description: >
  Profiles frame times, stutter, GPU/CPU bottlenecks and memory in games. Use for Framezeit, FPS-Einbrüche, Ruckler or frame pacing.
---

# Game Performance Profiling

## When to use
Profile game frame pacing and isolate GPU versus CPU bottlenecks from repeatable captures of combat, traversal, menus or simulation workloads.

Do not use for web performance, static mesh inspection or game feel without timing issues.

## Workflow
Load a profile only for an explicitly named project. Run project commands from its root.
[Riffcharged Racing / Riff Racers](profiles/riff-racers.md), [thunderwake](profiles/thunderwake.md)
Use the project’s runtime, input model and test harness. In Rust, inspect Cargo.toml, Cargo.lock and the actual crates before choosing engine APIs.

1. Pin build, hardware, driver, renderer, resolution, refresh, frame cap, power state, scene and input script. Derive a frame budget in ms from 1000 / target FPS. Keep cold start and steady state separate.
2. Repeat a representative route with the same warm-up. Measure presented intervals, simulation, CPU submission, GPU timings, allocations and resident memory when available. Record profiler overhead and missing samples.
3. Compare p50, p95, p99, worst contiguous over-budget streak and time of spikes per run. Inspect raw traces around spikes. Separate caps, sync waits, shader compilation, streaming, GC and persistent growth.
4. Test one causal prediction with a reversible perturbation such as resolution scaling. CPU and GPU can overlap. Confirm attribution with matching timers. Rerun the release build and check visual parity and input latency.

## Evidence and verdict
For the evidence gap below always report both codes, even in a short answer. Use
`REVIEW_REQUIRED — BOTTLENECK_UNVERIFIED` followed by the reason and the next check.

Use BOTTLENECK_UNVERIFIED if only aggregate FPS or frame intervals are known. Compare budgets per scenario before recommending an optimization.
Report PASS for tested criteria met, FAIL for a demonstrated breach, and REVIEW_REQUIRED
for missing evidence. Separate observations, inferences and remaining risks.
Cite the build, inputs and reproduction command. Preserve originals and use a fresh
directory for each run. Keep credentials and personal data out of reports.

## Local check
Use Python 3 to run [scripts/check.py](scripts/check.py) from this skill directory.
Run `python3 scripts/check.py frames.json` with `{"target_fps":60,"frame_ms":[16,18,33]}` per capture. Percentiles use nearest rank. Short captures describe only those samples.
The helper reads local data only. Exit 0 means the calculation completed, 2 means
input or tooling was unavailable or invalid. Evaluate the result against the project criteria.
