---
name: forma-character-production
description: >
  Produces a complete, individual low-poly game driver and their vehicle from an approved master reference sheet:
  reference analysis, adaptive modelling (Forma for vehicles and technical parts, direct Blender mesh modelling for
  faces, anatomy, hair, clothing and footwear, hybrids allowed), component gates, character and vehicle rigs, face
  controls, correctives, seated pose, the 25 standard driving and personality animations, validated GLB exports and a
  clean self-contained driver folder. Use when asked to build, continue, correct, validate or clean up a racing
  driver or kart (Riff Racers drivers/NN-name folders), to start the next driver from a name, genre, biography and
  reference sheet, or to check a driver against the design lock, animation standard or export rules. Not for single
  props, environments or generic Blender modelling (lowpoly-reference-to-blender), texture or shader audits
  (game-asset-pipeline-shaders) or Defold integration (defold-development).
---

# Forma character production (workflow V2.0)

Builds one driver + vehicle pair per run, from five inputs to a validated, self-contained folder. V1 was the method of
the approved Mika Blaze pilot (`drivers/01-mika-blaze/`): Forma first, Blender refinement after. V2.0 (2026-12-05)
keeps everything after the visual approval unchanged and makes modelling **adaptive**: the method is chosen per
component (Forma, direct mesh modelling in Blender, or both), because Tex Rivers showed that repeated refinement,
bevelling and subdivision of primitive-based geometry does not reach the sheet (`references/modeling-strategy.md`).
Mika is the **quality benchmark, not a template**: every driver gets their own face, body, hair, clothing, palette,
personality and vehicle from their own sheet.

## When to use / Do not use

Use for: a new driver from a reference sheet; any step of an ongoing driver production (analysis, modelling,
corrective passes, rigging, face, seated pose, clips, export, cleanup); checking a driver folder, export or master
against the standard. Do not use for: props, tracks and environments; generic Blender modelling outside a driver
production; engine integration. Use the neighbouring skills for those and for deep glTF / texture audits.

## Inputs

| Input | Example | Required |
|---|---|---|
| Driver ID | `02` | yes |
| Driver name | `Nova Pulse` | yes |
| Music genre | `Synthwave` | yes |
| Personality and biography | text or file | yes |
| Approved master reference sheet | image file | yes, the only visual source of truth |
| Vehicle name | `kart` | default `kart` |
| Project | Riff Racers | load `profiles/riff-racers.md` (art direction, adaptive geometry budget, benchmark, conventions) |

Missing input → ask; never invent a design or a personality.

## Environment

Probe first, record versions in the stage report: `forma --version` (0.4.2), `blender --version` (5.3.0, bundled
Python 3.13; system Python has no `bpy`), `python3 -c "import numpy, PIL"`, `ffmpeg -version` (previews only).
Blender runs live through the Blender MCP add-on (look-adjust-look modelling, steps 3–8) or as
`blender -b file.blend --python script.py -- args` (repeatable builds, steps 9–16). If MCP is not connected, direct
modelling runs as background bmesh builder scripts (Tex did this). **Never more than 3 EEVEE renders in parallel**
(6 hung the NVIDIA driver). Scripts marked "Blender" below run inside Blender; the others on system Python.

## Workflow

Each step ends with evidence; a gate ends with a review packet and a stop for the reviewer
(`references/quality-gates.md`). Gates A–E replace V1's G2–G4; G1 and G5–G9 are unchanged.

0. **Scaffold.** `python3 scripts/new_driver.py --root PROJECT --id NN --name … --genre … --reference SHEET
   --personality-file BIO` → `drivers/NN-slug/`, `documentation/DRIVER_BRIEF.md`, `work/NN-slug/`. Refuses existing IDs.
1. **Analyse the sheet before any geometry** (`references/modeling-strategy.md`): silhouette widths per height,
   head-to-body ratio, shoulder / waist / hip widths, limb proportions, facial landmarks on a gridded head crop, side
   profile, hair and accessory silhouettes, clothing construction, vehicle proportions, palette; contradictions
   between views and the interpretation chosen → brief section 2.
2. **Design lock and component plan.** Character and vehicle lock tables, palette, distinctness table against every
   existing driver, and the component modelling plan (component → method → why → gate; brief sections 3–5). **G1.**
3. **Set up the build.** Forma sources for Forma components (`references/forma-modeling.md`), the Blender master,
   builder scripts for direct-mesh components (`references/direct-mesh-modeling.md`, `scripts/mesh_lib.py`) and one
   rebuild script that runs import, builders and inspection in order (`references/blender-refinement.md`).
4. **Vehicle** to the blueprint: silhouette, proportions, wheels, cockpit, distinctive parts; steering clearance and
   cockpit room planned. **Gate D** (may run before or in parallel with steps 5–7).
