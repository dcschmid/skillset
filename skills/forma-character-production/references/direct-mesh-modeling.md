# Direct mesh modelling in Blender (organic components)

How to build heads, faces, hair, hats, clothing and footwear as hand-placed low-poly meshes with
`scripts/mesh_lib.py` (bpy + bmesh). Extracted from the Tex Rivers corrective pass (D17, 2026-12-05). Status of
every technique here: **Proven**: Tex Rivers passed Gate E and G9 with them (2026-12-05), and Nia Solara (driver 04,
the first full V2.0 production) passed Gates A, B, C, E and G9 with body ring lofts, a head ring lattice, projected
face decals, hair masses with leaf locks, clothing shells and lofted sneakers (2026-12-06). Treat the numbers as
Tex's, the patterns as reusable.
Strategy and when to choose this method: `references/modeling-strategy.md`.

## Contents
- Set-up: units, builder script, rebuild order
- Head: ring lattice
- Face features: projected decal slabs
- Beard, sideburns, fringe
- Hat: crown, band, vertex-controlled brim
- Hair: cap and locks
- Clothing: collars, scarves, rolled sleeves
- Footwear
- Checks after every build
- Pitfalls seen in production

## Set-up: units, builder script, rebuild order

- Model in **sheet units** (1 unit = 1 px of the turnaround figure; X lateral, front = −Y, Z up, ground 0) and scale
  once in `to_object(..., scale=k)`. Every coordinate is then a measurement you can check against the gridded crop.
- One builder script per pass (Tex: `s08p_custom.py`) opens the master, builds the components, `retire()`s the parts
  it replaces (they move to the excluded `_replaced_forma` collection as `<name>_forma`) and creates the new objects
  **under the old names and materials**, so every later script (inspection, AO bake, rigging, part ids) still works.
- Guard against double runs (a scene property such as `custom_pass`), and run the builder from the same rebuild
  script as the Forma import: Forma export → import → weld → kart pivots / steering cut → **builders** → degenerate
  cleanup → colour, light, AO. The rebuild script strict-checks the sources before it deletes the old master (a
  failed variant once deleted the master).
- Keep the previous best master as a file copy before each pass (Tex: `baseline_r12_pre_corrective/`,
  `baseline_r53_corrective_wip/`).

## Head: ring lattice

The head is a loft through ~10 horizontal half rings (front centre → side → back centre), mirrored by `full_ring`:

```python
HEAD = [  # (z, half ring): 0 front, 1 nose bridge / inner eye, 2 outer eye / cheek front, 3 cheekbone corner,
          #                4 side, 5 back corner, 6 back            (sheet units, Tex: cheeks ±15, eyes z 225-228)
    (201.0, [(0, -13.5), (3.5, -13.0), (6.0, -10.5), (7.0, -7.0), (6.5, -2.0), (4.5, 0.5), (0, 1.0)]),   # chin
    (212.5, [(0, -18.2), (4.8, -17.6), (9.5, -15.8), (13.1, -11.0), (14.1, -2.0), (11.0, 8.0), (0, 11.0)]),  # mouth
    (226.5, [(0, -19.4), (4.6, -18.0), (10.5, -17.3), (15.0, -10.0), (15.4, 2.0), (12.5, 15.5), (0, 19.5)]),  # eyes
    # ... a ring at every landmark height: chin, jaw corner, mouth, cheekbone, eye line, brow ridge, forehead, crown
]
loft(bm, [full_ring(h, z) for z, h in HEAD], cap0=(0, -6.5, 199.6), cap1=(0, 1.5, 243.0))
```

- Put a ring at every landmark height and a column at every landmark (nose bridge, outer eye, cheekbone corner):
  the planes then fall where the sheet paints them (cheekbone, jaw taper, chin) and stay flat-shaded facets.
- The brow ridge ring sticks out slightly in front of the eye ring (a socket without booleans); the chin is a fan cap.
- `lerp_half(HEAD, z)` returns the surface at any height, so beard, hair and sideburns sit exactly on the head.
- Nose: convex `hull` of ~12 points (bridge, tip, wings, base, two points inside the face). Profile from the side
  view: tip y and z measured (Tex: y −23, z 219.5).

## Face features: projected decal slabs

`project(bm, bvh_of(head), outline, 'y', -1, offset, depth)` puts an outline traced in the front view onto the head and
extrudes it into a closed slab. Layer order by offset (Tex): whites 0.15 · irises 0.30 · pupils 0.42 · lids 0.48 ·
glints 0.54 · brows 0.7 · mouth 0.25 (units). Mirror the outline in x for the second eye.

- Identity lives in the outlines: Tex's first eyes were too round and "cute"; a narrower sclera plus a **heavy
  upper-lid slab** over the top of the iris and angular, thick brows gave the confident look of the sheet.
