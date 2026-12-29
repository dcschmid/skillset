# Quality gates, scoring and the design lock

## Contents
- Gate overview (V2.0) and mapping from V1
- Gate checklists
- Scoring rubrics and scoring rules
- Review packet (what to show at each gate)
- Design lock procedure
- Regression handling

## Gate overview (V2.0) and mapping from V1

A gate ends with a review packet and a stop for the reviewer's decision (APPROVED / CHANGES / REJECTED), logged in
section 8 of `DRIVER_BRIEF.md`. Work after a gate starts only from what the gate approved.

| Gate | After step | Approves | Hard requirement |
|---|---|---|---|
| G1 Design lock | 2 | the brief: analysis, identity lock, vehicle lock, distinctness, component plan | every row filled from the sheet |
| D Vehicle | 4 | vehicle geometry: silhouette, proportions, wheels, cockpit, distinctive parts | vehicle rows ≥ 90 % of their points, critical rows ≥ 80 % |
| A Base silhouette | 5 | head-to-body ratio, body proportions, anatomy, front and side silhouettes | rows A ≥ 90 %, critical rows ≥ 80 % |
| B Head and identity | 6 | face structure, eyes, nose, mouth, jaw, cheeks, hair, headwear, signature accessories | rows B ≥ 90 %, facial identity ≥ 80 % |
| C Clothing and final character geometry | 7 | clothing, hands, footwear, accessories, materials, shape language | rows C ≥ 90 % |
| E Final visual approval | 8 | complete character and vehicle in the master, technical inspection, performance numbers | character ≥ 90 and vehicle ≥ 90, each with no critical row below 80 %; inspection clean |
| G5 Rigs and face | 10 | rigs, weights, face controls, correctives, expression sheet | rig checklist PASS, design signature unchanged |
| G6 Seated pose | 11 | seated pose in the approved vehicle | no penetration, IK 0, review renders |
| G7 Driving clips | 12 | 13 driving clips (+ vehicle clips) | per-clip numbers, clearance, animation ≥ 90 |
| G8 Personality clips | 13 | 12 personality clips, podium | per-clip numbers, personality adaptation, ≥ 90 |
| G9 Delivery | 14–16 | exports, previews, docs, final folder | export checklist PASS, compare IDENTICAL, `check_driver_dir.py` PASS |

Order: G1 → D (any time after G1) and A → B → C → E. Combine gates only when the reviewer asks (e.g. A + B).

Mapping for drivers started under V1 (Mika, Daniel: delivered, their records keep the V1 names): V1 G2 Forma vehicle
→ part of Gate D; V1 G3 Forma character → Gates A–C; V1 G4 Blender masters → Gate E. A driver in production at a V1
gate continues at the matching V2 gate; write the mapping into its approval log once.

## Gate checklists

**G1 Design lock**
- [ ] Reference analysis (modeling-strategy.md): silhouette widths, head-to-body ratio, shoulder / waist / hip,
      limb proportions, facial landmarks, profiles, hair and accessory silhouettes, vehicle proportions; every view
      listed; contradictions and reconstructed views named with the interpretation chosen
- [ ] Character and vehicle lock tables filled with sheet facts (no "like Mika")
- [ ] Palette as hex per material role
- [ ] Distinctness table against every existing driver; reviewer asked if anything reads as a recolour / re-hair
- [ ] Component modelling plan (component → method → why → gate)
- [ ] Adaptive geometry budget applied: expected and measured counts recorded, no form simplified to meet a number

**D Vehicle**
- [ ] Sources strict-clean where Forma is used (`forma eval --strict --scene`); direct-mesh parts inspected
- [ ] Front / side / top / rear (+ hero, 3/4 rear) renders next to the blueprint crops, same scale; looked at
- [ ] Wheel sizes, positions, track and wheelbase measured against the blueprint
- [ ] Steering clearance at the brief's angle measured (gap per angle), cockpit opening and seat room
- [ ] Vehicle rows scored with evidence

**A Base silhouette**
- [ ] Head-to-body ratio, shoulder / waist / hip widths and limb lengths measured against the sheet
- [ ] `profile_cmp.py` front and side: worst rows listed; no unexplained delta above ~4 units on a 263-unit figure
- [ ] Natural stylized anatomy: tapers, joints that flow, no cylinder limbs or box torso (close-ups looked at)
- [ ] Front, side and back renders next to the sheet at matched scale

**B Head and identity**
- [ ] Face front, 3/4 and side renders next to the sheet's face close-ups, neutral light, same camera as last round
- [ ] Landmarks measured on the gridded head crop: eye line and spacing, brow line, nose tip (front + side), mouth,
      chin, ears, hairline
