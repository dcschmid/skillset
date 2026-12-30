---
name: game-design-balancing
description: >
  Evaluates game balance, difficulty curves, progression and reward economies. Use for Balancing, Schwierigkeitskurve, Belohnungen or dominant strategies.
---

# Game Design Balancing

## When to use
Balance the game reward economy and progression curve for novice and expert cohorts, including failed attempts.

Do not use for controller feel, frame pacing or fixing a broken game state.

## Workflow
Load a profile only for an explicitly named project. Run project commands from its root.
[Riffcharged Racing / Riff Racers](profiles/riff-racers.md), [thunderwake](profiles/thunderwake.md)
Use the project’s runtime, input model and test harness. In Rust, inspect Cargo.toml, Cargo.lock and the actual crates before choosing engine APIs.

1. Specify the player decision, intended tradeoff and target range. Derive a baseline from real configuration. Choose relevant measures such as attempts per puzzle, survival time, resource costs or unlock prerequisites.
2. Segment novice and expert trials, optimal and ordinary routes and relevant maps. Compare equal time windows and seeds. Include failed attempts, exploit loops, dead ends and low-resource recovery.
3. Compare success and failure distributions per cohort. For encounters check time to react, damage and recovery. For economies compute net gain per minute and time to unlock. Validate units. For variable costs simulate actual spending order and carryover. Flag dominated choices only across comparable outcomes and risks.
4. Vary one lever, check sensitivity around the target and replay edge cases. Keep an explicit rollback and separate predicted effects from observed player outcomes.

## Evidence and verdict
For the evidence gap below always report both codes, even in a short answer. Use
`REVIEW_REQUIRED — NO_FINITE_UNLOCK` followed by the reason and the next check.

For a positive remaining cost and nonpositive constant net income, mark NO_FINITE_UNLOCK. With incomplete economy data defer release approval.
Report PASS for tested criteria met, FAIL for a demonstrated breach, and REVIEW_REQUIRED
for missing evidence. Separate observations, inferences and remaining risks.
Cite the build, inputs and reproduction command. Preserve originals and use a fresh
directory for each run. Keep credentials and personal data out of reports.

## Local check
Use Python 3 to run [scripts/check.py](scripts/check.py) from this skill directory.
For combat, puzzles or survival run `python3 scripts/check.py encounters.json` with
`{"mode":"encounter","runs":[{"won":true,"seconds":40},{"won":false,"seconds":16}]}`.
Compare win rates and median durations for wins and losses separately. Missing groups return null.
Keep difficulty, player experience and scenario consistent within a cohort.

Run `python3 scripts/check.py economy.json` with `{"remaining":20,"runs":[{"earned":6,"spent":1,"seconds":60,"won":true}]}`. Use integer currency units and one cohort. Projection assumes repeating the observed average, with no caps or other costs.
The helper reads local data only. Exit 0 means the calculation completed, 2 means
input or tooling was unavailable or invalid. Evaluate the result against the project criteria.