5. **Character base silhouette:** head-to-body ratio, natural stylized anatomy, shoulders, waist, hips, limbs, front
   and side silhouettes. No details yet. **Gate A.**
6. **Head and individual identity:** facial structure, eyes, brows, nose, mouth, jaw, cheeks, ears, hair, headwear and
   character-specific accessories, front / 3/4 / side. Never continue with a generic face. **Gate B.**
7. **Clothing and final character geometry:** clothing that follows the body, hands, footwear, accessories,
   materials, organic low-poly shape language. **Gate C.**
8. **Technical finish and final visual approval:** inspection, sRGB → linear colours, studio, emission, vehicle
   pivots, ±20° steering clearance (or the brief's value), cockpit room, performance numbers, design signature.
   **Gate E**: character and vehicle each ≥ 90; nothing is rigged before this approval.
9. **Rigs.** Character and vehicle rigs with the compatible bone names, weights, IK/FK (`references/rigging-and-face.md`).
10. **Face controls and correctives.** Face controls, sequential expressions, `corr_*` keys; expression sheet. **G5.**
11. **Seated pose.** Fit `POSE_seated` to the approved vehicle by optimisation; driver ↔ vehicle coupling; fill the
    personality table (brief section 6). **G6.**
12. **Driving clips.** The 13 driving clips + vehicle clips (`references/animation.md`). **G7.**
13. **Personality clips.** The 12 personality clips + podium prop, adapted to this driver. **G8.**
14. **Export and validate.** `scripts/bake_export.py` (Blender) → `validate_glb.py`, `compare_glb.py`, reimport
    and reproducibility checks (`references/export-validation.md`).
15. **Clean up** the driver folder (`references/directory-standard.md`).
16. **Preserve** only final assets and required sources (Forma sources where Forma was used, the master, builder
    scripts); `scripts/check_driver_dir.py --stage final --blender blender` PASS; delete `work/NN-slug/`. **G9.**

Every modelling round in steps 4–8: change one named deviation → render at the sheet's angles → compare side by side
→ measure (`scripts/profile_cmp.py`) → write down the largest remaining deviations.

## Binding rules

- **The sheet decides.** Simplify a form for low-poly, never substitute or invent one. Reconstructed views are
  flagged in every report.
- **Method by component, not by habit.** Forma is a tool, not a mandatory geometry source. Never force a method
  because it worked for a previous driver; record the choice in the component plan.
- **Authentic low poly.** Deliberately placed vertices, natural stylized anatomy, intentional flat facets. No
  primitive mannequin, cylinder limbs, box torso or block hair; no excessive bevels, blanket subdivision, smoothing
  that hides wrong shapes, or polygon inflation (`references/modeling-strategy.md`).
- **Iteration limit.** Two consecutive rounds without meaningful improvement on a component → stop, find the cause,
  keep the best version, switch the method for that component. If the new method also fails to improve, stop and
  ask the reviewer. Never answer a shape or proportion problem with more bevels or subdivision.
- **Geometry vs presentation.** Judge geometry under constant neutral light with matched cameras; report light,
  shading or camera changes separately and never as a geometry improvement.
- **Individual identity.** Never recolour Mika or reuse her silhouette, face outlines, hair construction, palette,
  key poses or vehicle shell as a default. If the new driver reads as a variant of an existing one, stop and ask.
- **Quality bar.** Visual reference accuracy ≥ 90/100 for the character and for the vehicle, scored separately;
  critical rows (facial identity, anatomy, silhouette; vehicle silhouette and identity) cannot be compensated by
  accessories or materials. Animation quality ≥ 90 per clip group. Scores are structured estimates from rendered
  images and measured numbers that you looked at, with evidence per row and a stated margin. Without a comparison
  image: `VISUAL_REVIEW_REQUIRED`, no number. Code inspection and self-reports are not evidence.
- **Design lock.** After Gate E, never replace a model with a proxy, silently change geometry, remove details or
  change materials, and never let rigging, animation or export alter the approved look without a documented reason
  and the reviewer's approval. Fit rigs, poses and clips to the approved asset. Check *every* approved asset at the
  start and end of each task (`design_signature.py` + `compare_signatures.py`, `compare_glb.py`, turnaround
  renders). A regression stops the work: restore by copy, prove it, document it (`references/quality-gates.md`).
- **Animation standard.** The 25 names, playback modes, vehicle tracks and pose contracts in
  `assets/animation_standard.json` are fixed. The motion, timing, gestures and faces are this driver's own; copying
  another driver's key poses, even re-timed, does not count as adapted.
- **Adaptive geometry budget.** Triangle counts are measured and reported, not capped: use the geometry that identity,
  reference accuracy and clean deformation need, selectively and without inflation (`profiles/riff-racers.md`).
- **Performance by evidence.** Report measured triangles, vertices, materials, meshes, bones / skins, clip data and
  export sizes at Gate E and G9, with the draw-call consequence; optimise only with evidence and never at the cost of
  the approved look. Defold runtime behaviour stays UNVERIFIED until `scripts/defold_runtime_test.py` (or the game itself) ran it.
- **Honest readiness.** Never claim technical readiness while a validation FAILs. Report technical and visual results
  separately; anything not run (e.g. Defold runtime) is UNVERIFIED.
- **Files.** Temporary work in `work/NN-slug/`. Keep the best current version recoverable before every rebuild pass.
  Never delete or overwrite approved sources; scripts write new names (dated suffix on collision). Never modify
  another driver's folder.

## Result vocabulary

- Gate decision: `APPROVED`, `CHANGES`, `REJECTED` (reviewer only; logged in the brief).
- Checks: `PASS`, `WARN`, `FAIL`; validators end with `VERDICT PASS|FAIL`.
- Design lock: `IDENTICAL`, `ADDITIONS_ONLY` (new work, approved items untouched), `CHANGED` / `DIFFERENT` (regression).
- Forma rebuild: `SURFACE_IDENTICAL` / `DIFFERENT`.
- Technique status in the references: Proven (held through an approved gate), Used (in production, not yet
  approved), Failure, Proposed (untested).
- Not observable: `VISUAL_REVIEW_REQUIRED`, `UNVERIFIED`.

## Scripts

| Script | Runs in | Purpose |
|---|---|---|
| `scripts/new_driver.py` | Python | scaffold folder, brief, work area from the five inputs |
| `scripts/check_driver_dir.py` | Python (+ Blender) | directory standard, leftovers, master dependencies |
| `scripts/forma_previews.py` | Python + forma | front / side / back / 3/4 / top / close-up views of a Forma source |
| `scripts/forma_rebuild_check.py` | Python + forma | source still reproduces the approved Forma export (per-part surfaces) |
| `scripts/mesh_lib.py` | Blender (library) | direct mesh builders in sheet units: ring lattice, loft, shell, tube, hull, projected decals, retire, mesh report |
| `scripts/profile_cmp.py` | Python | silhouette width per height, reference vs render; a geometry measurement independent of light |
| `scripts/contact_sheet.py` | Python | labelled grid: reference vs render, clip frames |
| `scripts/design_signature.py` | Blender | hash meshes, UVs, shape keys, weights, materials, rigs, actions, textures |
| `scripts/compare_signatures.py` | Python | design-lock diff of two signatures |
| `scripts/render_clip_frames.py` | Blender | evenly spaced frames per clip and view for animation review |
| `scripts/bake_export.py` | Blender | bake all standard clips, export driver + vehicle GLB, strip gameplay channels |
| `scripts/glb_strip_channels.py` | Python | remove gameplay-owned channels from a GLB |
| `scripts/validate_glb.py` | Python | GLB pair vs animation standard and export rules |
| `scripts/compare_glb.py` | Python | export design lock: geometry, materials, rig, sampled clips vs approved GLB |
| `scripts/defold_runtime_test.py` | Python + Java (bob.jar) | Defold runtime test: build, engine start, every clip, morph targets, vehicle, screenshots |
| `scripts/gltf_eval.py` | library | GLB reader / animation evaluator used by the validators |

Every script prints usage with `--help` (Blender scripts: header comment) and is read-only except for its named output.

## References

- `references/modeling-strategy.md`: V2.0 reference analysis, component plan, method choice, art direction, comparison, iteration limits
- `references/direct-mesh-modeling.md`: organic components in Blender with `mesh_lib.py` (head lattice, face decals, beard, hat, hair, clothing, boots)
- `references/forma-modeling.md`: Forma construction (vehicle shell, wheels, engine, technical parts), Forma character techniques and limits
- `references/blender-refinement.md`: import, rebuild script, inspection, colour, face polish, topology prep, vehicle pivots and clearance
- `references/rigging-and-face.md`: bone names, weights, IK, grip, face controls, correctives, secondary motion, seated pose
- `references/animation.md`: standard table, contracts, personality adaptation, authoring method, per-clip numbers
- `references/export-validation.md`: baking, export, export validation checklist, Defold open points
- `references/quality-gates.md`: gates G1, A–E, G5–G9, rubrics, scoring rules, review packet, design lock and regressions
- `references/known-problems.md`: problems of Mika, Daniel and Tex and the fixes that held
- `references/directory-standard.md`: final folder layout, work area, cleanup and preservation
- `assets/animation_standard.json`: the 25 clips (machine-readable); `assets/driver_brief_template.md`: the brief
- `profiles/riff-racers.md`: art direction, adaptive geometry budget, roster and benchmark, conventions
