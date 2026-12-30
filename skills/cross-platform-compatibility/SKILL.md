---
name: cross-platform-compatibility
description: >
  Checks OS portability, filenames, platform assumptions and runtime coverage. Use for Plattformkompatibilität, Windows-Pfade or Linux and Windows differences.
---

# Cross Platform Compatibility

## When to use
Audit OS portability for case collisions, Windows filenames and native launch coverage.

Do not use for release coordination alone, browser layout or package upgrades.

## Workflow
Load a profile only for an explicitly named project. Run project commands from its root.
[Riffcharged Racing / Riff Racers](profiles/riff-racers.md), [thunderwake](profiles/thunderwake.md)

1. Derive supported OS, architecture, filesystem, graphics and input combinations from project policy. Separate compile, package, native launch and functional coverage for each. Record the exact build and environment.
2. Audit path resolution independent of working directory. Check relative asset case, Unicode normalization, reserved names, permissions, executable bits, line endings and quoting. Test spaces, non-ASCII home directories and read-only installs using disposable fixtures.
3. Exercise native libraries, display backends, controllers, audio fallback, suspend and resume where supported. Verify user data survives restart and stays separate from bundled resources. Compare equivalent actions and file contents on each target.
4. Reproduce failures on the affected target. Prefer a small platform adapter and shared tests. Keep emulator, cross-build and native evidence explicitly distinct. Preserve UNTESTED rows for absent hardware.

## Evidence and verdict
When the requested native runtime was never tested, report exactly `REVIEW_REQUIRED — NATIVE_RUN_MISSING` followed by the missing check. Include both codes even in short answers.
Report PASS for tested criteria met, FAIL for a demonstrated breach, and REVIEW_REQUIRED
for missing evidence. Separate observations, inferences and remaining risks.
Cite the build, inputs and reproduction command. Preserve originals and use a fresh
directory for each run. Keep credentials and personal data out of reports.

## Local check
Use Python 3 to run [scripts/check.py](scripts/check.py) from this skill directory.
Run `python3 scripts/check.py input.json`. Use `["assets/Kart.png","assets/kart.png"]` with forward-slash relative paths. The helper flags potential Unicode, case and Windows naming conflicts. Confirm findings on the actual filesystem.
The helper reads local data only. Exit 0 means the calculation completed, 2 means
input or tooling was unavailable or invalid. Evaluate the result against the project criteria.
