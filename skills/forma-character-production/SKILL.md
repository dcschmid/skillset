---
name: forma-character-production
description: >
  Produces a complete, individual low-poly game driver and their vehicle from an approved master reference sheet:
  Forma modelling, Blender refinement, character and vehicle rigs, face controls, correctives, seated pose, the 25
  standard driving and personality animations, validated GLB exports and a clean self-contained driver folder. Use
  when asked to build, continue, validate or clean up a racing driver or kart (Riff Racers drivers/NN-name folders),
  to start the next driver from a name, genre, biography and reference sheet, or to check a driver against the
  design lock, animation standard or export rules. Not for single props, environments or generic Blender modelling
  (lowpoly-reference-to-blender), texture or shader audits (game-asset-pipeline-shaders) or Defold integration
  (defold-development).
---

# Forma character production

Builds one driver + vehicle pair per run, from five inputs to a validated, self-contained folder. The method is the
one that produced the approved Mika Blaze pilot (`drivers/01-mika-blaze/`). Mika is the **quality benchmark, not a
template**: every new driver gets their own face, body, hair, clothing, palette, personality and vehicle from their
own sheet.

## When to use / Do not use

Use for: a new driver from a reference sheet; any step of an ongoing driver production (modelling, refinement,
rigging, face, seated pose, clips, export, cleanup); checking a driver folder, export or master against the
standard. Do not use for: props, tracks and environments; generic Blender modelling without the Forma pipeline; engine
integration. Use the neighbouring skills for those and for deep glTF / texture audits.

## Inputs

| Input | Example | Required |
|---|---|---|
| Driver ID | `02` | yes |
| Driver name | `Nova Pulse` | yes |
| Music genre | `Synthwave` | yes |
| Personality and biography | text or file | yes |
| Approved master reference sheet | image file | yes, the only visual source of truth |
| Vehicle name | `kart` | default `kart` |
| Project | Riff Racers | load `profiles/riff-racers.md` (art direction, budgets, benchmark, conventions) |

Missing input → ask; never invent a design or a personality.

## Environment

Probe first, record versions in the stage report: `forma --version` (pilot 0.4.2), `blender --version` (5.3.0, bundled
Python 3.13; system Python has no `bpy`), `python3 -c "import numpy, PIL"`, `ffmpeg -version` (previews only).
Blender runs live through the Blender MCP add-on (steps 7–10, look-adjust-look work) or as
`blender -b file.blend --python script.py -- args` (steps 11–16). **Never more than 3 EEVEE renders in parallel**
(6 hung the NVIDIA driver). Scripts marked "Blender" below run inside Blender; the others on system Python.

## Workflow

Each step ends with evidence; a gate (G) ends with a review packet and a stop for the reviewer
(`references/quality-gates.md`). Correct incrementally: fix the largest named deviation, re-render, compare.
Rebuild a part only when the comparison shows the construction itself is wrong, and archive the original first.

0. **Scaffold.** `python3 scripts/new_driver.py --root PROJECT --id NN --name … --genre … --reference SHEET
   --personality-file BIO` → `drivers/NN-slug/`, `documentation/DRIVER_BRIEF.md`, `work/NN-slug/`. Refuses existing IDs.
1. **Analyse the sheet.** Views, scale per crop, contradictions, views to reconstruct → brief section 2.
2. **Design lock.** Fill the character and vehicle lock tables, the palette and the distinctness table against every
   existing driver (brief sections 3–5). **G1.**
3. **Vehicle in Forma** → `source/forma/<slug>_<vehicle>.forma` (`references/forma-modeling.md`).
4. **Character in Forma** → `source/forma/<slug>_driver.forma`, A-stance, separate facial-feature parts.
5. **Render and compare.** `scripts/forma_previews.py` + `scripts/contact_sheet.py` (reference crop first). Look at it.
6. **Refine** both until the rubric reaches 90 or the remaining gap is a documented Forma limit. Strict-clean exports
   into `source/forma/forma_export/`. **G2, G3.**
7. **Import into Blender**, archive originals as `<name>_forma` (`references/blender-refinement.md`).
8. **Technical and visual refinement.** Inspection, sRGB → linear colours, studio, face polish, deformation loops,
   vehicle pivots, ±20° steering clearance, cockpit room. Record the design signature. **G4.**
9. **Rigs.** Character and vehicle rigs with the compatible bone names, weights, IK/FK (`references/rigging-and-face.md`).
10. **Face controls and correctives.** Face controls, sequential expressions, `corr_*` keys; expression sheet. **G5.**
11. **Seated pose.** Fit `POSE_seated` to the approved vehicle by optimisation; driver ↔ vehicle coupling; fill the
    personality table (brief section 6). **G6.**
12. **Driving clips.** The 13 driving clips + vehicle clips (`references/animation.md`). **G7.**
13. **Personality clips.** The 12 personality clips + podium prop, adapted to this driver. **G8.**
14. **Export and validate.** `scripts/bake_export.py` (Blender) → `validate_glb.py`, `compare_glb.py`, reimport
    and reproducibility checks (`references/export-validation.md`).
