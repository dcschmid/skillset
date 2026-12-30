---
name: game-feel-polish
description: >
  Tunes game feel, jump timing, controller response, camera lag and hit feedback. Use for
  Spielgefühl, schwammige Steuerung, Kameraruckeln or impact timing.
---

# Game Feel Polish

## When to use
Tune input response, movement, camera behavior and impact timing across devices.

Do not use for economy tuning, asset generation or low FPS diagnosis alone.

## Workflow
Load a profile only for an explicitly named project. Run project commands from its root.
[Riffcharged Racing / Riff Racers](profiles/riff-racers.md), [thunderwake](profiles/thunderwake.md)
Use the project’s runtime, input model and test harness. In Rust, inspect Cargo.toml, Cargo.lock and the actual crates before choosing engine APIs.

1. Choose one player action, device and outcome. Record dead zone, input sampling, simulation tick, render cadence, camera smoothing and accessibility settings. Capture a neutral start, tap, hold, release and reversal.
2. Trace input, simulation response and visible feedback on one monotonic clock. Distinguish frame presentation from internal render submission. Record missed actions separately and compare paired trials.
3. Change one parameter at a time. For jumps, isolate input buffering, edge grace time and variable height. For turns, separate acceleration, release damping and camera lag. For a hit align pose, sound and flash with the confirmed event. Preserve physics, multiplayer timing and opt-outs unless explicitly in scope.
4. Replay both variants at supported frame rates and devices. Check overshoot, lost taps, motion comfort and reduced-motion behavior. Ask for player preference only when it determines the decision.

## Evidence and verdict
For the evidence gap below always report both codes, even in a short answer. Use
`REVIEW_REQUIRED — LATENCY_UNVERIFIED` followed by the reason and the next check.

Use LATENCY_UNVERIFIED when event clocks cannot be aligned. Never infer physical display latency from a simulation timestamp.
Report PASS for tested criteria met, FAIL for a demonstrated breach, and REVIEW_REQUIRED
for missing evidence. Separate observations, inferences and remaining risks.
Cite the build, inputs and reproduction command. Preserve originals and use a fresh
directory for each run. Keep credentials and personal data out of reports.

## Local check
Use Python 3 to run [scripts/check.py](scripts/check.py) from this skill directory.
Run `python3 scripts/check.py taps.json` on aligned millisecond timestamps, e.g. `[{"input":0,"simulation":8,"visible":24}]`. Use null for a missed response. Supply one device and variant per file.
The helper reads local data only. Exit 0 means the calculation completed, 2 means
input or tooling was unavailable or invalid. Evaluate the result against the project criteria.
