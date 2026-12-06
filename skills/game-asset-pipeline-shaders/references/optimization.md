# Budgets, profiles, optimization reports

All numbers live in `asset-pipeline.yaml` (defaults + project overrides).
No fixed per-game or per-hardware constants; profiles are starting points
for measurement, not law.

## Profiles (config keys, editable)

`low-end · integrated-gpu · midrange · high-end · mobile · web`
Per profile: texture max size, texture VRAM, mesh tris per asset/scene,
material count, draw calls, shader cost class, transparency layers,
package size, load-time target. Values ship blank-ish in the template;
projects fill them from measurement.

## Measurement vs estimation

| Metric | Estimated by | Measured by |
|---|---|---|
| texture VRAM | w·h·bpp·mip math | profiler/GPU capture |
| mesh GPU verts | export log (seams split verts!) | profiler |
| draw calls | batch analysis | profiler/engine stats |
| load time | file bytes | timed headless run |
| shader cost | instruction/sample count | frame capture |

Report columns carry `(est)` or `(meas@<tool>)`. Never present estimate as
measurement.

## Mesh pass rules

- Blender poly count ≠ GPU vertex count: UV seams, hard edges, material
  splits multiply verts — measure post-export.
- LODs: generate to profile steps, quality-compare at each step; protect
  faces/silhouettes/joints/wheels/thin geometry/collision/gameplay meshes
  from aggressive decimation (report, don't crush).
- vertex-cache/fetch optimize: reversible reindex, verify render unchanged.
- instancing: identical meshes report; merge only with approval.

## Characters and vehicles: performance evidence

For rigged characters and vehicles, report from the exported GLB, not from
the Blender scene: `gltf_validate.py FILE.glb` prints a `stats:` note with GPU
vertices (after seam / hard-edge splits), triangles, mesh primitives drawn per
node instance (`draw_calls(est)`), materials used, skins, max joints per skin,
influences per vertex, morph targets, clips, channels, keyframes and bytes.

- Measured example (Riff Racers driver 02, 2026-12-05): driver 7,264 tris,
  14,235 GPU verts (seams and flat shading split vertices), 16 primitives, 68 joints,
  39 morph targets, 25 clips, 10.6 MB; kart 4,772 tris, 27 primitives for 9
  materials (one primitive per mesh object and material: separate rigid parts
  cost draw calls even when they share a material).
- A grid of N characters multiplies these numbers; state the sum and mark the
  frame-time effect `estimated` until measured in the engine.
- Optimise only with evidence and only where the approved look survives:
  merging rigid parts that share a material and bone, a palette texture
  instead of many flat materials, keyframe reduction of baked clips. Each
  change of an approved asset needs its owner's design-lock check (pixel diff
  of turnarounds, geometry compare) before it ships.
- No triangle limit (a reviewer may lift one) is not a reason to skip the
  numbers: report them anyway.

## Optimization report (every optimize/benchmark/compare run)

before/after per asset: file size · VRAM (est/meas) · verts · tris · draw
calls (if measurable) · load time (if measurable) · pixel diff/SSIM (if
RENDER possible) · style risk · residual findings. Delivered JSON + Markdown
(`asset_report.py`), HTML optional.
