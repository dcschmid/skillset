---
name: game-ai-behavior
description: >
  Designs and diagnoses NPC decisions, pursuit, patrols, overtaking and recovery. Use for
  Gegner-KI, Überholverhalten, enemy behavior or broken state transitions in games.
---

# Game AI Behavior

## When to use
Design or diagnose agent decisions in patrol, combat, companion, traffic or resource-gathering systems.

Do not use for player controls, difficulty rewards or model inference.

## Workflow
Load a profile only for an explicitly named project. Run project commands from its root.
[Riffcharged Racing / Riff Racers](profiles/riff-racers.md), [thunderwake](profiles/thunderwake.md)
Use the project’s runtime, input model and test harness. In Rust, inspect Cargo.toml, Cargo.lock and the actual crates before choosing engine APIs.

1. Reproduce the decision with a fixed seed, tick rate and spawn. Log agent ID, perceived state, eligible actions, chosen action, reason and target. Distinguish stale sensing from a bad decision and failed movement.
2. Draw legal transitions with guards, priorities and exit conditions. Use the existing state machine or planner. Prefer predictable tie-breaking. Separate entry and exit thresholds for noisy signals. Keep immediate hazard overrides available.
3. Test target loss, interrupted tasks and contention for a shared resource. For a patrol, block a waypoint. For a companion, cross a one-way ledge. For traffic, close an occupied gap. Give recovery a progress metric, timeout and bounded retries.
4. Replay crowded scenes, dead ends and interrupted actions. Compare transition counts, time stuck, collision rate and completion across seeds. Preserve the information available to players and the authoritative simulation.

## Evidence and verdict
When the temporal decision trace is missing, report exactly `REVIEW_REQUIRED — AI_TRACE_MISSING` followed by the missing check. Include both codes even in short answers.
Report PASS for tested criteria met, FAIL for a demonstrated breach, and REVIEW_REQUIRED
for missing evidence. Separate observations, inferences and remaining risks.
Cite the build, inputs and reproduction command. Preserve originals and use a fresh
directory for each run. Keep credentials and personal data out of reports.

## Local check
Use Python 3 to run [scripts/check.py](scripts/check.py) from this skill directory.
Run `python3 scripts/check.py input.json`. Use `{"allowed":{"follow":["pass"],"pass":["follow"]},"trace":["follow","pass","follow"]}` for one agent in tick order. Consecutive identical states are dwell samples. A return pattern is a lead to inspect, never proof of a fault.
The helper reads local data only. Exit 0 means the calculation completed, 2 means
input or tooling was unavailable or invalid. Evaluate the result against the project criteria.
