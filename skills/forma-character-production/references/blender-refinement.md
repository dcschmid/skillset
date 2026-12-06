# Blender master: import, rebuild script, technical and visual refinement (steps 3–8)

General Blender modelling, mesh validation and ortho view renders belong to `lowpoly-reference-to-blender`
(`validate_mesh.py`, `render_reference_views.py`, `check_bpy_api.py`); this file covers what the driver master needs
on top of it: the Forma hand-over, the rebuild script that also runs the direct-mesh builders
(`references/direct-mesh-modeling.md`), inspection, colour, studio and vehicle preparation.

## Contents
- How to drive Blender
- Import and archive
- Rebuild script
- Inspection and what to fix or keep
- Colour and studio
- Visual refinement without losing the design
- Topology preparation for deformation
- Vehicle preparation: pivots, steering clearance, cockpit room
- Master file layout

## How to drive Blender

- **Live (Blender MCP add-on, `execute_code` on 127.0.0.1:9876):** best for steps 3–10, where you look, adjust and
  look again. Keep each script in `work/NN-slug/scripts/` so it can be re-run.
- **Background (`blender -b file.blend --python script.py -- args`):** repeatable, parallel, scriptable. Used for
  steps 11–16. A background script never saves unless that is its explicit job.
- At most 3 EEVEE renders at the same time on this machine (6 hung the NVIDIA driver).
- Run `check_bpy_api.py` of `lowpoly-reference-to-blender` on any new bpy script (Blender 5.3 removed
  `Mesh.is_manifold`, `use_auto_smooth`, `area_tri_loop`; actions use layers / strips / channelbags / slots).

## Import and archive

- Import both Forma GLBs (`<slug>_driver_forma.glb`, `<slug>_<vehicle>_forma.glb`) into the new master. Every part
  arrives as its own object named like the Forma part.
- Before changing a part, duplicate it as `<name>_forma` into a collection `_archive_forma_import`, excluded from
  render and export. This kept every Forma original recoverable without a second file.
- Record the SHA-256 of the Forma sources and exports before Blender work starts; they are approved inputs now.

## Rebuild script

Status: Used on Tex Rivers for every round since the Blender stage.


One shell script rebuilds the master from its sources, so any component can be changed and the whole asset
reproduced: generate Forma sources → strict-check them (**before** deleting the old master; a failed variant once
deleted it) → import → weld → vehicle pivots and steering cut → direct-mesh builders → degenerate cleanup → colour,
lights, AO → clearance check, inspection, review renders. Keep the previous master as a dated copy before each pass.

## Inspection and what to fix or keep

Inspect per object: triangles, zero-area faces, non-manifold / boundary edges, inverted shells, winding, materials,
transforms, intersecting pairs. Then decide per finding:

