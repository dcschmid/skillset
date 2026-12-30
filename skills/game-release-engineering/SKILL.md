---
name: game-release-engineering
description: >
  Checks game release candidates, bundles, launcher updates and rollback readiness. Use for Spielveröffentlichung, Release-Freigabe or game packaging.
---

# Game Release Engineering

## When to use
Review game release readiness for a packaged build, including upgrade, clean install and rollback evidence.

Do not use for publishing a website, general CI failures or upgrading libraries.

## Workflow
Load a profile only for an explicitly named project. Run project commands from its root.
[Riffcharged Racing / Riff Racers](profiles/riff-racers.md), [thunderwake](profiles/thunderwake.md)
Use the project’s runtime, input model and test harness. In Rust, inspect Cargo.toml, Cargo.lock and the actual crates before choosing engine APIs.

1. Identify immutable candidate ID, source revision, target, channel, toolchain and required gates. Compare with the last shipped build. Keep local QA, staging, signing and public distribution distinct. Never publish or change live channels without explicit authorization.
2. Build in a clean staging directory using the project process. Record artifact hashes, package contents, permissions, licenses and signing status. Verify the extracted package outside the source tree on each required target.
3. Run fresh install, upgrade from supported prior versions, interruption and retry, offline launch and rollback on disposable copies. Verify save migration, launcher compatibility and recovery after partial downloads. Do not downgrade real user data.
4. Tie every result to candidate, platform, artifact and evidence. Rebuilds invalidate affected gates. Report failures, unknowns, rollback owner and exact stop conditions. Never certify a release from archive integrity alone.

## Evidence and verdict
When required candidate-specific evidence is absent, report exactly `REVIEW_REQUIRED — RELEASE_EVIDENCE_MISSING` followed by the missing check. Include both codes even in short answers.
Report PASS for tested criteria met, FAIL for a demonstrated breach, and REVIEW_REQUIRED
for missing evidence. Separate observations, inferences and remaining risks.
Cite the build, inputs and reproduction command. Preserve originals and use a fresh
directory for each run. Keep credentials and personal data out of reports.

## Local check
Use Python 3 to run [scripts/check.py](scripts/check.py) from this skill directory.
Run `python3 scripts/check.py input.json`. Use `{"build":"b1","required":{"linux":["launch"]},"results":[{"build":"b1","target":"linux","gate":"launch","status":"PASS","evidence":"launch.log"}]}`. Evidence paths are relative to the JSON folder. Use PASS, FAIL or UNTESTED. Review log contents and artifact identity manually.
The helper reads local data only. Exit 0 means the calculation completed, 2 means
input or tooling was unavailable or invalid. Evaluate the result against the project criteria.
