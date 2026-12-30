---
name: game-ui-ux
description: >
  Reviews HUD readability, game menus and controller focus. Use for HUD-Lesbarkeit, Controller-Navigation, Spielmenüs or gamepad focus traps.
---

# Game UI/UX

## When to use
Audit gamepad focus traps in the pause menu and HUD readability during combat.

Do not use for website navigation, device drivers or analog steering curves.

## Workflow
Load a profile only for an explicitly named project. Run project commands from its root.
[Riffcharged Racing / Riff Racers](profiles/riff-racers.md), [thunderwake](profiles/thunderwake.md)
Use the project’s runtime, input model and test harness. In Rust, inspect Cargo.toml, Cargo.lock and the actual crates before choosing engine APIs.

1. List menu, gameplay, pause, failure and reconnect states. Identify critical signals, expected first focus, confirm, back and input ownership per player. Separate menu navigation from gameplay input.
2. Map focus neighbors for each visible focusable control. Preserve intentionally focusable explanations for locked actions and verify that confirm dispatches no command. Check reachability, loops, modal containment, cancel and restoration on return. Remove hidden targets from the active graph. Test device switching while a dialog is open.
3. Capture the HUD over bright, dark and busy scenes at supported aspect ratios, safe areas, UI scales and viewing distances. Test long translations, redundant cues for color and reduced motion. Keep targets and warnings visible without obscuring play.
4. Replay keyboard and physical controller sequences, held repeats, hotplug and simultaneous input. Check input does not leak through pause or activate twice. Record screenshots and action-to-focus traces separately.

## Evidence and verdict
When gamepad focus was never exercised, report exactly `REVIEW_REQUIRED — FOCUS_UNVERIFIED` followed by the missing check. Include both codes even in short answers.
Report PASS for tested criteria met, FAIL for a demonstrated breach, and REVIEW_REQUIRED
for missing evidence. Separate observations, inferences and remaining risks.
Cite the build, inputs and reproduction command. Preserve originals and use a fresh
directory for each run. Keep credentials and personal data out of reports.

## Local check
Use Python 3 to run [scripts/check.py](scripts/check.py) from this skill directory.
Run `python3 scripts/check.py input.json`. Use `{"entry":"play","controls":{"play":{"down":"back"},"back":{"up":"play"}}}` per active screen. List visible focusable controls. Optional arrays locked and activated identify focusable locked items and observed command dispatches. Return reachability uses modeled directional edges. Test cancel and restoration separately.
The helper reads local data only. Exit 0 means the calculation completed, 2 means
input or tooling was unavailable or invalid. Evaluate the result against the project criteria.
