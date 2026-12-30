---
name: systematic-debugging
description: >
  Diagnoses reproducible or intermittent bugs, isolates root causes and verifies fixes. Use for Fehlersuche, Ursachenanalyse or a regression that needs a minimal reproducer.
---

# Systematic Debugging

## When to use
Isolate the root cause of intermittent duplicate saves with a minimal reproducer and a controlled regression test.

Do not use for CI queue administration, generic reviews or adding tests without a reported fault.

## Workflow
Load a profile only for an explicitly named project. Run project commands from its root.
[brimframe](profiles/brimframe.md), [thunderwake](profiles/thunderwake.md)

1. Capture expected and observed behavior, last known good build, environment, seed and smallest failing input. Reproduce in a disposable copy. For flakes record attempts and failures per condition.
2. Trace the first divergent value across boundaries. Rank hypotheses and name a prediction that would disprove each. Change one variable per trial. Keep the same input and a passing control.
3. For a regression, narrow the commit range in an isolated worktree. Skip unbuildable revisions. Keep the user's checkout untouched. Never treat a flaky single run as a reliable bisect oracle.
4. When a fix is in scope, add a failing regression test first. Apply the smallest causal fix and rerun the same case and neighboring controls. Compare failure counts at equal exposure.

## Evidence and verdict
For the evidence gap below always report both codes, even in a short answer. Use
`REVIEW_REQUIRED — CAUSE_UNCONFIRMED` followed by the reason and the next check.

Label a symptom that vanished after multiple simultaneous changes CAUSE_UNCONFIRMED. Require a discriminating experiment before attributing cause.
Report PASS for tested criteria met, FAIL for a demonstrated breach, and REVIEW_REQUIRED
for missing evidence. Separate observations, inferences and remaining risks.
Cite the build, inputs and reproduction command. Preserve originals and use a fresh
directory for each run. Keep credentials and personal data out of reports.

## Local check
Use Python 3 to run [scripts/check.py](scripts/check.py) from this skill directory.
Run `python3 scripts/check.py runs.json` with a list of paired trial objects, e.g. `[{"case":"save","before":"fail","after":"pass"}]`. Use unique case IDs including seed and repetition. Outcomes are pass or fail.
The helper reads local data only. Exit 0 means the calculation completed, 2 means
input or tooling was unavailable or invalid. Evaluate the result against the project criteria.
