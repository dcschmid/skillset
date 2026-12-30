---
name: architecture-review
description: >
  Reviews module boundaries, dependency cycles and architectural tradeoffs. Use for Architekturreview, Modulgrenzen, Abhängigkeitszyklen or architecture decisions.
---

# Architecture Review

## When to use
Review module boundaries and dependency cycles before splitting the persistence layer.

Do not use for line-by-line patch review, formatting or package version updates.

## Workflow
Load a profile only for an explicitly named project. Run project commands from its root.
[brimframe](profiles/brimframe.md), [thunderwake](profiles/thunderwake.md)

1. Anchor the review to a concrete change scenario and current quality goals. Map entry points, responsibilities, ownership of mutable state, persistence and public contracts. Cite source locations and runtime evidence.
2. Trace one write and one failure path across boundaries. Draw caller-to-provider edges. Distinguish runtime, build, type-only and test edges. Compare with the intended dependency direction. Inspect cycles for initialization hazards and shared invariants.
3. Compare keeping the design with the smallest feasible alternative using the same criteria. Include compatibility, migration cost, failure isolation and team ownership. Avoid extracting services on a diagram alone.
4. Rank findings by observed impact and confidence. Propose a reversible boundary change with contract tests, a rollback point and an explicit decision record. Keep a review read-only unless implementation was requested.

## Evidence and verdict
When runtime dependency evidence is missing, report exactly `REVIEW_REQUIRED — RUNTIME_EDGES_UNKNOWN` followed by the missing check. Include both codes even in short answers.
Report PASS for tested criteria met, FAIL for a demonstrated breach, and REVIEW_REQUIRED
for missing evidence. Separate observations, inferences and remaining risks.
Cite the build, inputs and reproduction command. Preserve originals and use a fresh
directory for each run. Keep credentials and personal data out of reports.

## Local check
Use Python 3 to run [scripts/check.py](scripts/check.py) from this skill directory.
Run `python3 scripts/check.py input.json`. Use `{"imports":{"ui":["core"],"core":[]},"forbidden":[["core","ui"]]}` per edge class. Include leaf nodes. The helper lists cycles and direct forbidden edges in the supplied graph. Inspect transitive coupling separately.
The helper reads local data only. Exit 0 means the calculation completed, 2 means
input or tooling was unavailable or invalid. Evaluate the result against the project criteria.
