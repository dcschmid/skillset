---
name: visual-regression-qa
description: >
  Compares UI screenshots against approved baselines across responsive breakpoints. Use for visual regression, Screenshot-Vergleich, Layoutabweichungen or pixel diffs.
---

# Visual Regression Qa

## When to use
Run visual regression QA on responsive screenshots and isolate a shifted checkout button against the approved baseline.

Do not use for creating a design identity, art direction or accessibility conformance alone.

## Workflow
Load a profile only for an explicitly named project. Run project commands from its root.
[brimframe](profiles/brimframe.md), [Riffcharged Racing / Riff Racers](profiles/riff-racers.md)

1. Identify the approved baseline commit and page state. Match OS, fonts, browser version, viewport, DPR, locale, theme, zoom, scrollbar and test data. Follow the project browser matrix, otherwise use Firefox.
2. Freeze time and dynamic content with deterministic fixtures. Wait for content assertions, decoded images and document.fonts.ready. Stabilize animations without hiding final state. Capture twice to identify noise.
3. Check geometry before pixel comparison. Inspect changes at native size, narrow and wide views, long translations, focus and error states. Record the smallest affected region and the likely styling or content cause.
4. Use a tolerance only if justified by repeated captures. Document each mask and keep it outside critical UI. Check text clipping and hit areas even for small diffs. Never update approved snapshots merely to pass.

## Evidence and verdict
For the evidence gap below always report both codes, even in a short answer. Use
`REVIEW_REQUIRED — CAPTURE_MISMATCH` followed by the reason and the next check.

Use CAPTURE_MISMATCH for incomparable capture settings. Recapture before deciding whether a visual regression occurred.
Report PASS for tested criteria met, FAIL for a demonstrated breach, and REVIEW_REQUIRED
for missing evidence. Separate observations, inferences and remaining risks.
Cite the build, inputs and reproduction command. Preserve originals and use a fresh
directory for each run. Keep credentials and personal data out of reports.

## Local check
Use Python 3 to run [scripts/check.py](scripts/check.py) from this skill directory.
Run `python3 scripts/check.py approved.png candidate.png` with Pillow installed. Compare single-frame same-size PNGs pixel by pixel in decoded RGBA. The box uses exclusive right and bottom bounds. Inspect color profiles separately.
The helper reads local data only. Exit 0 means the calculation completed, 2 means
input or tooling was unavailable or invalid. Evaluate the result against the project criteria.