15. **Clean up** the driver folder (`references/directory-standard.md`).
16. **Preserve** only final assets and required sources; `scripts/check_driver_dir.py --stage final --blender blender`
    PASS; delete `work/NN-slug/`. **G9.**

## Binding rules

- **The sheet decides.** Simplify a form for low-poly, never substitute or invent one. Reconstructed views are
  flagged in every report.
- **Individual identity.** Never recolour Mika or reuse her silhouette, face outlines, hair construction, palette,
  key poses or vehicle shell as a default. If the new driver reads as a variant of an existing one, stop and ask.
- **Quality bar.** Visual reference accuracy ≥ 90/100 for the character and for the vehicle; animation quality
  ≥ 90 per clip group. Scores come from rendered images and measured numbers that you looked at, with evidence per
  row and a stated margin. Without a comparison image: `VISUAL_REVIEW_REQUIRED`, no number. Code inspection and
  self-reports are not evidence.
- **Design lock.** After approval, never replace a model with a proxy, silently change geometry, remove details or
  change materials, and never let rigging or animation alter the approved look. Fit rigs, poses and clips to the
  approved asset. Check *every* approved asset at the start and end of each task (`design_signature.py` +
  `compare_signatures.py`, `compare_glb.py`, turnaround renders). A regression stops the work: restore by copy,
  prove it, document it (`references/quality-gates.md`).
- **Animation standard.** The 25 names, playback modes, vehicle tracks and pose contracts in
  `assets/animation_standard.json` are fixed. The motion, timing, gestures and faces are this driver's own; copying
  another driver's key poses, even re-timed, does not count as adapted.
- **Honest readiness.** Never claim technical readiness while a validation FAILs. Report technical and visual results
  separately; anything not run (e.g. Defold runtime) is UNVERIFIED.
- **Files.** Temporary work in `work/NN-slug/`. Never delete or overwrite approved sources; scripts write new names
  (dated suffix on collision). Never modify another driver's folder.

## Result vocabulary

- Gate decision: `APPROVED`, `CHANGES`, `REJECTED` (reviewer only; logged in the brief).
- Checks: `PASS`, `WARN`, `FAIL`; validators end with `VERDICT PASS|FAIL`.
- Design lock: `IDENTICAL`, `ADDITIONS_ONLY` (new work, approved items untouched), `CHANGED` / `DIFFERENT` (regression).
- Forma rebuild: `SURFACE_IDENTICAL` / `DIFFERENT`.
- Not observable: `VISUAL_REVIEW_REQUIRED`, `UNVERIFIED`.

## Scripts

| Script | Runs in | Purpose |
|---|---|---|
| `scripts/new_driver.py` | Python | scaffold folder, brief, work area from the five inputs |
| `scripts/check_driver_dir.py` | Python (+ Blender) | directory standard, leftovers, master dependencies |
| `scripts/forma_previews.py` | Python + forma | front / side / back / 3/4 / top / close-up views of a Forma source |
| `scripts/forma_rebuild_check.py` | Python + forma | source still reproduces the approved Forma export (per-part surfaces) |
| `scripts/contact_sheet.py` | Python | labelled grid: reference vs render, clip frames |
| `scripts/design_signature.py` | Blender | hash meshes, UVs, shape keys, weights, materials, rigs, actions, textures |
| `scripts/compare_signatures.py` | Python | design-lock diff of two signatures |
| `scripts/render_clip_frames.py` | Blender | evenly spaced frames per clip and view for animation review |
| `scripts/bake_export.py` | Blender | bake all standard clips, export driver + vehicle GLB, strip gameplay channels |
| `scripts/glb_strip_channels.py` | Python | remove gameplay-owned channels from a GLB |
| `scripts/validate_glb.py` | Python | GLB pair vs animation standard and export rules |
| `scripts/compare_glb.py` | Python | export design lock: geometry, materials, rig, sampled clips vs approved GLB |
| `scripts/gltf_eval.py` | library | GLB reader / animation evaluator used by the validators |

Every script prints usage with `--help` (Blender scripts: header comment) and is read-only except for its named output.

## References

- `references/forma-modeling.md` — geometry construction, faces, hair, clothing, hands, vehicle shell, wheels, engine, palette
- `references/blender-refinement.md` — import, inspection, colour, face polish, topology prep, vehicle pivots and clearance
- `references/rigging-and-face.md` — bone names, weights, IK, grip, face controls, correctives, secondary motion, seated pose
- `references/animation.md` — standard table, contracts, personality adaptation, authoring method, per-clip numbers
- `references/export-validation.md` — baking, export, export validation checklist, Defold open points
- `references/quality-gates.md` — gates G1–G9, rubrics, scoring rules, review packet, design lock and regressions
- `references/known-problems.md` — every problem the pilot hit and the fix that held
- `references/directory-standard.md` — final folder layout, work area, cleanup and preservation
- `assets/animation_standard.json` — the 25 clips (machine-readable); `assets/driver_brief_template.md` — the brief
- `profiles/riff-racers.md` — art direction, budgets, Mika benchmark, conventions
