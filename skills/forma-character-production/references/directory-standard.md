# Production directory standard and cleanup (steps 15–16)

## Final layout

```
drivers/NN-driver-name/                    NN = two-digit ID, name = lowercase, hyphens; slug = name with "_"
  README.md                                identity, numbers, layout, how to rebuild / validate (relative paths only)
  reference/                               approved master reference sheet(s), never edited
  source/forma/
    <slug>_driver.forma, <slug>_<vehicle>.forma
    forma_export/<slug>_driver_forma.glb, <slug>_<vehicle>_forma.glb   the exact exports Blender imported
    forma_validation_*.json, README.md
  source/blender/
    <slug>_master.blend                    THE editable master (compressed, relative paths)
    textures/                              everything the master links
    scripts/                               only scripts the README uses (+ their data), runnable from here
  exports/
    <slug>_driver.glb, <slug>_<vehicle>.glb, [<slug>_podium.glb]
  previews/
    <slug>_hero.png, <slug>_character_turnaround.png, <slug>_<vehicle>_turnaround.png,
    <slug>_expression_sheet.png, <slug>_driving_showcase.mp4, <slug>_personality_showcase.mp4
  documentation/
    DRIVER_BRIEF.md                        inputs, design lock, personality table, approval log
    CHARACTER_PRODUCTION.md                how this driver was made, with measured numbers
    animation_inventory.md / .json         every clip: duration, frames, playback, content, transitions
    technical_validation_report.md / .json
    stage_reports/                         one report per gate
    validation_data/                       raw check output (signatures, validator JSON, bake expectations)

work/NN-driver-name/                       temporary: renders, frames, candidate exports, scratch copies, scripts
                                           in progress. Never shipped, deleted after G9 approval.
```

`scripts/new_driver.py` creates the skeleton, the brief and the work area. `scripts/check_driver_dir.py
drivers/NN-slug --stage scaffold|final [--blender blender]` checks it.

## Rules during production

- Everything temporary goes to `work/NN-slug/`: render frames, test exports, comparison sheets, scratch `.blend`
  copies, experiments. The driver folder only receives approved or final files.
- A file in the driver folder is written once per approval. Replacing it requires the regression / re-approval
  procedure (quality-gates.md); keep the previous version in `work/` until the new one is approved.
- Never delete or overwrite an approved source (Forma source, approved Forma export, master). Scripts write to new
  names; collisions get a dated suffix.
- Paths inside the folder are relative. The folder must work after being moved or copied.

## Cleanup (step 15) and preservation (step 16)

Only after the delivery gate's validation has passed and the reviewer has approved:

1. Run `check_driver_dir.py … --stage final --blender blender`. It fails on missing deliverables and on leftovers
   (`*.blend1`, `__pycache__`, `build/`, `frames/`, `*.unstripped.glb`, `*.tmp`, `untitled*`), absolute or missing
   master dependencies, and linked libraries.
2. Move anything worth keeping as history (stage scripts as they ran) into `source/blender/scripts_history/` with a
   note that it is a record, not runnable. Delete the rest of `work/NN-slug/`.
3. Do not clean inside the master after approval (history collections, old datablocks): it would change the approved
   file. Remove them *before* the final approval if they should go.
4. Re-run the checker (PASS, work area gone), record sizes and SHA-256 of the shipped files in the technical report.
5. Independence test: hide or rename any old stage folder outside the driver folder and re-run the validators from
   inside the driver folder; they must still pass.
