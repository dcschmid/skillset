# GLB export and export validation (step 14)

Deep glTF audits (texture formats, VRAM, Khronos validator) belong to `game-asset-pipeline-shaders`; engine import
checks to `defold-development` (`gltf_preflight.py`). This file is the character / vehicle specific part.

## Contents
- Baking and export
- What the GLBs contain and what they cannot
- Export validation checklist
- Commands
- Engine hand-over notes (Defold)

## Baking and export

`scripts/bake_export.py` (Blender, background, never saves the master):

1. plays every standard clip and samples every frame after evaluation (IK, Child Of, limits, drivers): local bone
   transforms of the driver rig and of the listed vehicle bones, and every shape-key value;
2. mutes constraints, removes drivers, writes linear per-frame actions on NLA tracks named after the clip;
3. applies a non-unit vehicle armature scale and moves object scale of bone children into mesh data (glTF reimport
   misplaced bone-parented meshes under a scaled armature by up to 77 mm);
4. exports `<slug>_driver.glb` (skin + morph targets + morph animation) and `<slug>_<vehicle>.glb` (rigid bone
   children), glTF settings `NLA_TRACKS`, Y-up, force sampling, frame step 1, no animation optimisation;
5. strips the gameplay-owned vehicle channels (`root`, `wheel_*`, `CTRL_wheel_spin`) with `glb_strip_channels.py`;
6. writes `<slug>_bake_expect.json` (sampled world positions) for reimport checks.

Verified on the pilot master: the driver GLB came out byte-identical to the approved export; the vehicle GLB identical
within 0.0001 mm (float noise of ~1e-8 in two node rest rotations).

The podium (or any prop) is a separate static GLB in the driver's space (origin = driver root).

## What the GLBs contain and what they cannot

- Contain: meshes, materials (incl. `KHR_materials_emissive_strength` when emission is used), one skin (≤ 4
  influences), morph targets with names in `extras.targetNames`, 25 driver clips, vehicle clips for the
  vehicle-track names, one key per frame at 60 fps, LINEAR.
- Cannot contain: constraints, IK, drivers, face controls, corrective drivers, NLA blending. The baked result is all
  the engine gets. To change a clip, edit the master and export again; never edit a GLB by hand.
- glTF space: Y-up, front +Z, metres; feet / tyres at y ≈ 0.

## Export validation checklist

Run all of it after every export; a FAIL blocks the delivery.

- [ ] `validate_glb.py --driver … --vehicle … --max-tris-driver N --max-tris-vehicle M` → `VERDICT PASS`
      (25 + vehicle-track clips present, durations match between pair, baked interpolation, one key per frame,
      one skin, ≤ 4 influences, morph targets present, no required extensions, gameplay nodes not animated,
      vehicle on the ground, budgets). Every WARN is fixed or written into the technical report.
- [ ] `compare_glb.py APPROVED NEW` against the last approved export → `IDENTICAL` for everything that was approved;
      new clips appear as "new clips". Any DIFF on approved geometry, materials, rig or clips is a design-lock
      regression (quality-gates.md).
- [ ] Blender reimport: import both GLBs into an empty scene, play every clip, compare bone / vehicle positions with
      `<slug>_bake_expect.json` (pilot: ≤ 0.001 mm) and confirm the hand stays on the wheel (≤ 0.001 mm).
- [ ] Wheel spin stays free: rotate `wheel_fl` in the GLB (or in an engine) and confirm the wheel turns about its
      axle (pilot: 0.068 mm centre shift).
- [ ] Re-export reproducibility: a second `bake_export.py` run into a temp folder gives identical files
      (`cmp` or `compare_glb.py`).
- [ ] Visual: reimport render (turnaround + one seated frame) compared with the master render. Numbers do not catch
      a wrong material or a missing decal.
- [ ] `defold-development/scripts/gltf_preflight.py` on all GLBs (static importability), then
      `scripts/defold_runtime_test.py … --engine-run` when Java, bob.jar and a display exist (section "Engine
      hand-over notes"). Anything not run in the engine stays UNVERIFIED in the report.
- [ ] Sizes and SHA-256 of every shipped file recorded in `technical_validation_report.md`.

## Commands

```sh
S=<skill>/scripts; D=drivers/NN-slug
blender -b $D/source/blender/<slug>_master.blend --python $S/bake_export.py -- \
    --slug <slug> --out-dir $D/exports --driver-rig <Rig> --driver-mesh <Body> \
    --vehicle-rig <KartRig> --vehicle-bake chassis,steer_fl,steer_fr,steering_column,CTRL_steer
python3 $S/validate_glb.py --driver $D/exports/<slug>_driver.glb --vehicle $D/exports/<slug>_kart.glb \
    --max-tris-driver 7500 --max-tris-vehicle 5000 --max-materials-driver 24 --max-materials-vehicle 8 \
    --out $D/documentation/validation_data/exports_check.json
python3 $S/compare_glb.py APPROVED_driver.glb $D/exports/<slug>_driver.glb --out work/NN-slug/driver_diff.json
```

Export into `work/NN-slug/exports_candidate/` first while a previous approved export exists; copy into `exports/`
only after compare and review pass.

## Engine hand-over notes (Defold)

Runtime test with `scripts/defold_runtime_test.py` (Defold 1.14.1, Linux, Vulkan on AMD RADV, 2026-12-06): Mika,
Daniel, Tex and Nia **PASS**: bob build without errors, engine start without errors, all 25 driver clips and 17 vehicle
clips play, morph target counts match the GLB (37–40), the clips animate the morph weights (max 0.99–1.10), the
vehicle's rigid bone children (wheels, steering wheel) follow the vehicle clips, the podium loads.

```bash
python3 scripts/defold_runtime_test.py drivers/NN-slug --bob PATH/bob.jar --out WORK/defold_test --engine-run \
  --shot-cmd 'spectacle -b -n -a -o {out}'      # screenshots optional; without --engine-run: build only
```

What the integration must do (the GLBs themselves need no change):

| Topic | Finding |
|---|---|
| Clips | An animation set takes **one animation per GLB file**, named after the file; the other clips of a multi-clip GLB are dropped silently. Split the clips into one GLB per clip (the test script does it) or export them that way for the game |
| Morph targets | Imported (2D array texture `morph_targets`, three layers per target) and animated by the clips; they render only with a vertex shader that samples `morph_targets` with the weights uniform `morph_targets_weights[ceil(n/4)]` (manual: model-animation, "Shader support"). The built-in 1.14.1 shaders contain no morph code. `model.set_blend_weights()` overrides work |
| Vulkan shaders | Without `[shader] output_spirv = 1` every shader failed on Vulkan ("Unable to get a valid shader from a ShaderDesc") |
| Vehicle | Rigid bone-child meshes need a non-skinned material (bob refuses a skinned one); they follow the bones |
| Not tested | the game's own materials and pipeline, OpenGL / GLES2 / WebGL, Windows, HTML5, performance and draw calls |
| Draw calls | one primitive per material per mesh; many materials = many draw calls |
| File size | driver GLB ≈ 9.4–10.4 MB, mostly per-frame keys; one GLB per clip repeats the mesh unless the clip files carry only the animation |