- [ ] Eye shape, brows, mouth and expression read as this character (not generic, not another driver)
- [ ] Hair and headwear silhouettes in all views; signature accessories present

**C Clothing and final character geometry**
- [ ] Clothing follows the body; folds only where the sheet draws them; layers and openings as on the sheet
- [ ] Hands (fingers readable, backs of the hands facing as on the sheet) and footwear (toe, heel, shaft, sole)
      close-ups next to the sheet
- [ ] Accessories placed as on the sheet (front, side, back)
- [ ] Material count and palette against the brief; flat facets, no blanket bevel or subdivision

**E Final visual approval (replaces V1 G4)**
- [ ] Inspection table (defects fixed, intentional findings kept and named): zero-area, non-manifold, inverted
- [ ] Colour converted sRGB → linear, emission set, Standard view transform
- [ ] Ortho or long-lens front / side / back (+ top for the vehicle) and 3/4 renders vs the sheet; face, headwear,
      hands and footwear close-ups; character ≥ 90 and vehicle ≥ 90, each with its critical rows ≥ 80 %
- [ ] Steering clearance collision-free at the brief's angle; cockpit room for the seated driver
- [ ] Performance numbers measured: triangles, vertices, materials, mesh objects, (later) bones and skins, export
      sizes; draw-call consequence stated
- [ ] Design signature recorded as the approved baseline (`design_signature.py`)

**G5 Rigs and face**
- [ ] Rig checklist of rigging-and-face.md PASS (both rigs)
- [ ] Expression sheet vs the sheet's expression row; every control moves only its region
- [ ] Corrective measurements before / after
- [ ] `compare_signatures.py GateE_baseline NOW`: meshes' rest geometry, UVs and materials unchanged (new rig data is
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

Visual reference accuracy, character and vehicle scored separately (out of 100). Rows marked **critical** must reach
≥ 80 % of their points; otherwise the asset is not approvable and its total is reported as `min(total, 85)`, so
strong accessories or materials cannot compensate for a wrong face, anatomy or silhouette.

| Character | Pts | Gate | Vehicle | Pts | Gate |
|---|---:|---|---|---:|---|
| Individual facial identity (eyes, brows, nose, mouth, jaw, cheeks, expression) **critical** | 25 | B | Silhouette and proportions (all blueprint views) **critical** | 25 | D |
| Anatomical proportions (head-to-body, shoulders, waist, hips, limbs, joints) **critical** | 15 | A | Individual vehicle identity (reads as this driver's vehicle) **critical** | 15 | D |
| Silhouette (front, side, back, 3/4) **critical** | 15 | A | Bodywork (shell, nose, pods, fenders, rear) | 15 | D |
| Hair and headwear | 10 | B | Wheels and mechanical components (tyres, rims, engine, exhaust) | 15 | D |
| Clothing and accessories | 10 | C | Cockpit (opening, seat, steering wheel, driver room) | 10 | D |
| Hands and footwear | 10 | C | Match across blueprint views | 10 | D |
| Authentic low-poly art direction (deliberate facets, no mannequin, no bevel or subdivision blanket) | 10 | C | Materials, colours, low-poly art direction | 10 | D |
| Materials and colours vs sheet palette | 5 | C | | | |

Animation quality (per group, out of 100): readability at game distance 25; personality and identity 25; contacts
and physical plausibility (numbers above) 20; timing, overlap and secondary motion 15; transitions and loops 15.

Rules:
- Scores are structured estimates, not objective measurements. Score only what a rendered image or a measured number
  shows. Cite the image (path) or the number for every
  deduction and every point above 80 % of a row. Without the comparison image the result is `VISUAL_REVIEW_REQUIRED`,
  not a number.
- Scores are estimates with a stated margin (±2–3). A result within the margin of 90 is reported as "at the edge, not
  a safe pass"; the reviewer decides.
- The self-score never replaces the reviewer. Tell the reviewer what is still off, even if the score passes.
- Score geometry from renders under the same neutral light and camera as the previous round. A light, shading or
  camera change is reported as presentation and never raises a geometry row.
- Two consecutive rounds without meaningful improvement on a row: stop and follow the recovery protocol of
  modeling-strategy.md before scoring again; the reviewer repeating a complaint counts as no improvement.
- A technical PASS (validator, signatures) says nothing about the look; a good look says nothing about technical
  readiness. Report both, separately. Never claim readiness while any validation FAILs.

## Review packet (what to show at each gate)

1. Contact sheet: reference crop first, then the same views of the current render (front, side, rear, 3/4, plus
   the close-ups the gate names); before / after when something changed.
2. Score table with evidence and the three largest remaining deviations.
3. Validator / signature output lines (`VERDICT …`).
4. What changed since the last gate (geometry and presentation listed separately), and what was deliberately not
   changed; the method used per component.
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