| Finding | Pilot verdict | Action |
|---|---|---|
| Zero-area slivers from Forma unions | defect | split the neighbouring face at the collinear vertex; mesh stays manifold |
| Faces under 1 mm² (validator FAIL) | valid tiny facets on decals and seams | keep, document |
| Decal / trim shells overlapping their base | intentional | keep; check renders for z-fighting |
| Duplicate materials (`gold.001`), unused `Material` | clutter | merge and purge |
| Wheel names mirrored (viewer's left) | wrong convention | rename: left = driver's left = +X |

## Colour and studio

- Convert every base colour sRGB → linear once (Forma stored sRGB numbers as linear factors). Add emission (lights,
  glowing decals) here; export uses `KHR_materials_emissive_strength`.
- Studio: EEVEE, soft area key, fill, rim and top light, neutral grey background and floor. **View transform
  Standard**: AgX pushed saturated reds toward orange. Save every review camera in the master.
- Keep the studio in its own collection (`Studio`) so render scripts can keep or hide it.

## Visual refinement without losing the design

- Work from the comparison image (reference crop next to the render, same angle), fix the largest deviation first,
  re-render, compare again. Change only what a deviation names.
- **Face decal edits:** move decal vertices in the image plane only, then project them back onto the head surface by
  BVH ray cast, keeping each vertex's original offset from the surface. Brows, lash flick, smile width and chin moved
  this way without a decal floating or sinking. After every face edit, check decal pairs for new overlaps (the pilot's
  brow edit touched the lashes and had to be fixed).
- Add an inner mouth and a teeth row (≈ 140 triangles) under the mouth stroke, 0.4–0.8 mm behind it at rest; the
  open-mouth expressions reveal them.
- Rebuilding a part (e.g. the ponytail into 8 broad blades + core, 372 instead of 740 triangles) is allowed when the
  rebuild matches the sheet better; archive the original first.
- **No blanket bevel or subdivision** (Failure, Tex round 11): a 10 mm bevel plus one Catmull-Clark level on every
  driver part (72.7k triangles) rounded the blocks but left the wrong shapes; the reviewer still saw the same
  differences. Bevels are local design decisions (kart edges: 2 segments, 22 mm, Proven). When a part reads blocky,
  check its construction and proportions and rebuild it (direct-mesh-modeling.md).
- Review light and cameras are presentation: matching the sheet's painted contrast and its ~25° eye-level 3/4 view
  with a long lens (120 mm at 8.4 m) made renders comparable (Tex round 4), but changed no geometry. Freeze them before
  geometry rounds and report light changes separately.
- Smoothing does not work on union geometry: Laplacian smoothing folded the knee. A convex envelope interpolated
  between the two joint rings (shin ring ↔ thigh ring) fixed the knee step; panels and piping followed through
  displacement transfer.

## Topology preparation for deformation

- Insert deformation loops by planar bisect **inside existing flat facets** (shape change ≤ 3 µm): elbows, knees,
  hips, shoulders, wrists, neck. The pilot added +1,338 triangles this way.
- Test before rigging: a throw-away linear-blend-skinning test in Python on a mesh copy (bend 90–150°), measure gaps
  and collapse. The shoulder needed a hidden filler (2 × 80 triangles) to close the armpit above 100° raise.
- Join the character parts into one skinned mesh in step 9 only; keep a `part_id` integer attribute plus a text block
  with the part names, so every later check can address "gloves", "head", "boots" etc. on the joined mesh.

## Vehicle preparation: pivots, steering clearance, cockpit room

- Group parts into a pivot hierarchy with origins at hubs and kingpins:

```
<Slug>_Kart_root
└─ chassis
   ├─ body_shell, seat, engine, exhausts, axles
   ├─ steer_pivot_fl / _fr → knuckle + wheel_fl / _fr
   ├─ wheel_rl / wheel_rr
   └─ steering_pivot (column axis) → steering wheel
```

- Steering clearance: rotate the front wheels to ±20° and test for contact. If the body wraps the wheels, widen the
  track and cut the swept tyre volume (±18° + 4 %) from the body parts with an EXACT boolean. The boolean works on
  the individual Forma parts, not on merged groups whose shells overlap.
- Cockpit room: seat the driver early (rough pose) and check legs and feet. The pilot cut a hidden foot tunnel under
  the bodywork; outside renders before/after differed by ≤ 0.008/255, so the design was unchanged.

## Master file layout

- One master: `source/blender/<slug>_master.blend`, scene `Master` at 60 fps holding everything that ships.
- Collections: `<Slug>_Driver`, `<Slug>_Kart` (or vehicle name), `Studio`, cameras, and hidden history collections
  (`_archive_forma_import`, …) excluded from render and export.
- Textures in `source/blender/textures/`, linked with relative paths (`//textures/...`). Save with `compress=True`
  (uncompressed re-save grew the pilot master from 3.3 to 32 MB).
- Text blocks for data the scripts read (`part_ids`, `pose_library`, `face_expressions`, `rig_landmarks`).
