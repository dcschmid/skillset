# Quality gates, scoring and the design lock

## Contents
- Gate overview
- Gate checklists G1–G9
- Scoring rubrics and scoring rules
- Review packet (what to show at each gate)
- Design lock procedure
- Regression handling

## Gate overview

A gate ends with a review packet and a stop for the reviewer's decision (APPROVED / CHANGES / REJECTED), logged in
section 8 of `DRIVER_BRIEF.md`. Work after a gate starts only from what the gate approved.

| Gate | After step | Approves | Hard requirement |
|---|---|---|---|
| G1 Design lock | 2 | the brief: identity lock, vehicle lock, distinctness | every row filled from the sheet |
| G2 Forma vehicle | 6 | Forma vehicle source + export | visual ≥ 90 (or documented Forma limit, see below), strict clean |
| G3 Forma character | 6 | Forma character source + export | visual ≥ 90 or documented limit, strict clean |
| G4 Blender masters | 8 | refined character + vehicle in the master | visual ≥ 90 each, technical inspection clean |
| G5 Rigs and face | 10 | rigs, weights, face controls, correctives, expression sheet | rig checklist PASS, design signature unchanged |
| G6 Seated pose | 11 | seated pose in the approved vehicle | no penetration, IK 0, review renders |
| G7 Driving clips | 12 | 13 driving clips (+ vehicle clips) | per-clip numbers, clearance, animation ≥ 90 |
| G8 Personality clips | 13 | 12 personality clips, podium | per-clip numbers, personality adaptation, ≥ 90 |
| G9 Delivery | 14–16 | exports, previews, docs, final folder | export checklist PASS, compare IDENTICAL, `check_driver_dir.py` PASS |

Combine gates only when the reviewer asks (e.g. G2 + G3).

## Gate checklists G1–G9

**G1 Design lock**
- [ ] Every view on the sheet listed; contradictions and reconstructed views named
- [ ] Character and vehicle lock tables filled with sheet facts (no "like Mika")
- [ ] Palette as hex per material role
- [ ] Distinctness table against every existing driver; reviewer asked if anything reads as a recolour / re-hair
- [ ] Budgets recorded

**G2 / G3 Forma**
- [ ] Every part strict-clean (`forma eval --strict --scene`)
- [ ] Previews from `forma_previews.py` next to the sheet crops (contact sheet), looked at
- [ ] Score per rubric with evidence; ≥ 90, or the gap is attributed to a Forma limit (organic face planes, joints,
      soft hair) with the Blender fix planned for step 8; that is a pass only if the reviewer accepts it
- [ ] Approved Forma export copied to `source/forma/forma_export/`, SHA-256 recorded

**G4 Blender masters**
- [ ] Inspection table (defects fixed, intentional findings kept and named)
- [ ] Colour converted sRGB → linear, emission set, Standard view transform
- [ ] Ortho front / side / back (+ top for the vehicle) and 3/4 renders vs the sheet; face close-up; ≥ 90 each
- [ ] Steering ±20° collision-free; cockpit room for the seated driver
- [ ] Design signature recorded as the approved baseline (`design_signature.py`)

**G5 Rigs and face**
- [ ] Rig checklist of rigging-and-face.md PASS (both rigs)
- [ ] Expression sheet vs the sheet's expression row; every control moves only its region
- [ ] Corrective measurements before / after
- [ ] `compare_signatures.py G4_baseline NOW`: meshes' rest geometry, UVs and materials unchanged (new rig data is
      ADDED, never CHANGED on approved items)

**G6 Seated pose**
- [ ] Inside test against every vehicle part at centre / full left / full right steer
- [ ] Hand grip fit numbers; seat contact; room behind the back
- [ ] Seated renders (front 3/4, side, cockpit top, grip close-up) vs the sheet's seated image

**G7 / G8 Clips**
- [ ] All clip names of the group present with the standard playback and contracts
- [ ] Personality table (brief section 6) filled before authoring; each clip shows it
- [ ] Per-clip numbers of animation.md measured on every clip
- [ ] Contact sheets of every clip (front3q, side, face) looked at; videos rendered for the reviewer
- [ ] Existing approved actions hashed before / after: 0 changed
- [ ] Animation quality ≥ 90 per group