- A mouth is a thin asymmetric polygon (smirk), not a line of equal width.
- Sideburns and anything on the side of the head: project along x (`axis='x'`) from both sides.

## Beard, sideburns, fringe

- Beard = `shell`: a grid of columns (around the jaw) × rows (top → bottom); outer point = head point + radial normal
  × thickness, inner = head point − normal × 0.8. Thicker at the goatee (+1.3), a hanging bottom row below the chin
  (drop 2.6–3.4 units) gives the beard volume in the side view.
- The beard top follows the mouth corners (Tex D13: chin beard only, no moustache, sideburns do not connect).
- Fringe: a projected outline with pointed strands under the hat brim.

## Hat: crown, band, vertex-controlled brim

- Crown: 16-point superellipse rings (`sq ≈ 3.2`) for the faceted, squarish crown; front pinch (rings pulled in at
  the front sides), top sloping towards the back, a fan cap slightly below the rim for the centre dent.
- Band: a ring pair between the first two crown rings, offset 3 % outward.
- Brim: rows f = 0 … 1 between the crown base ring and the outer ellipse; height per vertex
  `z = base(y) + curl(angle) · f^1.35`, with
  `curl = side_lift · cos²(a) + (front_dip if front else rear_droop) · sin²(a)`. Separate front and rear terms: Tex's
  sheet has the rear edge ~15 units lower than the front (side view z 221 vs 236), a symmetric curl misses that.
  Give the brim thickness (top grid and bottom grid, ~4 units at the crown, thinner at the edge) so the side reads.
- Star or emblem: `project(..., cuts=1)` onto the crown front.

## Hair: cap and locks

- Cap = `shell` over the back half of the head lattice (columns from the side to the back, rows from the hat line
  down), thickness growing towards the back.
- Locks = `hull` of 8 points: root (4), a widened middle bent outward (3), tip (1); mirrored pairs plus one at the
  nape. Few and bold: half-width 3–5 units on a 30-unit head.
- **Measure the hair silhouette first**: Tex's sheet shows hair flaring to ±34 units at ear height (face ±15). A cap
  confined to the back of the head missed that by 27 units in the front profile.

## Clothing: collars, scarves, rolled sleeves

- Collar roll = `tube` of `oval` rings with a `jitter` list (radius factors 0.96–1.06) so it reads as cloth.
- Neckerchief front = `shell` grid following the chest plane, alternating fold offsets (−1.5 / +0.3 units) on the
  middle rows, tip slightly to one side as on the sheet; tail = `shell` along a path of points; knot = `hull`.
- Rolled sleeve = rings along the arm axis with a profile of bulges and an indent between the two rolls,
  jittered. Place it from measured joint points (sleeve opening centre → forearm top) and make it **overlap the
  forearm**; Tex's first cuff ended 9 units above the forearm and left a visible gap.

## Footwear

- Shaft = `tube` of superellipse rings (`sq 2.6`, `flat_front=True` so a flat facet faces forward for the emblem),
  narrower at the ankle, flared at the top; cuff band = a second short tube.
- Foot = `loft` of 8-point sections from heel to toe (flat sole edge, rounded toe box), fan caps at heel and toe;
  sole = the same sections widened, separate dark material; heel block = `hull`.

## Checks after every build

- `mesh_report(obj)` per new object: triangles, zero-area faces, boundary / non-manifold edges, inverted. Expect
  0 / 0 / 0 / False. Run the project's full inspection afterwards (Tex: 0 zero, 0 non-manifold, 0 inverted).
- Render the component at matched angles (front, 3/4, side, close-up) next to the sheet; measure with
  `scripts/profile_cmp.py`. Compare under the same light as the previous round.
- Joints and connections: every part overlaps its neighbour; look at the close-ups for gaps (cuff ↔ forearm,
  hair ↔ hat, beard ↔ face).

## Pitfalls seen in production

| Problem (Tex) | Fix that worked or the lesson |
|---|---|
| Decal star on a 10-sided shaft bent over several facets and read as a broken shape | put a flat facet under it (`flat_front`) and keep the outline inside that facet, or make the emblem its own plate |
| Eyes read round and childish | narrower sclera, heavy upper-lid slab, thicker angular brows |
| Beard read as a strap low on the chin | shell top at the mouth corners, goatee thicker, hanging bottom row |
| Brim too symmetric in the side view | separate rear droop and front dip terms in the curl function |
| Hair volume missing at the sides | measure the hair profile per height before building; side locks that flare out behind the ears |
| Rolled cuff left a gap above the forearm | place by measured joint points and overlap the next part |
| A long builder script reused a variable name (`fr`) for two meshes and crashed | one function or clearly named variable per component |
