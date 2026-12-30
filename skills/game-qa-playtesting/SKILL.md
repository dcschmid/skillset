---
name: game-qa-playtesting
description: >
  Plans and verifies gameplay playtests, scripted replays and end-to-end game scenarios. Use for Spieltests, Spielabläufe, save/reload and multiplayer regression checks.
---

# Game QA Playtesting

## When to use
Design a gameplay playtest with a scripted replay, save reload and recovery checkpoints after controller disconnect.

Do not use for browser-only testing, isolated unit tests or tuning a reward curve.

## Workflow
Load a profile only for an explicitly named project. Run project commands from its root.
[Riffcharged Racing / Riff Racers](profiles/riff-racers.md), [thunderwake](profiles/thunderwake.md)
Use the project’s runtime, input model and test harness. In Rust, inspect Cargo.toml, Cargo.lock and the actual crates before choosing engine APIs.

1. Define the player journey as preconditions, player inputs, ordered state transitions and postconditions. Select builds, platforms, devices, player counts and seeds from the project matrix. Include a failure path and recovery.
2. Use disposable save directories and isolated test sessions. Run the existing smoke suite first, then replay each scenario from a clean start. Record checkpoints from actual state or visual evidence. Treat timeout, crash and desync as failures for the affected path.
3. For persistence compare inventory, progression and settings after restart. For multiplayer compare participant and authority state after disconnect and reconnect. Include controller hot-plug where supported.
4. Minimize failures by replaying the shortest failing sequence. Report expected versus observed state, first divergence, logs and reproduction rate. Retest the original sequence and unaffected controls.

## Evidence and verdict
For the evidence gap below always report both codes, even in a short answer. Use
`REVIEW_REQUIRED — CHECKPOINT_UNVERIFIED` followed by the reason and the next check.

Mark a successful process with missing required observations CHECKPOINT_UNVERIFIED. A witnessed incorrect transition is a FAIL.
Report PASS for tested criteria met, FAIL for a demonstrated breach, and REVIEW_REQUIRED
for missing evidence. Separate observations, inferences and remaining risks.
Cite the build, inputs and reproduction command. Preserve originals and use a fresh
directory for each run. Keep credentials and personal data out of reports.

## Local check
Use Python 3 to run [scripts/check.py](scripts/check.py) from this skill directory.
Run `python3 scripts/check.py replay.json` with `{"required":["start","finish"],"observed":["start","interact","finish"]}`. Use one ordered trace per run. Extra events are allowed. Inspect forbidden transitions and values separately.
The helper reads local data only. Exit 0 means the calculation completed, 2 means
input or tooling was unavailable or invalid. Evaluate the result against the project criteria.
