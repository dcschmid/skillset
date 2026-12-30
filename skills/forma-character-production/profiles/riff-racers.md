# Profile: Riff Racers

Load only for explicitly named Riffcharged Racing (formerly Riff Racers) drivers (music-themed kart racing, Defold, 12 drivers each with their own kart). The skill
was built on this project; the base workflow stays usable for other character + vehicle pairs.

## Art direction (shared by every driver)

- Stylized low-poly: flat-shaded facets, purposeful chamfers, readable silhouettes at game distance, no smooth
  shading, no texture painting beyond small palette textures. Handcrafted, organic but simplified forms with natural
  anatomy; never a primitive mannequin and never a blanket bevel or subdivision (`references/modeling-strategy.md`).
- Chunky, slightly heroic proportions: large head (the pilot head group was scaled +7 % around the chin), big hands
  and footwear, compact torso. The exact ratios come from each sheet.
- Faces carry the identity: decal-shell eyes, brows, mouth on an angular head with planes placed on the sheet's
  landmarks (cheekbones, jaw, chin); expressions through shape keys.
- Vehicles: angular faceted shells, chunky tyres, a visible engine and exhaust, decals that echo the driver's emblem.
- Shared look, individual design: the drivers share the rendering style and level of detail, not the shapes. Each
  driver gets its own silhouette, palette, emblem, hair mass and vehicle silhouette from its sheet.

## Music genre → design and motion

Genre informs personality and motion; the sheet decides every visual. Write the chosen mapping into the brief:
tempo (bpm) for the groove loops, the signature gesture (`character_select`, `victory_*`), and the attitude at the
wheel (`drive_idle`, `boost`). Mika (rock): 120 bpm, rock "horns", fist pumps, confident smirk.

## Benchmark: Mika Blaze (driver 01, approved)

`drivers/01-mika-blaze/` is the quality benchmark and the reference implementation. Use it to calibrate level of
detail, rig and clip quality. Do not use its geometry, palette, silhouette or key poses as a template.

| Item | Mika Blaze |
|---|---|
| Driver | 3,703 vertices, 7,006 triangles, 24 materials, 57 bones (44 deform), 39 shape keys (29 face controls, 6 correctives) |
| Kart | 15 meshes, 4,784 triangles, 8 materials, 11 bones |
| Clips | 25 driver clips, 17 kart clips, 60 fps, driver GLB 9.4 MB |
| Forma stage | kart ≈ 88 → 90, driver ≈ 83 → 90 (edge) on the Forma rubric |
| Blender stage | driver ≈ 90.5, kart ≈ 92.5 |
| Effort | 9 tasks; the largest losses: design-lock regression of the kart (Task 07), reactions too small at game distance |

## Roster and what each production taught

| Driver | Status (2026-12-05) | Modelling | Lesson carried into V2.0 |
|---|---|---|---|
| 01 Mika Blaze | delivered, approved, frozen | Forma → Blender refinement | the benchmark; Forma + Blender works for this style of character |
| 02 Daniel Stormforge | delivered (G9, five change rounds), frozen | Forma → Blender refinement | measure before editing; collision proxies; seat and clearance sweeps; scaling checklist |
| 03 Tex Rivers | in production, corrective pass D17 paused for review | Forma → Blender refinement failed (rounds 1–11) → direct mesh for head, face, hair, hat, cloth, boots | adaptive method per component; iteration limit; geometry vs presentation |

Tex's records use the V1 gate names (G2–G4 approved as "documented Forma limit", G4 open); at the next gate the
mapping of `references/quality-gates.md` applies.

## Adaptive geometry budget

Decided by the reviewer on 2026-12-21: polygon and geometry budgets are **no hard limits** any more, for every driver
and kart, existing or future. This replaces the ceilings of 2026-12-04 (7,500 / 5,000 triangles) and every raise per
driver. No approval is needed only to raise a triangle count.

- **Priority order:** individual identity, reference accuracy ≥ 90 / 100 (aim for 95), low-poly art direction,
  animation and deformation quality, then efficiency.
- **Spend geometry where the sheet shows form:** face, eyes, jaw, hair masses, joints, hands, folds, footwear,
  accessories; on karts bodywork, tyre and rim roundness, cockpit, engine, exhaust, lights, emblems. Never drop a
  recognisable design element to save triangles.
- **Not a licence for inflation:** no blanket subdivision, no smoothing instead of a correct shape. Facets stay
  intentional. A correct shape often needs fewer triangles than a wrong one (Sage Chen's hair: 7,144 → 6,692).
- **Measure and report** the triangles, vertices, materials, primitives and file sizes before and after every change
  (`validate_glb.py` without `--max-tris-*` reports the counts without a verdict on them). `--max-tris-*` remains
  useful as a regression guard against accidental growth, set from the measured value.
- **Whole grid:** 12 animated drivers and karts can be on screen at once. Give the sum for the roster. Recommend
  optimisations only from evidence. Materials (draw calls) and per-frame clip data are the first levers, because they
  change no geometry. Defold performance with a full grid is UNVERIFIED until it is measured.

Reference values: the pilot Mika Blaze was approved with 7,006 driver and 4,784 kart triangles, 24 and 8 materials,
25 + 17 clips. Tex's bevel and subdivision round reached 72.7k driver triangles without looking closer to the sheet.

## Engine

Defold, glTF 2.0 GLB. Nothing of the pilot has been tested in Defold yet; the open runtime points are listed in
`references/export-validation.md`. Engine integration belongs to `defold-development`.

## Conventions that differ from repository defaults

- Facing (decided 2026-12-04): drivers and karts face **−Y in Blender** (+Z in glTF, the glTF / Defold forward),
  as the approved pilot does, so rigs, clips and scripts stay compatible. This is a recorded exception to the
  repository-wide "+Y facing" in `AGENTS.md`.
- Driver folders live in `drivers/NN-driver-name/` of the production project, not in `assets/`.