**G9 Delivery**
- [ ] Export validation checklist (export-validation.md) PASS
- [ ] Final previews: hero, character turnaround, vehicle turnaround, expression sheet, driving and personality showcase
- [ ] Documentation: README, CHARACTER_PRODUCTION, animation inventory, technical report, stage / gate reports
- [ ] Final design signature vs the last approved master: IDENTICAL (texture path changes are notes only)
- [ ] `check_driver_dir.py drivers/NN-slug --blender blender` PASS, then work area removed

## Scoring rubrics and scoring rules

Visual reference accuracy (character / vehicle, out of 100):

| Character | Pts | Vehicle | Pts |
|---|---:|---|---:|
| Individual identity and face (eyes, brows, nose, mouth, jaw, expression) | 35 | Silhouette and proportions | 35 |
| Body proportions and silhouette (all views) | 25 | Match across blueprint views | 25 |
| Hair, clothing, accessories | 20 | Distinctive parts and details (shell, wheels, rims, engine, exhaust, decals) | 25 |
| Materials and colours vs sheet palette | 10 | Materials, colours, low-poly style | 15 |
| Low-poly art direction (flat facets, readable at game size) | 10 | | |

Animation quality (per group, out of 100): readability at game distance 25; personality and identity 25; contacts
and physical plausibility (numbers above) 20; timing, overlap and secondary motion 15; transitions and loops 15.

Rules:
- Score only what a rendered image or a measured number shows. Cite the image (path) or the number for every
  deduction and every point above 80 % of a row. Without the comparison image the result is `VISUAL_REVIEW_REQUIRED`,
  not a number.
- Scores are estimates with a stated margin (±2–3). A result within the margin of 90 is reported as "at the edge, not
  a safe pass"; the reviewer decides.
- The self-score never replaces the reviewer. Tell the reviewer what is still off, even if the score passes.
- A technical PASS (validator, signatures) says nothing about the look; a good look says nothing about technical
  readiness. Report both, separately. Never claim readiness while any validation FAILs.

## Review packet (what to show at each gate)

1. Contact sheet: reference crop first, then the same views of the current render.
2. Score table with evidence and the three largest remaining deviations.
3. Validator / signature output lines (`VERDICT …`).
4. What changed since the last gate, and what was deliberately not changed.
5. Open decisions for the reviewer.

## Design lock procedure

Approved = recorded in the approval log. From then on:

- **Freeze:** record SHA-256 of every approved file (Forma sources and exports, master, GLBs) and a design signature
  of the master. Store them in `documentation/validation_data/`.
- **Start of every task:** check *every* approved asset in the starting file against its baseline. Do not check
  only the asset you are about to work on. The pilot lost its approved kart because the working file contained an
  unapproved v2 kart next to the wanted driver.
- **During work:** never replace an approved mesh with a proxy, decimation or rebuild; never remove details; never
  change materials to make rigging or animation easier. Fit rigs, poses and clips to the approved asset.
- **End of every task:** re-run the signature comparison (`compare_signatures.py BASELINE NOW --allow-new`): approved
  items IDENTICAL, new work only ADDED. For exports: `compare_glb.py`. Re-render the turnarounds and look at them.
- **Intentional change of an approved item:** only on the reviewer's request; log it, re-baseline, keep the old
  version recoverable (archive collection or file copy in the work area until approval).

## Regression handling

1. Stop the current step. Write down what differs (signature / compare output, renders).
2. Restore by copy from the last approved file (append / copy the objects, rigs, materials, actions), not by
   rebuilding.
3. Re-attach constraints that point at the restored objects; solve inverse matrices again.
4. Prove the restore: geometry deviation 0 mm, topology / materials / UVs identical, renders from ≥ 5 views with a
   mean pixel difference ≈ 0, GLB compare IDENTICAL.
5. Refit the dependent work (seated pose, clearance) to the restored asset.
6. Document cause, fix and proof in the stage report before continuing.
