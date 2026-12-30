---
name: art-direction-consistency
description: >
  Audits art direction across game assets and worlds against approved reference art. Use for Stilbruch, Bildsprache, Stiltreue and cross-asset consistency.
---

# Art Direction Consistency

## When to use
Audit art direction consistency across game characters and props against approved concept art at gameplay scale.

Do not use for pixel-exact web UI comparisons, asset generation or technical export validation.

## Workflow
Load a profile only for an explicitly named project. Run project commands from its root.
[Riffcharged Racing / Riff Racers](profiles/riff-racers.md), [thunderwake](profiles/thunderwake.md)
Use the project’s runtime, input model and test harness. In Rust, inspect Cargo.toml, Cargo.lock and the actual crates before choosing engine APIs.

1. Identify approved references, exceptions and intended variants. Preserve the originals. Label inferred views as reconstructions. Record subject, projection, pose, scale, lighting, exposure and display transform.
2. Build a comparison sheet with matched viewpoints and in-game sizes. Check silhouettes and negative space first, then proportions, value grouping, palette, materials, texture frequency and detail hierarchy.
3. Separate subject differences from lighting, camera and compression. Compare several members of each asset family. Cite a concrete region in each image per finding. Preserve distinctive features and permitted simplifications.
4. Prioritize readability at play distance. Suggest the smallest correction and a recapture plan. Keep intentional variants intact. Obtain visual confirmation before accepting an exception.

## Evidence and verdict
For the evidence gap below always report both codes, even in a short answer. Use
`REVIEW_REQUIRED — VISUAL_REVIEW_REQUIRED` followed by the reason and the next check.

Emit VISUAL_REVIEW_REQUIRED without a visual comparison. Never assign a numeric style score from metadata or palette statistics.
Report PASS for tested criteria met, FAIL for a demonstrated breach, and REVIEW_REQUIRED
for missing evidence. Separate observations, inferences and remaining risks.
Cite the build, inputs and reproduction command. Preserve originals and use a fresh
directory for each run. Keep credentials and personal data out of reports.

## Local check
Use Python 3 to run [scripts/check.py](scripts/check.py) from this skill directory.
Run `python3 scripts/check.py reference.png candidate.png` with Pillow installed. It summarizes alpha-weighted RGB channel means and visible bounds per PNG. Backgrounds and lighting affect these values. Inspect both images directly.
The helper reads local data only. Exit 0 means the calculation completed, 2 means
input or tooling was unavailable or invalid. Evaluate the result against the project criteria.
